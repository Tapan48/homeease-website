import csv

from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone

from common.admin import BaseModelAdmin

from .models import Enquiry

# What the customer typed; kept read-only on existing enquiries so it can't be changed by mistake.
SUBMITTED_FIELDS = ["name", "phone", "email", "city", "product", "message", "source_page"]

CSV_COLUMNS = [
    ("Received", lambda e: timezone.localtime(e.created_at).strftime("%Y-%m-%d %H:%M")),
    ("Name", lambda e: e.name),
    ("Phone", lambda e: e.phone),
    ("Email", lambda e: e.email),
    ("City", lambda e: e.city),
    ("Product", lambda e: e.product.name if e.product else ""),
    ("Message", lambda e: e.message),
    ("Sent from page", lambda e: e.source_page),
    ("Status", lambda e: e.get_status_display()),
    ("Our notes", lambda e: e.notes),
]


def csv_safe(value):
    """Stop spreadsheet apps from running customer text as a formula."""
    text = str(value)
    return f"'{text}" if text[:1] in ("=", "+", "-", "@") else text


@admin.register(Enquiry)
class EnquiryAdmin(BaseModelAdmin):
    list_display = ["created_at", "name", "phone", "city", "product", "status"]
    list_display_links = ["created_at", "name"]
    list_editable = ["status"]
    list_filter = ["status", "product", "created_at"]
    search_fields = ["name", "phone", "email", "city", "message"]
    date_hierarchy = "created_at"
    actions = ["export_csv"]
    fieldsets = [
        ("From the customer", {"fields": SUBMITTED_FIELDS}),
        ("Follow-up", {"fields": ["status", "notes", "created_at"]}),
    ]

    def get_readonly_fields(self, request, obj=None):
        if obj is None:  # adding an enquiry taken over the phone
            return ["created_at"]
        return [*SUBMITTED_FIELDS, "created_at"]

    @admin.action(description="Export selected enquiries to CSV (Excel)")
    def export_csv(self, request, queryset):
        stamp = timezone.localtime().strftime("%Y-%m-%d")
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="enquiries-{stamp}.csv"'
        response.write("﻿")  # BOM so Excel opens UTF-8 (e.g. Hindi names) correctly
        writer = csv.writer(response)
        writer.writerow([title for title, _ in CSV_COLUMNS])
        for enquiry in queryset.select_related("product"):
            writer.writerow([csv_safe(get(enquiry)) for _, get in CSV_COLUMNS])
        return response
