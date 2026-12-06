from django.db.models import Case, Count, Q, Value, When
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_GET

from .models import Product, ProductCategory


@require_GET
def product_list(request):
    products = Product.objects.filter(is_published=True).select_related("category")
    # Only offer tabs for categories that have something to show.
    # order_by is required: Django drops Meta.ordering on GROUP BY (annotate) queries.
    categories = (
        ProductCategory.objects.annotate(
            published=Count("products", filter=Q(products__is_published=True))
        )
        .filter(published__gt=0)
        .order_by("sort_order", "name")
    )
    current = next((c for c in categories if c.slug == request.GET.get("category")), None)
    if current:
        products = products.filter(category=current)
    base = reverse("catalog:list")
    tabs = [{"url": base, "label": "All", "active": current is None}] + [
        {"url": f"{base}?category={c.slug}", "label": c.name, "active": c == current}
        for c in categories
    ]
    return render(
        request,
        "catalog/product_list.html",
        {"products": products, "tabs": tabs, "current_category": current},
    )


@require_GET
def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category").prefetch_related("images", "features", "specs"),
        slug=slug,
        is_published=True,
    )
    others = Product.objects.filter(is_published=True).exclude(pk=product.pk)
    if product.category_id:
        # Prefer products from the same category.
        same_first = Case(When(category_id=product.category_id, then=Value(0)), default=Value(1))
        others = others.order_by(same_first, "sort_order", "name")
    return render(
        request,
        "catalog/product_detail.html",
        {"product": product, "others": others[:3], "whatsapp_product": product.name},
    )
