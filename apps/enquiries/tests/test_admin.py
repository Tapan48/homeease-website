import csv
import io

import pytest
from django.urls import reverse

from apps.catalog.models import Product
from apps.enquiries.admin import csv_safe
from apps.enquiries.models import Enquiry

pytestmark = pytest.mark.django_db


@pytest.fixture
def enquiry():
    product = Product.objects.create(name="Eco Anant Vastra", slug="eco-anant-vastra")
    return Enquiry.objects.create(
        name="Asha",
        phone="9812345678",
        city="Pune",
        product=product,
        message="What is the price?",
        source_page="/products/eco-anant-vastra/",
    )


def test_admin_pages_load(admin_client_logged_in, enquiry):
    for url in [
        reverse("admin:enquiries_enquiry_changelist"),
        reverse("admin:enquiries_enquiry_add"),
        reverse("admin:enquiries_enquiry_change", args=[enquiry.pk]),
    ]:
        assert admin_client_logged_in.get(url).status_code == 200, url


def test_customer_fields_are_read_only_on_existing_enquiries(admin_client_logged_in, enquiry):
    response = admin_client_logged_in.get(
        reverse("admin:enquiries_enquiry_change", args=[enquiry.pk])
    )
    form_fields = response.context["adminform"].form.fields

    assert "name" not in form_fields
    assert "message" not in form_fields
    assert {"status", "notes"} <= set(form_fields)


def test_enquiry_can_be_added_by_hand(admin_client_logged_in):
    response = admin_client_logged_in.post(
        reverse("admin:enquiries_enquiry_add"),
        {"name": "Ravi", "phone": "9000000000", "status": "new", "message": "Called the office"},
    )

    assert response.status_code == 302
    assert Enquiry.objects.get().name == "Ravi"


def test_export_csv(admin_client_logged_in, enquiry):
    Enquiry.objects.create(name="=HYPERLINK()", phone="+911234")

    response = admin_client_logged_in.post(
        reverse("admin:enquiries_enquiry_changelist"),
        {
            "action": "export_csv",
            "_selected_action": list(Enquiry.objects.values_list("pk", flat=True)),
        },
    )

    assert response.status_code == 200
    assert response["Content-Type"] == "text/csv; charset=utf-8"
    assert "attachment; filename=" in response["Content-Disposition"]
    rows = list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))
    assert rows[0][:3] == ["Received", "Name", "Phone"]
    by_name = {row[1]: row for row in rows[1:]}
    assert by_name["Asha"][5] == "Eco Anant Vastra"
    assert by_name["Asha"][8] == "New"
    assert by_name["'=HYPERLINK()"][2] == "'+911234"


@pytest.mark.parametrize(
    ("value", "expected"),
    [("=1+1", "'=1+1"), ("+91", "'+91"), ("-5", "'-5"), ("@x", "'@x"), ("Pune", "Pune"), ("", "")],
)
def test_csv_safe(value, expected):
    assert csv_safe(value) == expected
