import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.catalog.catalog_data import CATEGORIES, PRODUCTS
from apps.catalog.loader import load_catalog
from apps.catalog.models import Product, ProductCategory

pytestmark = pytest.mark.django_db


class TestCatalogData:
    def test_every_product_has_a_known_category_and_unique_slug(self):
        category_slugs = {slug for slug, _, _ in CATEGORIES}
        slugs = [p["slug"] for p in PRODUCTS]

        assert len(slugs) == len(set(slugs)) == 19
        assert {p["category"] for p in PRODUCTS} == category_slugs


class TestLoadCatalog:
    def test_creates_categories_and_draft_products(self):
        assert load_catalog() == (6, 19)

        assert [c.name for c in ProductCategory.objects.all()] == [
            "Kitchen",
            "Laundry & Cleaning",
            "Water",
            "Lighting & Air",
            "Furniture & Fittings",
            "Mobility",
        ]
        assert Product.objects.count() == 19
        assert not Product.objects.filter(is_published=True).exists()
        chapati = Product.objects.get(slug="chapati-maker")
        assert chapati.category.slug == "kitchen"
        assert chapati.summary == ""
        assert [p.slug for p in Product.objects.all()[:4]] == [
            "eco-anant-vastra",
            "eco-dish-mate",
            "smart-water-systems",
            "distant-water-heater",
        ]

    def test_is_idempotent_and_never_overwrites(self):
        load_catalog()
        Product.objects.filter(slug="floor-cleaner").update(name="Floor Cleaner Pro")
        ProductCategory.objects.filter(slug="kitchen").update(name="Kitchen & Dining")

        assert load_catalog() == (0, 0)

        assert Product.objects.get(slug="floor-cleaner").name == "Floor Cleaner Pro"
        assert ProductCategory.objects.get(slug="kitchen").name == "Kitchen & Dining"

    def test_gives_existing_products_a_category_only_when_missing(self):
        mine = Product.objects.create(name="Eco Dish Mate", slug="eco-dish-mate", tagline="Mine")
        water = ProductCategory.objects.create(name="Water", slug="water")
        other = Product.objects.create(
            name="Smart Water Systems", slug="smart-water-systems", category=water
        )

        load_catalog()

        mine.refresh_from_db()
        other.refresh_from_db()
        assert mine.category.slug == "kitchen"
        assert mine.tagline == "Mine"
        assert other.category == water

    def test_command_reports_counts(self, capsys):
        call_command("load_catalog")
        call_command("load_catalog")

        out = capsys.readouterr().out
        assert "6 new categories, 19 new draft product(s)" in out
        assert "0 new categories, 0 new draft product(s)" in out


def test_category_str_and_order():
    b = ProductCategory.objects.create(name="B", slug="b", sort_order=1)
    a = ProductCategory.objects.create(name="A", slug="a", sort_order=2)

    assert str(b) == "B"
    assert list(ProductCategory.objects.all()) == [b, a]


class TestProductListCategories:
    @pytest.fixture
    def catalog(self):
        kitchen = ProductCategory.objects.create(name="Kitchen", slug="kitchen", sort_order=1)
        water = ProductCategory.objects.create(name="Water", slug="water", sort_order=2)
        empty = ProductCategory.objects.create(name="Mobility", slug="mobility", sort_order=3)
        Product.objects.create(
            name="Chapati Maker", slug="chapati-maker", category=kitchen, is_published=True
        )
        Product.objects.create(name="IR Tap", slug="ir-tap", category=water, is_published=True)
        Product.objects.create(name="Draft Bike", slug="bike", category=empty)
        return kitchen, water

    def test_tabs_list_only_categories_with_published_products(self, client, catalog):
        response = client.get(reverse("catalog:list"))

        assert [t["label"] for t in response.context["tabs"]] == ["All", "Kitchen", "Water"]
        assert response.context["tabs"][0]["active"]
        assert len(response.context["products"]) == 2
        assert b'aria-label="Product categories"' in response.content

    def test_filter_by_category(self, client, catalog):
        response = client.get(reverse("catalog:list"), {"category": "water"})

        assert [p.name for p in response.context["products"]] == ["IR Tap"]
        assert [t["label"] for t in response.context["tabs"] if t["active"]] == ["Water"]
        assert b"<title>Water products" in response.content

    @pytest.mark.parametrize("value", ["mobility", "nope", ""])
    def test_unknown_or_empty_category_shows_all(self, client, catalog, value):
        response = client.get(reverse("catalog:list"), {"category": value})

        assert response.context["current_category"] is None
        assert len(response.context["products"]) == 2

    def test_tabs_follow_the_admin_order_not_creation_order(self, client):
        for name, order in [("Water", 3), ("Kitchen", 1), ("Lighting", 2)]:
            category = ProductCategory.objects.create(
                name=name, slug=name.lower(), sort_order=order
            )
            Product.objects.create(
                name=f"{name} item",
                slug=f"{name.lower()}-item",
                category=category,
                is_published=True,
            )

        response = client.get(reverse("catalog:list"))

        assert [t["label"] for t in response.context["tabs"]] == [
            "All",
            "Kitchen",
            "Lighting",
            "Water",
        ]

    def test_no_tabs_with_a_single_category(self, client):
        kitchen = ProductCategory.objects.create(name="Kitchen", slug="kitchen")
        Product.objects.create(name="Slicer", slug="slicer", category=kitchen, is_published=True)

        response = client.get(reverse("catalog:list"))

        assert b'aria-label="Product categories"' not in response.content

    def test_card_and_detail_show_the_category(self, client, catalog):
        listing = client.get(reverse("catalog:list")).content.decode()
        detail = client.get(reverse("catalog:detail", args=["chapati-maker"])).content.decode()

        assert '<p class="eyebrow">Kitchen</p>' in listing
        assert 'href="/products/?category=kitchen"' in detail
        assert '"category": "Kitchen"' in detail  # JSON-LD

    def test_more_products_prefers_the_same_category(self, client, catalog):
        kitchen, _ = catalog
        Product.objects.create(
            name="Vegetable Slicer", slug="slicer", category=kitchen, is_published=True
        )

        response = client.get(reverse("catalog:detail", args=["chapati-maker"]))

        assert [p.name for p in response.context["others"]] == ["Vegetable Slicer", "IR Tap"]


def test_category_admin_pages_load(admin_client_logged_in):
    category = ProductCategory.objects.create(name="Kitchen", slug="kitchen")
    Product.objects.create(name="Slicer", slug="slicer", category=category)

    for url in [
        reverse("admin:catalog_productcategory_changelist"),
        reverse("admin:catalog_productcategory_add"),
        reverse("admin:catalog_productcategory_change", args=[category.pk]),
    ]:
        assert admin_client_logged_in.get(url).status_code == 200, url
    products = admin_client_logged_in.get(reverse("admin:catalog_product_changelist"))
    assert products.status_code == 200
