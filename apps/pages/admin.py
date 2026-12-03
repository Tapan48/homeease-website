from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as DjangoGroupAdmin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.models import Group, User
from django.shortcuts import redirect
from django.urls import reverse
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from common.admin import BaseModelAdmin, thumbnail

from .models import GalleryItem, PageSection, SiteSettings, Testimonial


@admin.register(SiteSettings)
class SiteSettingsAdmin(BaseModelAdmin):
    fieldsets = [
        (None, {"fields": ["business_name", "tagline"]}),
        ("Home page", {"fields": ["hero_text", "story_teaser"]}),
        ("Contact", {"fields": ["phone", "whatsapp_number", "email", "address", "maps_url"]}),
        ("Social media", {"fields": ["facebook_url", "instagram_url", "youtube_url"]}),
        ("Enquiries", {"fields": ["enquiry_email"]}),
        ("Sharing and Google", {"fields": ["share_image", "share_image_alt"]}),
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
class GalleryItemAdmin(BaseModelAdmin):
    list_display = ["preview", "__str__", "category", "is_published"]
    list_display_links = ["preview", "__str__"]
    list_editable = ["is_published"]
    list_filter = ["category", "is_published"]
    search_fields = ["title", "alt_text", "caption"]
    ordering_field = "sort_order"  # drag rows in the list to reorder
    hide_ordering_field = True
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
class TestimonialAdmin(BaseModelAdmin):
    list_display = ["name", "location", "product", "is_published"]
    list_editable = ["is_published"]
    list_filter = ["is_published", "product"]
    search_fields = ["name", "location", "quote"]
    ordering_field = "sort_order"
    hide_ordering_field = True


@admin.register(PageSection)
class PageSectionAdmin(BaseModelAdmin):
    list_display = ["heading", "page", "preview", "is_published"]
    list_editable = ["is_published"]
    list_filter = ["page", "is_published"]
    search_fields = ["heading", "text"]
    ordering_field = "sort_order"  # drag rows in the list to reorder
    hide_ordering_field = True
    fields = ["page", "heading", "text", "image", "image_alt", "is_published", "sort_order"]

    @admin.display(description="Photo")
    def preview(self, obj):
        return thumbnail(obj.image)


# Re-register Django's user and group admins with Unfold's styling.
admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(DjangoUserAdmin, BaseModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(DjangoGroupAdmin, BaseModelAdmin):
    pass
