import re

from django import forms
from django.core.exceptions import ValidationError
from django.utils.http import url_has_allowed_host_and_scheme

from apps.catalog.models import Product

from .models import Enquiry

INPUT_CLASSES = (
    "block w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-base text-ink "
    "placeholder:text-slate-400 focus:border-brand-600 focus:ring-2 focus:ring-brand-600/20 "
    "focus:outline-none aria-[invalid=true]:border-red-500"
)

PHONE_ERROR = "Please enter a 10-digit Indian phone number, e.g. 98123 45678 or 020 1234 5678."


def normalize_indian_phone(value):
    """'+91 98123-45678', '098123 45678', '919812345678' -> '+919812345678'.

    Accepts mobiles and landlines with STD code; rejects other countries.
    """
    digits = re.sub(r"[\s\-().]", "", value or "")
    if digits.startswith("+91"):
        digits = digits[3:]
    elif digits.startswith("+"):
        raise ValidationError(PHONE_ERROR, code="not_indian")
    elif len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if not re.fullmatch(r"[1-9]\d{9}", digits):
        raise ValidationError(PHONE_ERROR, code="invalid")
    return f"+91{digits}"


def safe_source_page(value):
    """Keep only a path on this site (never an external URL)."""
    value = (value or "").strip()
    if value.startswith("/") and url_has_allowed_host_and_scheme(value, allowed_hosts=None):
        return value[:200]
    return ""


class EnquiryForm(forms.ModelForm):
    message = forms.CharField(
        required=False,
        max_length=2000,
        widget=forms.Textarea(
            attrs={"rows": 4, "placeholder": "What would you like to know? (price, demo, ...)"}
        ),
    )
    # Honeypot: hidden from people, but bots fill in every field.
    website = forms.CharField(required=False, label="Leave this field empty")

    class Meta:
        model = Enquiry
        fields = ["name", "phone", "email", "city", "product", "message", "source_page"]
        labels = {"name": "Your name", "phone": "Phone number", "email": "Email"}
        widgets = {"source_page": forms.HiddenInput}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        product = self.fields["product"]
        product.queryset = Product.objects.filter(is_published=True)
        product.empty_label = "General enquiry"
        product.label = "Product"
        product.help_text = ""
        autocomplete = {"name": "name", "phone": "tel", "email": "email", "city": "address-level2"}
        for name, field in self.fields.items():
            if name in ("source_page", "website"):
                continue
            field.widget.attrs["class"] = INPUT_CLASSES
            if name in autocomplete:
                field.widget.attrs["autocomplete"] = autocomplete[name]
        self.fields["phone"].widget.attrs.update({"inputmode": "tel", "placeholder": "98123 45678"})
        self.fields["website"].widget.attrs.update({"tabindex": "-1", "autocomplete": "off"})

    def clean_name(self):
        return " ".join(self.cleaned_data["name"].split())

    def clean_phone(self):
        return normalize_indian_phone(self.cleaned_data["phone"])

    def clean_source_page(self):
        return safe_source_page(self.cleaned_data.get("source_page"))
