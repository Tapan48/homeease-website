from django.contrib import admin
from unfold.admin import TabularInline

from common.admin import BaseModelAdmin, thumbnail

from .models import Product, ProductFeature, ProductImage, ProductSpec


class SortableInline(TabularInline):
    """Rows are reordered by dragging; the sort_order number stays hidden."""

    ordering_field = "sort_order"
    hide_ordering_field = True
    extra = 1


class ProductImageInline(SortableInline):
    model = ProductImage
    fields = ["preview", "image", "alt_text", "caption", "sort_order"]
    readonly_fields = ["preview"]

    @admin.display(description="Preview")
    def preview(self, obj):
        return thumbnail(obj.image)


class ProductFeatureInline(SortableInline):
    model = ProductFeature
    fields = ["title", "text", "sort_order"]


class ProductSpecInline(SortableInline):
    model = ProductSpec
    fields = ["label", "value", "sort_order"]


@admin.register(Product)
class ProductAdmin(BaseModelAdmin):
    list_display = ["preview", "name", "is_published", "is_featured", "updated_at"]
    list_display_links = ["preview", "name"]
    list_editable = ["is_published", "is_featured"]
    list_filter = ["is_published", "is_featured"]
    search_fields = ["name", "tagline", "summary"]
    prepopulated_fields = {"slug": ["name"]}
    ordering_field = "sort_order"  # drag rows in the list to reorder
    hide_ordering_field = True
    inlines = [ProductImageInline, ProductFeatureInline, ProductSpecInline]
    fieldsets = [
        (None, {"fields": ["name", "slug", "tagline", "summary"]}),
        ("Product story", {"fields": ["problem", "solution", "how_it_works"]}),
        (
            "Photo, video and brochure",
            {"fields": ["hero_image", "hero_image_alt", "video_url", "brochure"]},
        ),
        ("On the website", {"fields": ["is_published", "is_featured", "sort_order"]}),
        (
            "Google search",
            {"fields": ["seo_title", "seo_description"], "classes": ["collapse"]},
        ),
    ]

    @admin.display(description="Photo")
    def preview(self, obj):
        return thumbnail(obj.hero_image)
