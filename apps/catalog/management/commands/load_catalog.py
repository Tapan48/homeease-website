from django.core.management.base import BaseCommand

from apps.catalog.loader import load_catalog


class Command(BaseCommand):
    help = (
        "Add the HOMEEASE product categories and products (as drafts) that don't exist yet. "
        "Safe on the live site and safe to re-run: nothing that exists is changed."
    )

    def handle(self, *args, **options):
        categories, products = load_catalog()
        self.stdout.write(
            self.style.SUCCESS(
                f"Catalog loaded: {categories} new categor{'y' if categories == 1 else 'ies'}, "
                f"{products} new draft product(s)."
            )
        )
