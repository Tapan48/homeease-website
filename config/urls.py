from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from common.views import health_check

admin.site.site_header = "HOMEEASE admin"
admin.site.site_title = "HOMEEASE admin"
admin.site.index_title = "Manage the website"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check, name="health"),
    path("", include("apps.pages.urls")),
]

# Serve uploaded photos in local development. Production serves media from S3 (Phase 5).
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
