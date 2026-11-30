import pytest
from django.urls import reverse

from apps.catalog.models import Product

pytestmark = pytest.mark.django_db


def test_product_admin_pages_load(admin_client_logged_in, image_file):
    product = Product.objects.create(
        name="Eco Dish Mate",
        slug="eco-dish-mate",
        hero_image=image_file(),
        hero_image_alt="Front view",
    )
    product.images.create(image=image_file("g.png"), alt_text="Inside")
    product.images.create(image=image_file("h.png"), alt_text="Side")

    for url in [
        reverse("admin:catalog_product_changelist"),
        reverse("admin:catalog_product_add"),
        reverse("admin:catalog_product_change", args=[product.pk]),
    ]:
        response = admin_client_logged_in.get(url)
        assert response.status_code == 200, url

    changelist = admin_client_logged_in.get(reverse("admin:catalog_product_changelist"))
    assert b"<img src=" in changelist.content


def test_create_product_with_photos_features_and_specs(admin_client_logged_in, image_file):
    """The phase's 'done when': a full product can be entered in one admin form."""
    data = {
        "name": "Eco Anant Vastra",
        "slug": "eco-anant-vastra",
        "tagline": "A different way to wash clothes",
        "hero_image": image_file("hero.png"),
        "hero_image_alt": "Eco Anant Vastra, front view",
        "is_published": "on",
        "sort_order": "1",
        # Inline formsets: management forms + one row each.
        "images-TOTAL_FORMS": "1",
        "images-INITIAL_FORMS": "0",
        "images-0-image": image_file("panel.png"),
        "images-0-alt_text": "Control panel",
        "images-0-sort_order": "0",
        "features-TOTAL_FORMS": "1",
        "features-INITIAL_FORMS": "0",
        "features-0-title": "Hand-wash style action",
        "features-0-sort_order": "0",
        "specs-TOTAL_FORMS": "1",
        "specs-INITIAL_FORMS": "0",
        "specs-0-label": "Capacity",
        "specs-0-value": "To be confirmed",
        "specs-0-sort_order": "0",
    }

    response = admin_client_logged_in.post(reverse("admin:catalog_product_add"), data)

    assert response.status_code == 302, response.context["errors"] if response.context else ""
    product = Product.objects.get(slug="eco-anant-vastra")
    assert product.hero_image
    assert product.images.get().alt_text == "Control panel"
    assert product.features.get().title == "Hand-wash style action"
    assert str(product.specs.get()) == "Capacity: To be confirmed"


def test_admin_header_is_branded(admin_client_logged_in):
    response = admin_client_logged_in.get(reverse("admin:index"))

    assert b"HOMEEASE admin" in response.content
