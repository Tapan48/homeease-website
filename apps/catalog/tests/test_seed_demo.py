import pytest
from django.core.management import CommandError, call_command

from apps.catalog.models import Product
from apps.pages.models import PageSection, SiteSettings

pytestmark = pytest.mark.django_db


def test_seed_creates_three_placeholder_products(settings):
    settings.DEBUG = True

    call_command("seed_demo")

    products = list(Product.objects.all())
    assert [p.slug for p in products] == [
        "eco-anant-vastra",
        "eco-dish-mate",
        "smart-water-systems",
    ]
    for product in products:
        assert product.is_published
        assert product.summary.startswith("[Placeholder]")
        assert product.features.count() == 3
        assert product.specs.count() == 3
        assert {s.value for s in product.specs.all()} == {"To be confirmed"}
    assert SiteSettings.objects.count() == 1


def test_seed_is_idempotent_and_keeps_admin_edits(settings):
    settings.DEBUG = True
    call_command("seed_demo")
    Product.objects.filter(slug="eco-dish-mate").update(tagline="Edited in admin")

    call_command("seed_demo")

    assert Product.objects.count() == 3
    assert Product.objects.get(slug="eco-dish-mate").tagline == "Edited in admin"
    assert Product.objects.get(slug="eco-dish-mate").features.count() == 3


def test_seed_refuses_when_debug_is_off(settings):
    settings.DEBUG = False

    with pytest.raises(CommandError, match="--allow-production"):
        call_command("seed_demo")

    assert not Product.objects.exists()


def test_seed_runs_with_allow_production(settings):
    settings.DEBUG = False

    call_command("seed_demo", allow_production=True)

    assert Product.objects.count() == 3


def test_seed_adds_placeholder_sections_and_home_text_once(settings):
    settings.DEBUG = True
    call_command("seed_demo")

    assert PageSection.objects.filter(page="why").count() == 3
    assert PageSection.objects.filter(page="about").count() == 2
    assert PageSection.objects.filter(page="technology").count() == 3
    site = SiteSettings.load()
    assert site.hero_text.startswith("[Placeholder]")

    site.hero_text = "Edited in admin"
    site.save()
    PageSection.objects.filter(page="about").first().delete()
    call_command("seed_demo")

    assert SiteSettings.load().hero_text == "Edited in admin"
    assert PageSection.objects.filter(page="about").count() == 1  # not re-seeded
