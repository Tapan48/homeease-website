from django.db import models
from django.utils.html import format_html
from unfold.admin import ModelAdmin


class BaseModelAdmin(ModelAdmin):
    """Base for every admin in this project: Unfold styling plus our shared defaults.

    Unfold merges these overrides into its own widget overrides when the admin is created.
    """

    # Django 6 makes URL fields assume https:// when the scheme is left out; opt in now.
    formfield_overrides = {models.URLField: {"assume_scheme": "https"}}
    warn_unsaved_form = True


def thumbnail(image, height=60):
    """Small preview of an uploaded image for admin lists and inlines."""
    if not image:
        return "—"
    return format_html(
        '<img src="{}" alt="" style="height:{}px;width:auto;border-radius:4px">',
        image.url,
        height,
    )
