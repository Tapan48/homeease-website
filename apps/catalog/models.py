from urllib.parse import parse_qs, urlparse

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse

from common.images import CARD_WIDTH, LARGE_WIDTH, og_image, webp
from common.models import TimeStampedModel
from common.validators import MAX_IMAGE_MB, MAX_PDF_MB, MaxFileSizeValidator

YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}


def youtube_video_id(url):
    """Return the video id from a youtube.com/watch, youtu.be or /shorts/ URL, or None."""
    if not url:
        return None
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    if host not in YOUTUBE_HOSTS:
        return None
    if host == "youtu.be":
        return parsed.path.lstrip("/").split("/")[0] or None
    if parsed.path == "/watch":
        return parse_qs(parsed.query).get("v", [None])[0]
    parts = parsed.path.strip("/").split("/")
    if len(parts) == 2 and parts[0] in {"shorts", "embed"}:
        return parts[1] or None
    return None


def validate_youtube_url(url):
    if not youtube_video_id(url):
        raise ValidationError(
            "Please paste a YouTube video link, e.g. https://www.youtube.com/watch?v=abc123 "
            "or https://youtu.be/abc123."
        )


image_validators = [MaxFileSizeValidator(MAX_IMAGE_MB)]


class ProductCategory(models.Model):
    """A group on the Products page, e.g. Kitchen or Water."""

    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(
        max_length=70,
        unique=True,
        help_text="Used in the web address, e.g. kitchen. Filled in from the name.",
    )
    sort_order = models.PositiveIntegerField("Order", default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "product category"
        verbose_name_plural = "product categories"

    def __str__(self):
        return self.name


class Product(TimeStampedModel):
    name = models.CharField(max_length=100)
    slug = models.SlugField(
        max_length=120,
        unique=True,
        help_text="The product's web address, e.g. eco-anant-vastra. Filled in from the name.",
    )
    category = models.ForeignKey(
        ProductCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
        help_text="Groups the product on the Products page.",
    )
    tagline = models.CharField(
        max_length=150, blank=True, help_text="One short line under the name."
    )
    summary = models.TextField(
        blank=True, help_text="2–3 sentences shown on product cards and the home page."
    )
    problem = models.TextField("The problem", blank=True, help_text="What problem does it solve?")
    solution = models.TextField("Our solution", blank=True, help_text="How does it solve it?")
    how_it_works = models.TextField("How it works", blank=True)
    hero_image = models.ImageField(
        "Main photo", upload_to="products/", blank=True, validators=image_validators
    )
    hero_image_alt = models.CharField(
        "Main photo description",
        max_length=150,
        blank=True,
        help_text="Describe the photo for Google and screen readers, "
        "e.g. 'Eco Anant Vastra, front view'.",
    )
    video_url = models.URLField("YouTube video link", blank=True, validators=[validate_youtube_url])
    brochure = models.FileField(
        "Brochure (PDF)",
        upload_to="brochures/",
        blank=True,
        validators=[FileExtensionValidator(["pdf"]), MaxFileSizeValidator(MAX_PDF_MB)],
    )
    is_featured = models.BooleanField("Show on home page", default=False)
    is_published = models.BooleanField(
        "Published", default=False, help_text="Only published products appear on the website."
    )
    sort_order = models.PositiveIntegerField(
        "Order", default=0, help_text="Lower numbers appear first."
    )
    seo_title = models.CharField(
        "Google title",
        max_length=60,
        blank=True,
        help_text="Shown in Google results. Leave blank to use the product name.",
    )
    seo_description = models.CharField(
        "Google description",
        max_length=160,
        blank=True,
        help_text="1–2 sentences shown under the title in Google results.",
    )

    hero_card = webp("hero_image", CARD_WIDTH)
    hero_large = webp("hero_image", LARGE_WIDTH)
    hero_og = og_image("hero_image")  # link previews (WhatsApp, Facebook)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("catalog:detail", args=[self.slug])

    @property
    def display_title(self):
        """Browser/Google title: the admin's SEO title, or the product name."""
        return self.seo_title or self.name

    def clean(self):
        if self.hero_image and not self.hero_image_alt.strip():
            raise ValidationError({"hero_image_alt": "Please describe the main photo."})

    @property
    def youtube_id(self):
        return youtube_video_id(self.video_url)


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField("Photo", upload_to="products/gallery/", validators=image_validators)
    alt_text = models.CharField(
        "Photo description",
        max_length=150,
        help_text="Describe the photo, e.g. 'Control panel close-up'.",
    )
    caption = models.CharField(max_length=200, blank=True)
    sort_order = models.PositiveIntegerField("Order", default=0)

    card = webp("image", CARD_WIDTH)
    large = webp("image", LARGE_WIDTH)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "photo"

    def __str__(self):
        return self.alt_text


class ProductFeature(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="features")
    title = models.CharField(max_length=100)
    text = models.TextField(blank=True)
    sort_order = models.PositiveIntegerField("Order", default=0)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "feature"

    def __str__(self):
        return self.title


class ProductSpec(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="specs")
    label = models.CharField(max_length=80, help_text="e.g. Capacity")
    value = models.CharField(max_length=150, help_text="e.g. 6 kg")
    sort_order = models.PositiveIntegerField("Order", default=0)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "specification"

    def __str__(self):
        return f"{self.label}: {self.value}"
