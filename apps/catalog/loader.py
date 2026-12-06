from django.db import transaction

from .catalog_data import CATEGORIES, PRODUCTS
from .models import Product, ProductCategory


@transaction.atomic
def load_catalog():
    """Create missing categories and products (as drafts). Never changes what already exists,
    except giving an existing product its category when it has none.

    Returns (categories_created, products_created).
    """
    categories = {}
    categories_created = 0
    for slug, name, order in CATEGORIES:
        category, created = ProductCategory.objects.get_or_create(
            slug=slug, defaults={"name": name, "sort_order": order}
        )
        categories[slug] = category
        categories_created += created

    products_created = 0
    for order, data in enumerate(PRODUCTS, start=1):
        category = categories[data["category"]]
        product, created = Product.objects.get_or_create(
            slug=data["slug"],
            defaults={
                "name": data["name"],
                "tagline": data["tagline"],
                "category": category,
                "sort_order": order,
                "is_published": False,
            },
        )
        products_created += created
        if not created and product.category_id is None:
            product.category = category
            product.save(update_fields=["category", "updated_at"])
    return categories_created, products_created
