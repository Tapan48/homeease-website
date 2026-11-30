import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.catalog.models import (
    Product,
    ProductFeature,
    ProductImage,
    ProductSpec,
    youtube_video_id,
)


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://www.youtube.com/watch?v=abc123", "abc123"),
        ("https://youtube.com/watch?v=abc123&t=10s", "abc123"),
        ("https://m.youtube.com/watch?v=abc123", "abc123"),
        ("https://youtu.be/abc123", "abc123"),
        ("https://youtu.be/abc123?si=xyz", "abc123"),
        ("https://www.youtube.com/shorts/abc123", "abc123"),
        ("https://www.youtube.com/embed/abc123", "abc123"),
        ("https://vimeo.com/123", None),
        ("https://www.youtube.com/channel/xyz", None),
        ("https://www.youtube.com/watch", None),
        ("https://youtu.be/", None),
        ("", None),
    ],
)
def test_youtube_video_id(url, expected):
    assert youtube_video_id(url) == expected


@pytest.mark.django_db
class TestProduct:
    def make(self, **kwargs):
        defaults = {"name": "Eco Anant Vastra", "slug": "eco-anant-vastra"}
        return Product.objects.create(**(defaults | kwargs))

    def test_str_and_defaults(self):
        product = self.make()

        assert str(product) == "Eco Anant Vastra"
        assert product.is_published is False
        assert product.is_featured is False

    def test_ordered_by_sort_order_then_name(self):
        self.make(name="B", slug="b", sort_order=1)
        self.make(name="A", slug="a", sort_order=1)
        self.make(name="C", slug="c", sort_order=0)

        assert [p.name for p in Product.objects.all()] == ["C", "A", "B"]

    def test_youtube_id_from_video_url(self):
        product = self.make(video_url="https://youtu.be/abc123")

        assert product.youtube_id == "abc123"

    def test_rejects_non_youtube_video(self):
        product = Product(name="X", slug="x", video_url="https://vimeo.com/123")

        with pytest.raises(ValidationError) as exc:
            product.full_clean()

        assert "video_url" in exc.value.message_dict

    def test_main_photo_needs_a_description(self, image_file):
        product = Product(name="X", slug="x", hero_image=image_file())

        with pytest.raises(ValidationError) as exc:
            product.full_clean()

        assert "hero_image_alt" in exc.value.message_dict

    def test_main_photo_with_description_is_valid(self, image_file):
        product = Product(name="X", slug="x", hero_image=image_file(), hero_image_alt="Front view")

        product.full_clean()

    def test_brochure_must_be_pdf(self):
        product = Product(
            name="X", slug="x", brochure=SimpleUploadedFile("brochure.docx", b"not a pdf")
        )

        with pytest.raises(ValidationError) as exc:
            product.full_clean()

        assert "brochure" in exc.value.message_dict

    def test_children_ordered_by_sort_order(self):
        product = self.make()
        ProductFeature.objects.create(product=product, title="Second", sort_order=2)
        ProductFeature.objects.create(product=product, title="First", sort_order=1)
        ProductSpec.objects.create(product=product, label="Weight", value="20 kg", sort_order=2)
        ProductSpec.objects.create(product=product, label="Capacity", value="6 kg", sort_order=1)

        assert [str(f) for f in product.features.all()] == ["First", "Second"]
        assert [str(s) for s in product.specs.all()] == ["Capacity: 6 kg", "Weight: 20 kg"]

    def test_photo_str_is_its_description(self, image_file):
        photo = ProductImage.objects.create(
            product=self.make(), image=image_file(), alt_text="Control panel"
        )

        assert str(photo) == "Control panel"
