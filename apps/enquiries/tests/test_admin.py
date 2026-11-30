import csv
import io
from datetime import date, datetime, time

import pytest
from django.urls import reverse
from django.utils import timezone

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


def test_new_enquiry_badge_counts_only_new(rf):
    from apps.enquiries.admin import new_enquiry_badge

    assert new_enquiry_badge(rf.get("/")) is None
    Enquiry.objects.create(name="A", phone="1")
    Enquiry.objects.create(name="B", phone="2")
    Enquiry.objects.create(name="C", phone="3", status=Enquiry.Status.CONTACTED)

    assert new_enquiry_badge(rf.get("/")) == "2"


def test_badge_shows_in_sidebar(admin_client_logged_in):
    Enquiry.objects.create(name="A", phone="1")

    response = admin_client_logged_in.get(reverse("admin:index"))

    assert response.status_code == 200
    assert b"Enquiries" in response.content


def _received_on(enquiry, day):
    Enquiry.objects.filter(pk=enquiry.pk).update(
        created_at=timezone.make_aware(datetime.combine(day, time(15, 30)))
    )


def test_date_range_filter_includes_the_whole_last_day(admin_client_logged_in):
    on_day = Enquiry.objects.create(name="Late afternoon", phone="1")
    before = Enquiry.objects.create(name="Day before", phone="2")
    _received_on(on_day, date(2026, 12, 1))
    _received_on(before, date(2026, 11, 30))
    url = reverse("admin:enquiries_enquiry_changelist")

    response = admin_client_logged_in.get(
        url, {"created_at_from": "2026-12-01", "created_at_to": "2026-12-01"}
    )

    shown = list(response.context["cl"].result_list)
    assert shown == [on_day]


def test_date_range_filter_ignores_bad_dates(admin_client_logged_in):
    Enquiry.objects.create(name="A", phone="1")
    url = reverse("admin:enquiries_enquiry_changelist")

    response = admin_client_logged_in.get(url, {"created_at_from": "not-a-date"})

    assert response.status_code == 200


def test_status_and_product_dropdown_filters(admin_client_logged_in, enquiry):
    Enquiry.objects.create(name="Done", phone="9", status=Enquiry.Status.CLOSED)
    url = reverse("admin:enquiries_enquiry_changelist")

    by_status = admin_client_logged_in.get(url, {"status__exact": "new"})
    by_product = admin_client_logged_in.get(url, {"product__id__exact": enquiry.product_id})

    assert list(by_status.context["cl"].result_list) == [enquiry]
    assert list(by_product.context["cl"].result_list) == [enquiry]
