from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET

from .models import Product


@require_GET
def product_list(request):
    return render(
        request,
        "catalog/product_list.html",
        {"products": Product.objects.filter(is_published=True)},
    )


@require_GET
def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.prefetch_related("images", "features", "specs"),
        slug=slug,
        is_published=True,
    )
    others = Product.objects.filter(is_published=True).exclude(pk=product.pk)[:3]
    return render(
        request,
        "catalog/product_detail.html",
        {"product": product, "others": others, "whatsapp_product": product.name},
    )
