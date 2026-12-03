import json
import re

import pytest
from django.core.exceptions import ValidationError
from django.template import Context, Template, TemplateSyntaxError
from django.urls import reverse

from apps.catalog.models import Product
from apps.pages.models import SiteSettings

pytestmark = pytest.mark.django_db

PAGES = [
    "pages:home",
    "catalog:list",
    "pages:technology",
    "pages:gallery",
    "pages:about",
    "pages:contact",
    "enquiries:enquire",
]


def meta(html, attr, name):
    match = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)">', html)
    return match.group(1) if match else None


def jsonld_blocks(html):
    return [
        json.loads(block)
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    ]


@pytest.fixture
def product():
    return Product.objects.create(
        name="Eco Dish Mate",
        slug="eco-dish-mate",
        summary="A dishwashing system for Indian kitchens.",
        is_published=True,
    )


class TestHeadTags:
    @pytest.mark.parametrize("name", PAGES)
    def test_every_page_has_title_description_canonical_and_open_graph(self, client, name):
        html = client.get(reverse(name)).content.decode()
        title = re.search(r"<title>(.*?)</title>", html).group(1)
        canonical = re.search(r'<link rel="canonical" href="([^"]+)">', html).group(1)

        assert title
        assert meta(html, "name", "description")
        assert canonical == f"http://testserver{reverse(name)}"
        assert meta(html, "property", "og:url") == canonical
        assert meta(html, "property", "og:title") == title
        assert meta(html, "property", "og:description") == meta(html, "name", "description")
        assert meta(html, "property", "og:locale") == "en_IN"
        assert meta(html, "name", "twitter:card") == "summary_large_image"
        assert 'rel="icon" href="/static/favicon.svg"' in html
        assert 'name="robots"' not in html

    def test_canonical_drops_the_query_string(self, client):
        html = client.get(reverse("pages:gallery"), {"category": "testing"}).content.decode()

        assert '<link rel="canonical" href="http://testserver/gallery/">' in html

    def test_thank_you_page_is_noindex(self, client):
        html = client.get(reverse("enquiries:thanks")).content.decode()

        assert '<meta name="robots" content="noindex">' in html

    def test_product_page_uses_seo_fields_and_product_type(self, client, product):
        product.seo_title = "Dishwasher for Indian kitchens"
        product.seo_description = "Compact dishwasher designed in India."
        product.save()

        html = client.get(product.get_absolute_url()).content.decode()

        assert meta(html, "property", "og:type") == "product"
        assert meta(html, "property", "og:title") == "Dishwasher for Indian kitchens · HOMEEASE"
        assert meta(html, "property", "og:description") == "Compact dishwasher designed in India."

    def test_text_with_quotes_is_escaped_once(self, client, product):
        product.seo_title = 'Say "hello" & more'
        product.save()

        html = client.get(product.get_absolute_url()).content.decode()

        assert "<title>Say &quot;hello&quot; &amp; more · HOMEEASE</title>" in html
        assert 'content="Say &quot;hello&quot; &amp; more · HOMEEASE"' in html


class TestShareImage:
    def test_no_share_image_means_no_og_image(self, client):
        html = client.get(reverse("pages:home")).content.decode()

        assert "og:image" not in html

    def test_site_share_image_on_ordinary_pages(self, client, image_file):
        site = SiteSettings.load()
        site.share_image = image_file("share.png")
        site.share_image_alt = "HOMEEASE products"
        site.save()

        html = client.get(reverse("pages:about")).content.decode()

        image_url = meta(html, "property", "og:image")
        assert image_url.startswith("http://testserver/media/CACHE/")
        assert image_url.endswith(".jpg")
        assert meta(html, "property", "og:image:width") == "1200"
        assert meta(html, "property", "og:image:height") == "630"
        assert meta(html, "property", "og:image:alt") == "HOMEEASE products"
        assert meta(html, "name", "twitter:image") == image_url

    def test_product_photo_wins_on_product_pages(self, client, product, image_file):
        product.hero_image = image_file("hero.png")
        product.hero_image_alt = "Dishwasher front"
        product.save()

        html = client.get(product.get_absolute_url()).content.decode()

        assert meta(html, "property", "og:image:alt") == "Dishwasher front"
        assert product.hero_og.width == 1200
        assert product.hero_og.height == 630

    def test_product_without_photo_falls_back_to_site_image(self, client, product, image_file):
        site = SiteSettings.load()
        site.share_image = image_file("share.png")
        site.share_image_alt = "HOMEEASE products"
        site.save()

        html = client.get(product.get_absolute_url()).content.decode()

        assert meta(html, "property", "og:image:alt") == "HOMEEASE products"

    def test_share_image_needs_a_description(self, image_file):
        site = SiteSettings(share_image=image_file())

        with pytest.raises(ValidationError) as exc:
            site.full_clean()

        assert "share_image_alt" in exc.value.message_dict


