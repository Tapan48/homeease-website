import pytest

from apps.catalog.models import Product
from apps.enquiries.models import Enquiry

pytestmark = pytest.mark.django_db


def test_new_enquiry_defaults_and_str():
    enquiry = Enquiry.objects.create(name="Asha", phone="9812345678")

    assert enquiry.status == Enquiry.Status.NEW
    assert str(enquiry) == "Asha (9812345678)"


def test_newest_first():
    first = Enquiry.objects.create(name="First", phone="1")
    second = Enquiry.objects.create(name="Second", phone="2")

    assert list(Enquiry.objects.all()) == [second, first]


def test_deleting_a_product_keeps_its_enquiries():
    product = Product.objects.create(name="Eco Dish Mate", slug="eco-dish-mate")
    enquiry = Enquiry.objects.create(name="Asha", phone="1", product=product)

    product.delete()
    enquiry.refresh_from_db()

    assert enquiry.product is None
