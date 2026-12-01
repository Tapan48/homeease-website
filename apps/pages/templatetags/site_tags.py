import re
from urllib.parse import quote

from django import template
from django.urls import reverse

register = template.Library()

# (url name, label, url names that mark this item as the current page)
NAV_ITEMS = [
    ("pages:home", "Home", {"pages:home"}),
    ("catalog:list", "Products", {"catalog:list", "catalog:detail"}),
    ("pages:technology", "Technology", {"pages:technology"}),
    ("pages:gallery", "Gallery", {"pages:gallery"}),
    ("pages:about", "About", {"pages:about"}),
    ("pages:contact", "Contact", {"pages:contact"}),
]


@register.inclusion_tag("includes/nav.html", takes_context=True)
def main_nav(context, mobile=False):
    match = getattr(context.get("request"), "resolver_match", None)
    current = match.view_name if match else ""
    items = [
        {"url": reverse(name), "label": label, "active": current in active_for}
        for name, label, active_for in NAV_ITEMS
    ]
    return {"items": items, "mobile": mobile}


@register.simple_tag(takes_context=True)
def whatsapp_href(context, product_name=""):
    """wa.me link with a ready-made first message, or "" when no WhatsApp number is set."""
    site = context.get("site")
    if not site or not site.whatsapp_link:
        return ""
    if product_name:
        message = f"Hi, I'm interested in {product_name}."
    else:
        message = f"Hi, I'd like to know more about {site.business_name} products."
    return f"{site.whatsapp_link}?text={quote(message)}"


@register.filter
def tel_href(phone):
    """'+91 98123-45678' -> 'tel:+919812345678'."""
    digits = re.sub(r"[^\d+]", "", phone or "")
    return f"tel:{digits}" if digits else ""
