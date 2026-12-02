import pytest
from django.template.loader import get_template
from django.urls import reverse

from apps.catalog.models import Product
from apps.pages.models import GalleryItem, PageSection, SiteSettings
from apps.pages.models import Testimonial as Quote  # "Test*" names get collected by pytest

pytestmark = pytest.mark.django_db

PAGES = ["pages:home", "pages:technology", "pages:gallery", "pages:about", "pages:contact"]


@pytest.mark.parametrize("name", PAGES)
def test_pages_render_with_no_content(client, name):
    response = client.get(reverse(name))

    assert response.status_code == 200
    assert b"/static/css/site.css" in response.content


@pytest.mark.parametrize("name", PAGES)
def test_pages_reject_post(client, name):
    assert client.post(reverse(name)).status_code == 405


def test_site_settings_available_in_every_template(client):
    response = client.get(reverse("pages:home"))

    assert response.context["site"] == SiteSettings.load()


def test_nav_marks_current_page(client):
    response = client.get(reverse("pages:about"))

    assert b'href="/about/" class="' in response.content
    assert response.content.count(b'aria-current="page"') == 2  # desktop + mobile nav


class TestHome:
    def test_shows_featured_products_only(self, client):
        Product.objects.create(name="Featured", slug="f", is_published=True, is_featured=True)
        Product.objects.create(name="Plain", slug="p", is_published=True)
        Product.objects.create(name="Draft", slug="d", is_featured=True)

        response = client.get(reverse("pages:home"))

        assert [p.name for p in response.context["featured"]] == ["Featured"]

    def test_falls_back_to_published_products_when_none_featured(self, client):
        Product.objects.create(name="Plain", slug="p", is_published=True)

        response = client.get(reverse("pages:home"))

        assert [p.name for p in response.context["featured"]] == ["Plain"]

    def test_shows_editable_text_why_points_and_published_testimonials(self, client):
        site = SiteSettings.load()
        site.hero_text = "We build washing systems."
        site.story_teaser = "It started in a workshop."
        site.save()
        PageSection.objects.create(page="why", heading="Tested before release")
        PageSection.objects.create(page="why", heading="Hidden point", is_published=False)
        Quote.objects.create(name="Asha", quote="Works well", is_published=True)
        Quote.objects.create(name="Draft", quote="Not yet")

        content = client.get(reverse("pages:home")).content.decode()

        assert "We build washing systems." in content
        assert "It started in a workshop." in content
        assert "Tested before release" in content
        assert "Hidden point" not in content
        assert "Works well" in content
        assert "Not yet" not in content

    def test_hero_uses_lead_product_photo(self, client, image_file):
        Product.objects.create(
            name="Eco Dish Mate",
            slug="eco-dish-mate",
            is_published=True,
            is_featured=True,
            hero_image=image_file(),
            hero_image_alt="Dishwasher front",
        )

        content = client.get(reverse("pages:home")).content.decode()

        assert 'alt="Dishwasher front"' in content
        assert ".webp" in content


@pytest.mark.parametrize("name", ["pages:about", "pages:technology"])
def test_section_pages_show_their_published_sections(client, name, image_file):
    page = "about" if name == "pages:about" else "technology"
    other = "technology" if page == "about" else "about"
    PageSection.objects.create(
        page=page, heading="Visible", image=image_file(), image_alt="Workshop photo"
    )
    PageSection.objects.create(page=page, heading="Hidden", is_published=False)
    PageSection.objects.create(page=other, heading="Other page")

    content = client.get(reverse(name)).content.decode()

    assert "Visible" in content
    assert 'alt="Workshop photo"' in content
    assert "Hidden" not in content
    assert "Other page" not in content


class TestGallery:
    @pytest.fixture
    def photos(self, image_file):
        return [
            GalleryItem.objects.create(
                image=image_file(), alt_text="Prototype A", category="prototype"
            ),
            GalleryItem.objects.create(image=image_file(), alt_text="Test rig", category="testing"),
            GalleryItem.objects.create(
                image=image_file(), alt_text="Unpublished", is_published=False
            ),
        ]

    def test_all_published_photos(self, client, photos):
        response = client.get(reverse("pages:gallery"))

        assert {p.alt_text for p in response.context["photos"]} == {"Prototype A", "Test rig"}
        assert b'alt="Prototype A"' in response.content

    def test_filter_by_category(self, client, photos):
        response = client.get(reverse("pages:gallery"), {"category": "testing"})

        assert [p.alt_text for p in response.context["photos"]] == ["Test rig"]
        assert response.context["current"] == "testing"

    def test_unknown_category_shows_all(self, client, photos):
        response = client.get(reverse("pages:gallery"), {"category": "nope"})

        assert response.context["current"] == ""
        assert len(response.context["photos"]) == 2


def test_contact_page_shows_details(client):
    site = SiteSettings.load()
    site.phone = "+91 98123-45678"
    site.email = "info@example.com"
    site.address = "Pune"
    site.maps_url = "https://maps.google.com/?q=pune"
    site.whatsapp_number = "919812345678"
    site.save()

    content = client.get(reverse("pages:contact")).content.decode()

    assert 'href="tel:+919812345678"' in content
    assert 'href="mailto:info@example.com"' in content
    assert "https://maps.google.com/?q=pune" in content
    assert "https://wa.me/919812345678?text=" in content
    assert 'id="enquire"' in content


def test_custom_404_page(client):
    response = client.get("/no-such-page/")

    assert response.status_code == 404
    assert b"find that page" in response.content


def test_500_page_renders_without_request_or_database():
    html = get_template("500.html").render({})

    assert "Something went wrong" in html


def test_footer_hides_contact_heading_until_details_exist(client):
    empty = client.get(reverse("pages:home")).content.decode()
    site = SiteSettings.load()
    site.phone = "+91 98123 45678"
    site.save()
    filled = client.get(reverse("pages:home")).content.decode()

    assert 'eyebrow mb-3">Contact' not in empty
    assert 'eyebrow mb-3">Contact' in filled
