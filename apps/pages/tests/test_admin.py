import pytest
from django.urls import reverse

from apps.pages.models import GalleryItem, PageSection, SiteSettings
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


def test_user_and_group_admin_use_unfold_forms(admin_client_logged_in, django_user_model):
    from unfold.forms import UserChangeForm

    user = django_user_model.objects.get(username="admin")
    for url in [
        reverse("admin:auth_user_changelist"),
        reverse("admin:auth_user_add"),
        reverse("admin:auth_group_changelist"),
        reverse("admin:auth_group_add"),
    ]:
        assert admin_client_logged_in.get(url).status_code == 200, url

    response = admin_client_logged_in.get(reverse("admin:auth_user_change", args=[user.pk]))
    assert isinstance(response.context["adminform"].form, UserChangeForm)


def test_sidebar_links_to_every_section(admin_client_logged_in):
    response = admin_client_logged_in.get(reverse("admin:index"))

    for name in [
        "catalog_product",
        "catalog_productcategory",
        "pages_galleryitem",
        "pages_testimonial",
        "pages_pagesection",
        "pages_sitesettings",
        "enquiries_enquiry",
        "auth_user",
        "auth_group",
    ]:
        assert reverse(f"admin:{name}_changelist").encode() in response.content, name


def test_page_section_admin_pages_load(admin_client_logged_in, image_file):
    section = PageSection.objects.create(
        page="about", heading="Our story", image=image_file(), image_alt="Workshop"
    )

    for url in [
        reverse("admin:pages_pagesection_changelist"),
        reverse("admin:pages_pagesection_add"),
        reverse("admin:pages_pagesection_change", args=[section.pk]),
    ]:
        assert admin_client_logged_in.get(url).status_code == 200, url
