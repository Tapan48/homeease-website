import pytest
from django.core.exceptions import ValidationError

from apps.catalog.models import Product
from apps.enquiries.forms import EnquiryForm, normalize_indian_phone, safe_source_page


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("9812345678", "+919812345678"),
        ("98123 45678", "+919812345678"),
        ("+91 98123-45678", "+919812345678"),
        ("+919812345678", "+919812345678"),
        ("919812345678", "+919812345678"),
        ("09812345678", "+919812345678"),
        ("(020) 1234 5678", "+912012345678"),
        ("020-12345678", "+912012345678"),
    ],
)
def test_normalize_indian_phone(raw, expected):
    assert normalize_indian_phone(raw) == expected


@pytest.mark.parametrize(
    "raw", ["", "12345", "98123456789", "+1 415 555 0100", "0012345678", "abcdefghij", "0000000000"]
)
def test_rejects_non_indian_or_malformed_numbers(raw):
    with pytest.raises(ValidationError):
        normalize_indian_phone(raw)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("/products/eco-dish-mate/", "/products/eco-dish-mate/"),
        ("/contact/", "/contact/"),
        ("https://evil.example/", ""),
        ("//evil.example/x", ""),
        ("javascript:alert(1)", ""),
        ("", ""),
        (None, ""),
    ],
)
def test_safe_source_page(raw, expected):
    assert safe_source_page(raw) == expected


@pytest.mark.django_db
class TestEnquiryForm:
    def test_valid_form_cleans_values(self):
        form = EnquiryForm(
            {"name": "  Asha   Rao ", "phone": "98123 45678", "source_page": "https://x.example/"}
        )

        assert form.is_valid(), form.errors
        assert form.cleaned_data["name"] == "Asha Rao"
        assert form.cleaned_data["phone"] == "+919812345678"
        assert form.cleaned_data["source_page"] == ""

    def test_name_and_phone_are_required(self):
        form = EnquiryForm({})

        assert not form.is_valid()
        assert set(form.errors) == {"name", "phone"}

    def test_only_published_products_can_be_chosen(self):
        draft = Product.objects.create(name="Draft", slug="draft")
        live = Product.objects.create(name="Live", slug="live", is_published=True)
        form = EnquiryForm({"name": "A", "phone": "9812345678", "product": draft.pk})

        assert list(form.fields["product"].queryset) == [live]
        assert not form.is_valid()
        assert "product" in form.errors

    def test_message_length_is_limited(self):
        form = EnquiryForm({"name": "A", "phone": "9812345678", "message": "x" * 2001})

        assert "message" in form.errors
