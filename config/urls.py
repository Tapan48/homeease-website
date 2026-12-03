from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from apps.seo.sitemaps import SITEMAPS
from apps.seo.views import robots_txt
from common.views import health_check

admin.site.index_title = "Manage the website"  # titles and branding: UNFOLD in settings

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check, name="health"),
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="sitemap"),
    path("robots.txt", robots_txt, name="robots"),
    path("products/", include("apps.catalog.urls")),
    path("enquire/", include("apps.enquiries.urls")),
    path("", include("apps.pages.urls")),
]

# Serve uploaded photos in local development. Production serves media from S3 (Phase 5).
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
