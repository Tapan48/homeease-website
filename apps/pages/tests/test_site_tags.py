import pytest
from django.test import RequestFactory
from django.urls import resolve

from apps.pages.models import SiteSettings
from apps.pages.templatetags.site_tags import main_nav, tel_href, whatsapp_href


@pytest.mark.parametrize(
    ("phone", "expected"),
    [("+91 98123-45678", "tel:+919812345678"), ("(020) 123 4567", "tel:0201234567"), ("", "")],
)
def test_tel_href(phone, expected):
    assert tel_href(phone) == expected


def test_whatsapp_href_without_number_is_empty():
    assert whatsapp_href({"site": SiteSettings()}) == ""
    assert whatsapp_href({}) == ""


def test_whatsapp_href_default_and_product_messages():
    site = SiteSettings(whatsapp_number="919812345678")

    general = whatsapp_href({"site": site})
    product = whatsapp_href({"site": site}, "Eco Dish Mate")

    assert general == (
        "https://wa.me/919812345678?text=Hi%2C%20I%27d%20like%20to%20know%20more%20about"
        "%20HOMEEASE%20products."
    )
    assert (
        product
        == "https://wa.me/919812345678?text=Hi%2C%20I%27m%20interested%20in%20Eco%20Dish%20Mate."
    )


def test_main_nav_marks_products_active_on_a_product_page():
    request = RequestFactory().get("/products/eco-dish-mate/")
    request.resolver_match = resolve("/products/eco-dish-mate/")

    items = main_nav({"request": request})["items"]

    assert [i["label"] for i in items if i["active"]] == ["Products"]


def test_main_nav_without_request():
    assert not any(item["active"] for item in main_nav({})["items"])
