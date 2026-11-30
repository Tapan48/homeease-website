from django.db import models
from django.utils.html import format_html

# Django 6 makes URL fields assume https:// when the scheme is left out; opt in now.
URL_FIELD_HTTPS = {models.URLField: {"assume_scheme": "https"}}


def thumbnail(image, height=60):
    """Small preview of an uploaded image for admin lists and inlines."""
    if not image:
        return "—"
    return format_html(
        '<img src="{}" alt="" style="height:{}px;width:auto;border-radius:4px">',
        image.url,
        height,
    )
