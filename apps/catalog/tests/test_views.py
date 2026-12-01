import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.catalog.models import Product
from apps.pages.models import SiteSettings

pytestmark = pytest.mark.django_db


@pytest.fixture
def product():
    product = Product.objects.create(
        name="Eco Anant Vastra",
        slug="eco-anant-vastra",
        tagline="Clothes washing system",
        summary="A short summary.",
        problem="The problem text.",
        solution="The solution text.",
        how_it_works="How it works text.",
        is_published=True,
    )
    product.features.create(title="Second feature", sort_order=2)
    product.features.create(title="First feature", sort_order=1)
    product.specs.create(label="Weight", value="20 kg", sort_order=2)
    product.specs.create(label="Capacity", value="6 kg", sort_order=1)
    return product


def test_list_shows_only_published_products(client, product):
    Product.objects.create(name="Draft product", slug="draft")

    response = client.get(reverse("catalog:list"))

    assert list(response.context["products"]) == [product]
    assert b"Draft product" not in response.content
    assert b'href="/products/eco-anant-vastra/"' in response.content


def test_list_empty_state(client):
    response = client.get(reverse("catalog:list"))

    assert b"will be listed here soon" in response.content


def test_detail_sections_in_fixed_order(client, product):
    content = client.get(product.get_absolute_url()).content.decode()

    order = [
        "Eco Anant Vastra",
        "The problem text.",
        "The solution text.",
        "How it works text.",
        "First feature",
        "Second feature",
        "Capacity",
        "Weight",
        'id="enquire"',
    ]
    positions = [content.index(text) for text in order]
    assert positions == sorted(positions)


def test_detail_shows_photos_video_and_brochure(client, product, image_file):
    product.hero_image = image_file("hero.png")
    product.hero_image_alt = "Front view"
    product.video_url = "https://youtu.be/abc123"
    product.brochure = SimpleUploadedFile("brochure.pdf", b"%PDF-1.4")
    product.save()
    product.images.create(image=image_file("panel.png"), alt_text="Control panel")

    content = client.get(product.get_absolute_url()).content.decode()

    assert 'alt="Front view"' in content
    assert 'alt="Control panel"' in content
    assert "https://www.youtube-nocookie.com/embed/abc123" in content
    assert "autoplay" not in content
    assert "brochure" in content and ".pdf" in content


def test_detail_uses_seo_fields_for_title_and_description(client, product):
    product.seo_title = "Washing system for homes"
    product.seo_description = "Custom description."
    product.save()

    content = client.get(product.get_absolute_url()).content.decode()

    assert "<title>Washing system for homes · HOMEEASE</title>" in content
    assert 'content="Custom description."' in content


def test_detail_whatsapp_links_mention_the_product(client, product):
    site = SiteSettings.load()
    site.whatsapp_number = "919812345678"
    site.save()

    content = client.get(product.get_absolute_url()).content.decode()

    assert content.count("interested%20in%20Eco%20Anant%20Vastra") >= 3  # hero, enquire, floating


def test_detail_lists_other_products(client, product):
    other = Product.objects.create(name="Eco Dish Mate", slug="eco-dish-mate", is_published=True)

    response = client.get(product.get_absolute_url())

    assert list(response.context["others"]) == [other]


def test_draft_product_returns_404(client):
    Product.objects.create(name="Draft", slug="draft")

    assert client.get(reverse("catalog:detail", args=["draft"])).status_code == 404
    assert client.get(reverse("catalog:detail", args=["missing"])).status_code == 404
