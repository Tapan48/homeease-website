import logging
from unittest import mock

import pytest
from django.core import mail
from django.test import Client
from django.urls import reverse

from apps.catalog.models import Product
from apps.enquiries.admin import new_enquiry_badge
from apps.enquiries.models import Enquiry
from apps.pages.models import SiteSettings

pytestmark = pytest.mark.django_db

URL = "/enquire/"


@pytest.fixture
def product():
    return Product.objects.create(name="Eco Dish Mate", slug="eco-dish-mate", is_published=True)


@pytest.fixture
def site():
    site = SiteSettings.load()
    site.email = "public@example.com"
    site.enquiry_email = "owner@example.com"
    site.whatsapp_number = "919812345678"
    site.save()
    return site


def valid_data(**overrides):
    return {
        "name": "Asha",
        "phone": "98123 45678",
        "email": "asha@example.com",
        "city": "Pune",
        "message": "What is the price?",
        "source_page": "/products/eco-dish-mate/",
        "website": "",
    } | overrides


class TestEnquiryPage:
    def test_get_shows_empty_form(self, client):
        response = client.get(URL)

        assert response.status_code == 200
        assert b'action="/enquire/"' in response.content
        assert b'name="website"' in response.content

    def test_product_query_preselects_a_published_product(self, client, product):
        response = client.get(URL, {"product": "eco-dish-mate"})

        assert response.context["form"].initial["product"] == product

    def test_unknown_or_draft_product_is_ignored(self, client):
        Product.objects.create(name="Draft", slug="draft")

        response = client.get(URL, {"product": "draft"})

        assert response.context["form"].initial["product"] is None

    def test_rejects_other_methods(self, client):
        assert client.put(URL).status_code == 405


class TestSubmit:
    def test_valid_enquiry_is_saved_emailed_and_redirected(self, client, product, site):
        response = client.post(URL, valid_data(product=product.pk))

        assert response.status_code == 302
        assert response.url == reverse("enquiries:thanks")
        enquiry = Enquiry.objects.get()
        assert enquiry.status == Enquiry.Status.NEW
        assert enquiry.phone == "+919812345678"
        assert enquiry.product == product
        assert enquiry.source_page == "/products/eco-dish-mate/"

        assert len(mail.outbox) == 1
        email = mail.outbox[0]
        assert email.to == ["owner@example.com"]
        assert email.reply_to == ["asha@example.com"]
        assert email.subject == "New enquiry: Eco Dish Mate – Asha"
        assert "+919812345678" in email.body
        assert "What is the price?" in email.body
        assert f"/admin/enquiries/enquiry/{enquiry.pk}/change/" in email.body

    def test_thank_you_page_names_the_customer_and_product(self, client, product, site):
        client.post(URL, valid_data(product=product.pk))

        content = client.get(reverse("enquiries:thanks")).content.decode()

        assert "Thank you, Asha!" in content
        assert "about Eco Dish Mate" in content
        assert "Chat on WhatsApp now" in content
        assert "interested%20in%20Eco%20Dish%20Mate" in content

    def test_general_enquiry_without_customer_email(self, client, site):
        client.post(URL, valid_data(email=""))

        email = mail.outbox[0]
        assert email.subject == "New enquiry: General – Asha"
        assert email.reply_to == []

    def test_falls_back_to_public_email(self, client, site):
        site.enquiry_email = ""
        site.save()

        client.post(URL, valid_data())

        assert mail.outbox[0].to == ["public@example.com"]

    def test_subject_cannot_carry_extra_headers(self, client, site):
        client.post(URL, valid_data(name="Asha\nBcc: spam@example.com"))

        assert "\n" not in mail.outbox[0].subject

    def test_invalid_enquiry_shows_errors_and_keeps_answers(self, client, site):
        response = client.post(URL, valid_data(phone="12345", name="Ravi"))

        assert response.status_code == 200
        assert not Enquiry.objects.exists()
        assert not mail.outbox
        content = response.content.decode()
        assert "10-digit Indian phone number" in content
        assert 'value="Ravi"' in content
        assert 'aria-invalid="true"' in content

    def test_honeypot_pretends_success_but_saves_nothing(self, client, site):
        response = client.post(URL, valid_data(website="http://spam.example"))

        assert response.status_code == 302
        assert response.url == reverse("enquiries:thanks")
        assert not Enquiry.objects.exists()
        assert not mail.outbox

    def test_rate_limit_blocks_the_sixth_enquiry_in_an_hour(self, client, site):
        for i in range(5):
            assert client.post(URL, valid_data(name=f"Person {i}")).status_code == 302

        response = client.post(URL, valid_data(name="Sixth"))

        assert response.status_code == 200
        assert b"several enquiries in a short time" in response.content
        assert Enquiry.objects.count() == 5
        assert len(mail.outbox) == 5

    def test_email_failure_still_saves_the_enquiry(self, client, site, caplog):
        with mock.patch(
            "apps.enquiries.emails.EmailMessage.send", side_effect=OSError("SMTP down")
        ):
            with caplog.at_level(logging.ERROR, logger="apps.enquiries.emails"):
                response = client.post(URL, valid_data())

        assert response.status_code == 302
        assert Enquiry.objects.count() == 1
        assert "Could not send the notification email" in caplog.text

    def test_no_recipient_set_still_saves_and_warns(self, client, caplog):
        with caplog.at_level(logging.WARNING, logger="apps.enquiries.emails"):
            response = client.post(URL, valid_data())

        assert response.status_code == 302
        assert Enquiry.objects.count() == 1
        assert not mail.outbox
        assert "no notification email is set" in caplog.text

    def test_new_enquiry_shows_in_the_admin_badge(self, client, site):
        client.post(URL, valid_data())

        assert new_enquiry_badge(None) == "1"

    def test_csrf_token_is_required(self, site):
        strict = Client(enforce_csrf_checks=True)

        assert strict.post(URL, valid_data()).status_code == 403

        page = strict.get(URL)
        token = page.context["csrf_token"]
        assert strict.post(URL, valid_data(csrfmiddlewaretoken=str(token))).status_code == 302


def test_thanks_page_without_a_submission(client):
    response = client.get(reverse("enquiries:thanks"))

    assert response.status_code == 200
    assert b"Thank you!" in response.content


class TestFormOnPages:
    def test_product_page_has_form_with_product_preselected(self, client, product):
        response = client.get(product.get_absolute_url())
        content = response.content.decode()

        assert 'action="/enquire/"' in content
        assert f'<option value="{product.pk}" selected>' in content
        assert 'value="/products/eco-dish-mate/"' in content  # source_page
        assert "Ask us about Eco Dish Mate" in content

    def test_contact_page_has_general_form(self, client):
        content = client.get(reverse("pages:contact")).content.decode()

        assert 'action="/enquire/"' in content
        assert 'value="/contact/"' in content
        assert "Send us an enquiry" in content

    def test_header_enquire_button_links_to_the_form_page(self, client):
        content = client.get(reverse("pages:home")).content.decode()

        assert 'href="/enquire/" class="btn btn-primary' in content
