from django.contrib import admin
from django.db.models import Count
from unfold.admin import TabularInline

from common.admin import BaseModelAdmin, thumbnail

from .models import Product, ProductCategory, ProductFeature, ProductImage, ProductSpec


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


@admin.register(ProductCategory)
class ProductCategoryAdmin(BaseModelAdmin):
    list_display = ["name", "product_count"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ["name"]}
    ordering_field = "sort_order"  # drag rows in the list to reorder
    hide_ordering_field = True
    fields = ["name", "slug", "sort_order"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(product_total=Count("products"))

    @admin.display(description="Products", ordering="product_total")
    def product_count(self, obj):
        return obj.product_total


@admin.register(Product)
class ProductAdmin(BaseModelAdmin):
    list_display = ["preview", "name", "category", "is_published", "is_featured", "updated_at"]
    list_display_links = ["preview", "name"]
    list_editable = ["is_published", "is_featured"]
    list_filter = ["category", "is_published", "is_featured"]
    list_select_related = ["category"]
    search_fields = ["name", "tagline", "summary"]
    prepopulated_fields = {"slug": ["name"]}
    ordering_field = "sort_order"  # drag rows in the list to reorder
    hide_ordering_field = True
    inlines = [ProductImageInline, ProductFeatureInline, ProductSpecInline]
    fieldsets = [
        (None, {"fields": ["name", "slug", "category", "tagline", "summary"]}),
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
