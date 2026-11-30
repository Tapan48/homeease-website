import pytest
from django.urls import reverse

from apps.pages.models import GalleryItem, SiteSettings
from apps.pages.models import Testimonial as Quote  # "Test*" names get collected by pytest

pytestmark = pytest.mark.django_db


def test_site_settings_list_opens_the_single_record(admin_client_logged_in):
    response = admin_client_logged_in.get(reverse("admin:pages_sitesettings_changelist"))

    assert response.status_code == 302
    assert response.url == reverse("admin:pages_sitesettings_change", args=[1])
    assert admin_client_logged_in.get(response.url).status_code == 200


def test_site_settings_cannot_be_added_or_deleted(admin_client_logged_in):
    SiteSettings.load()

    assert admin_client_logged_in.get(reverse("admin:pages_sitesettings_add")).status_code == 403
    delete_url = reverse("admin:pages_sitesettings_delete", args=[1])
    assert admin_client_logged_in.get(delete_url).status_code == 403


def test_gallery_and_testimonial_admin_pages_load(admin_client_logged_in, image_file):
    item = GalleryItem.objects.create(image=image_file(), alt_text="Prototype")
    quote = Quote.objects.create(name="Asha", quote="Works well")

    for url in [
        reverse("admin:pages_galleryitem_changelist"),
        reverse("admin:pages_galleryitem_add"),
        reverse("admin:pages_galleryitem_change", args=[item.pk]),
        reverse("admin:pages_testimonial_changelist"),
        reverse("admin:pages_testimonial_add"),
        reverse("admin:pages_testimonial_change", args=[quote.pk]),
    ]:
        assert admin_client_logged_in.get(url).status_code == 200, url
