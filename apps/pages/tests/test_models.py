import pytest
from django.core.exceptions import ValidationError

from apps.catalog.models import Product
from apps.pages.models import GalleryItem, PageSection, SiteSettings
from apps.pages.models import Testimonial as Quote  # "Test*" names get collected by pytest

pytestmark = pytest.mark.django_db


class TestSiteSettings:
    def test_load_creates_one_row_with_defaults(self):
        settings = SiteSettings.load()

        assert settings.pk == 1
        assert settings.business_name == "HOMEEASE"
        assert str(settings) == "Site settings"
        assert SiteSettings.load().pk == 1
        assert SiteSettings.objects.count() == 1

    def test_saving_a_new_instance_overwrites_the_single_row(self):
        SiteSettings.load()
        SiteSettings(phone="12345").save()

        assert SiteSettings.objects.count() == 1
        assert SiteSettings.load().phone == "12345"

    def test_whatsapp_link(self):
        settings = SiteSettings.load()
        assert settings.whatsapp_link == ""

        settings.whatsapp_number = "919812345678"
        assert settings.whatsapp_link == "https://wa.me/919812345678"

    @pytest.mark.parametrize("number", ["+919812345678", "98123 45678", "12345"])
    def test_whatsapp_number_must_be_digits_with_country_code(self, number):
        settings = SiteSettings(whatsapp_number=number)

        with pytest.raises(ValidationError) as exc:
            settings.full_clean()

        assert "whatsapp_number" in exc.value.message_dict


def test_gallery_item_str_prefers_title(image_file):
    with_title = GalleryItem.objects.create(image=image_file(), alt_text="Drum", title="Testing")
    without_title = GalleryItem.objects.create(image=image_file(), alt_text="Drum close-up")

    assert str(with_title) == "Testing"
    assert str(without_title) == "Drum close-up"
    assert with_title.is_published


def test_testimonial_defaults_hidden_and_str():
    product = Product.objects.create(name="Eco Dish Mate", slug="eco-dish-mate")
    with_place = Quote.objects.create(name="Asha", location="Pune", quote="Q", product=product)
    no_place = Quote.objects.create(name="Ravi", quote="Q")

    assert with_place.is_published is False
    assert str(with_place) == "Asha (Pune)"
    assert str(no_place) == "Ravi"
    assert list(product.testimonials.all()) == [with_place]


class TestPageSection:
    def test_str_and_order(self):
        second = PageSection.objects.create(page="about", heading="Testing", sort_order=2)
        first = PageSection.objects.create(page="about", heading="Our story", sort_order=1)

        assert str(first) == "About us: Our story"
        assert list(PageSection.objects.all()) == [first, second]

    def test_photo_needs_a_description(self, image_file):
        section = PageSection(page="technology", heading="Controls", image=image_file())

        with pytest.raises(ValidationError) as exc:
            section.full_clean()

        assert "image_alt" in exc.value.message_dict

    def test_webp_rendition_is_generated(self, image_file):
        section = PageSection.objects.create(
            page="about", heading="Workshop", image=image_file(), image_alt="Workshop bench"
        )

        assert section.image_web.url.endswith(".webp")
        assert section.image_web.width <= section.image.width