class TestStructuredData:
    def test_minimal_organization(self, client):
        html = client.get(reverse("pages:home")).content.decode()

        (org,) = jsonld_blocks(html)
        assert org == {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": "HOMEEASE",
            "url": "http://testserver/",
            "slogan": "Smart Products. Easier Living.",
        }

    def test_organization_with_contact_details(self, client):
        site = SiteSettings.load()
        site.phone = "+91 98123 45678"
        site.email = "info@example.com"
        site.address = "12 Example Road,\nPune"
        site.instagram_url = "https://instagram.com/homeease"
        site.save()

        (org,) = jsonld_blocks(client.get(reverse("pages:contact")).content.decode())

        assert org["telephone"] == "+91 98123 45678"
        assert org["email"] == "info@example.com"
        assert org["address"] == {
            "@type": "PostalAddress",
            "streetAddress": "12 Example Road, Pune",
            "addressCountry": "IN",
        }
        assert org["sameAs"] == ["https://instagram.com/homeease"]

    def test_product_and_breadcrumb(self, client, product, image_file):
        product.hero_image = image_file("hero.png")
        product.hero_image_alt = "Front"
        product.save()

        blocks = jsonld_blocks(client.get(product.get_absolute_url()).content.decode())

        org, item, breadcrumb = blocks
        assert org["@type"] == "Organization"
        assert item["@type"] == "Product"
        assert item["name"] == "Eco Dish Mate"
        assert item["url"] == "http://testserver/products/eco-dish-mate/"
        assert item["brand"] == {"@type": "Brand", "name": "HOMEEASE"}
        assert item["description"] == "A dishwashing system for Indian kitchens."
        assert item["image"][0].endswith(".jpg")
        assert "offers" not in item and "aggregateRating" not in item
        assert [e["name"] for e in breadcrumb["itemListElement"]] == ["Products", "Eco Dish Mate"]

    def test_admin_text_cannot_break_out_of_the_script_tag(self, client, product):
        product.summary = "</script><script>alert(1)</script>"
        product.save()

        html = client.get(product.get_absolute_url()).content.decode()

        assert "<script>alert(1)" not in html
        assert "\\u003C/script\\u003E" in html
        _, item, _ = jsonld_blocks(html)
        assert item["description"] == "</script><script>alert(1)</script>"


class TestDiscovery:
    def test_robots_txt(self, client):
        response = client.get("/robots.txt")

        assert response["Content-Type"] == "text/plain; charset=utf-8"
        text = response.content.decode()
        assert "Disallow: /admin/" in text
        assert "Disallow: /enquire/thanks/" in text
        assert "Sitemap: http://testserver/sitemap.xml" in text

    def test_sitemap_lists_pages_and_published_products_only(self, client, product):
        Product.objects.create(name="Draft", slug="draft")

        xml = client.get("/sitemap.xml").content.decode()
        locations = re.findall(r"<loc>(.*?)</loc>", xml)

        assert "http://testserver/" in locations
        assert "http://testserver/contact/" in locations
        assert "http://testserver/products/eco-dish-mate/" in locations
        assert "http://testserver/products/draft/" not in locations
        assert "<lastmod>" in xml


class TestTags:
    def test_capture_requires_a_variable_name(self):
        with pytest.raises(TemplateSyntaxError):
            Template("{% load seo_tags %}{% capture %}x{% endcapture %}")

    def test_tags_without_request_or_site(self):
        html = Template(
            "{% load seo_tags %}[{% canonical_url %}][{% organization_jsonld %}]"
        ).render(Context({}))

        assert html == "[][]"

    def test_product_jsonld_without_request_or_site(self, product):
        html = Template("{% load seo_tags %}{% product_jsonld product %}").render(
            Context({"product": product})
        )

        item, _ = jsonld_blocks(html)
        assert item["url"] == "/products/eco-dish-mate/"
        assert item["brand"]["name"] == "HOMEEASE"
