from django.contrib import admin
from django.shortcuts import redirect
from django.urls import reverse

from common.admin import URL_FIELD_HTTPS, thumbnail

from .models import GalleryItem, SiteSettings, Testimonial


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    formfield_overrides = URL_FIELD_HTTPS
    fieldsets = [
        (None, {"fields": ["business_name", "tagline"]}),
        ("Contact", {"fields": ["phone", "whatsapp_number", "email", "address", "maps_url"]}),
        ("Social media", {"fields": ["facebook_url", "instagram_url", "youtube_url"]}),
    ]

    def changelist_view(self, request, extra_context=None):
        # There is only one record, so skip the list and open it directly.
        obj = SiteSettings.load()
        return redirect(reverse("admin:pages_sitesettings_change", args=[obj.pk]))

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ["preview", "__str__", "category", "is_published", "sort_order"]
    list_display_links = ["preview", "__str__"]
    list_editable = ["is_published", "sort_order"]
    list_filter = ["category", "is_published"]
    search_fields = ["title", "alt_text", "caption"]
    fields = [
        "preview",
        "image",
        "alt_text",
        "title",
        "caption",
        "category",
        "is_published",
        "sort_order",
    ]
    readonly_fields = ["preview"]

    @admin.display(description="Photo")
    def preview(self, obj):
        return thumbnail(obj.image)


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ["name", "location", "product", "is_published", "sort_order"]
    list_editable = ["is_published", "sort_order"]
    list_filter = ["is_published", "product"]
    search_fields = ["name", "location", "quote"]
