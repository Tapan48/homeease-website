from django.shortcuts import render
from django.views.decorators.http import require_GET

from apps.catalog.models import Product

from .models import GalleryItem, PageSection, Testimonial


def _sections(page):
    return PageSection.objects.filter(page=page, is_published=True)


@require_GET
def home(request):
    published = Product.objects.filter(is_published=True)
    featured = list(published.filter(is_featured=True)[:6]) or list(published[:3])
    return render(
        request,
        "pages/home.html",
        {
            "featured": featured,
            "why_points": _sections(PageSection.Page.HOME_WHY),
            "testimonials": Testimonial.objects.filter(is_published=True)[:3],
        },
    )


@require_GET
def technology(request):
    return render(
        request,
        "pages/sections_page.html",
        {
            "page_title": "Technology",
            "intro": "How we design, build and test our products.",
            "sections": _sections(PageSection.Page.TECHNOLOGY),
        },
    )


@require_GET
def about(request):
    return render(
        request,
        "pages/sections_page.html",
        {
            "page_title": "About us",
            "intro": "Who we are and how our products came about.",
            "sections": _sections(PageSection.Page.ABOUT),
        },
    )


@require_GET
def gallery(request):
    categories = GalleryItem.Category
    current = request.GET.get("category", "")
    if current not in categories.values:
        current = ""
    photos = GalleryItem.objects.filter(is_published=True)
    if current:
        photos = photos.filter(category=current)
    return render(
        request,
        "pages/gallery.html",
        {"photos": photos, "categories": categories.choices, "current": current},
    )


@require_GET
def contact(request):
    return render(request, "pages/contact.html")
