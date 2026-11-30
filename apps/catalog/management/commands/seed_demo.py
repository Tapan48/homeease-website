from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.catalog.models import Product
from apps.pages.models import SiteSettings

PLACEHOLDER = "[Placeholder]"

PRODUCTS = [
    {
        "name": "Eco Anant Vastra",
        "slug": "eco-anant-vastra",
        "tagline": "Clothes washing system",
    },
    {
        "name": "Eco Dish Mate",
        "slug": "eco-dish-mate",
        "tagline": "Dishwashing system",
    },
    {
        "name": "Smart Water Systems",
        "slug": "smart-water-systems",
        "tagline": "Water management for homes",
    },
]

FEATURES = ["Feature one", "Feature two", "Feature three"]
SPEC_LABELS = ["Power supply", "Dimensions", "Warranty"]


class Command(BaseCommand):
    help = (
        "Create the three HOMEEASE products with placeholder text so pages render during "
        "development. Safe to re-run: existing products are never changed."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--allow-production",
            action="store_true",
            help="Run even when DEBUG is off. Placeholder products would appear on the live site.",
        )

    @transaction.atomic
    def handle(self, *args, allow_production=False, **options):
        if not settings.DEBUG and not allow_production:
            raise CommandError(
                "DEBUG is off. Refusing to add placeholder products to a live site. "
                "Pass --allow-production if you really mean it."
            )

        SiteSettings.load()
        created = 0
        for order, data in enumerate(PRODUCTS, start=1):
            product, is_new = Product.objects.get_or_create(
                slug=data["slug"],
                defaults={
                    "name": data["name"],
                    "tagline": data["tagline"],
                    "summary": f"{PLACEHOLDER} Two or three sentences about {data['name']}.",
                    "problem": f"{PLACEHOLDER} What problem does {data['name']} solve?",
                    "solution": f"{PLACEHOLDER} How does {data['name']} solve it?",
                    "how_it_works": f"{PLACEHOLDER} How does {data['name']} work, step by step?",
                    "is_published": True,
                    "is_featured": True,
                    "sort_order": order,
                },
            )
            if not is_new:
                continue
            created += 1
            for i, title in enumerate(FEATURES):
                product.features.create(
                    title=f"{PLACEHOLDER} {title}", text="Describe this feature.", sort_order=i
                )
            for i, label in enumerate(SPEC_LABELS):
                product.specs.create(label=label, value="To be confirmed", sort_order=i)

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete: {created} product(s) created, "
                f"{len(PRODUCTS) - created} already existed."
            )
        )
