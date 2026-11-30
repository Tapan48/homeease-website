from django.contrib import admin

from common.admin import URL_FIELD_HTTPS, thumbnail

from .models import Product, ProductFeature, ProductImage, ProductSpec


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ["preview", "image", "alt_text", "caption", "sort_order"]
    readonly_fields = ["preview"]

    @admin.display(description="Preview")
    def preview(self, obj):
        return thumbnail(obj.image)


class ProductFeatureInline(admin.TabularInline):
    model = ProductFeature
    extra = 1


class ProductSpecInline(admin.TabularInline):
    model = ProductSpec
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["preview", "name", "is_published", "is_featured", "sort_order", "updated_at"]
    list_display_links = ["preview", "name"]
    list_editable = ["is_published", "is_featured", "sort_order"]
    list_filter = ["is_published", "is_featured"]
    search_fields = ["name", "tagline", "summary"]
    prepopulated_fields = {"slug": ["name"]}
    inlines = [ProductImageInline, ProductFeatureInline, ProductSpecInline]
    formfield_overrides = URL_FIELD_HTTPS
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
