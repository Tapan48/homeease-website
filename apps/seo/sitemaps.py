from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.catalog.models import Product


class StaticPagesSitemap(Sitemap):
    changefreq = "monthly"

    # (url name, priority)
    PAGES = [
        ("pages:home", 1.0),
        ("catalog:list", 0.9),
        ("pages:technology", 0.6),
        ("pages:gallery", 0.6),
        ("pages:about", 0.6),
        ("pages:contact", 0.7),
        ("enquiries:enquire", 0.5),
    ]

    def items(self):
        return self.PAGES

    def location(self, item):
        return reverse(item[0])

    def priority(self, item):
        return item[1]


class ProductSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return Product.objects.filter(is_published=True)

    def lastmod(self, product):
        return product.updated_at


SITEMAPS = {"pages": StaticPagesSitemap, "products": ProductSitemap}
