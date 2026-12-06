"""Tags for <head>: captured blocks, canonical URL, share image and JSON-LD."""

import json

from django import template
from django.utils.safestring import mark_safe

from common.images import OG_HEIGHT, OG_WIDTH

register = template.Library()

# Same escapes as Django's json_script: admin text can never close the <script> tag.
_JSON_SCRIPT_ESCAPES = {ord(">"): "\\u003E", ord("<"): "\\u003C", ord("&"): "\\u0026"}


class CaptureNode(template.Node):
    def __init__(self, nodelist, var):
        self.nodelist = nodelist
        self.var = var

    def render(self, context):
        # Rendered output is already autoescaped, so it's safe to reuse as-is.
        context[self.var] = mark_safe(self.nodelist.render(context).strip())
        return ""


@register.tag
def capture(parser, token):
    """{% capture page_title %}...{% endcapture %}: render once, reuse as {{ page_title }}.

    Lets the <title> block also fill og:title without defining the block twice.
    """
    bits = token.split_contents()
    if len(bits) != 2:
        raise template.TemplateSyntaxError("Usage: {% capture var_name %}...{% endcapture %}")
    nodelist = parser.parse(("endcapture",))
    parser.delete_first_token()
    return CaptureNode(nodelist, bits[1])


def _absolute(request, url):
    return request.build_absolute_uri(url) if request else url


@register.simple_tag(takes_context=True)
def canonical_url(context):
    """This page's absolute URL without the query string (/gallery/?category=x -> /gallery/)."""
    request = context.get("request")
    return _absolute(request, request.path) if request else ""


@register.inclusion_tag("includes/og_image.html", takes_context=True)
def og_image_tags(context, image, alt=""):
    """og:image + size + alt for a 1200x630 rendition (see common.images.og_image)."""
    return {
        "url": _absolute(context.get("request"), image.url),
        "width": OG_WIDTH,
        "height": OG_HEIGHT,
        "alt": alt,
    }


def _script(data):
    payload = json.dumps(data, ensure_ascii=False).translate(_JSON_SCRIPT_ESCAPES)
    return mark_safe(f'<script type="application/ld+json">{payload}</script>')


@register.simple_tag(takes_context=True)
def organization_jsonld(context):
    site = context.get("site")
    request = context.get("request")
    if not site:
        return ""
    data = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": site.business_name,
        "url": _absolute(request, "/"),
        "slogan": site.tagline,
    }
    if site.phone:
        data["telephone"] = site.phone
    if site.email:
        data["email"] = site.email
    if site.address:
        data["address"] = {
            "@type": "PostalAddress",
            "streetAddress": " ".join(site.address.split()),
            "addressCountry": "IN",
        }
    same_as = [u for u in (site.facebook_url, site.instagram_url, site.youtube_url) if u]
    if same_as:
        data["sameAs"] = same_as
    return _script(data)


@register.simple_tag(takes_context=True)
def product_jsonld(context, product):
    """Product + breadcrumb JSON-LD.

    No offers, prices or ratings: we don't publish them, so we don't invent them.
    """
    site = context.get("site")
    request = context.get("request")
    url = _absolute(request, product.get_absolute_url())
    item = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": product.name,
        "url": url,
        "brand": {"@type": "Brand", "name": site.business_name if site else "HOMEEASE"},
    }
    if product.category_id:
        item["category"] = product.category.name
    description = product.seo_description or product.summary or product.tagline
    if description:
        item["description"] = description
    if product.hero_image:
        item["image"] = [
            _absolute(request, product.hero_og.url),
            _absolute(request, product.hero_large.url),
        ]
    breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Products",
                "item": _absolute(request, "/products/"),
            },
            {"@type": "ListItem", "position": 2, "name": product.name, "item": url},
        ],
    }
    return _script(item) + _script(breadcrumb)
