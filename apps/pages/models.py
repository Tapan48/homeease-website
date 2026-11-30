from django.core.validators import RegexValidator
from django.db import models

from common.validators import MAX_IMAGE_MB, MaxFileSizeValidator


class SiteSettings(models.Model):
    """Contact details and links shown across the site. There is only ever one row (pk=1)."""

    business_name = models.CharField(max_length=100, default="HOMEEASE")
    tagline = models.CharField(max_length=150, default="Smart Products. Easier Living.")
    phone = models.CharField("Phone number", max_length=20, blank=True)
    whatsapp_number = models.CharField(
        "WhatsApp number",
        max_length=15,
        blank=True,
        validators=[
            RegexValidator(
                r"^\d{10,15}$",
                "Digits only, starting with the country code, e.g. 919812345678.",
            )
        ],
        help_text="Digits only, starting with the country code (91 for India), e.g. 919812345678.",
    )
    email = models.EmailField("Email address", blank=True)
    address = models.TextField(blank=True)
    maps_url = models.URLField("Google Maps link", blank=True)
    facebook_url = models.URLField("Facebook page", blank=True)
    instagram_url = models.URLField("Instagram page", blank=True)
    youtube_url = models.URLField("YouTube channel", blank=True)

    class Meta:
        verbose_name = "site settings"
        verbose_name_plural = "site settings"

    def __str__(self):
        return "Site settings"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def whatsapp_link(self):
        return f"https://wa.me/{self.whatsapp_number}" if self.whatsapp_number else ""


class GalleryItem(models.Model):
    class Category(models.TextChoices):
        PROTOTYPE = "prototype", "Prototype"
        TESTING = "testing", "Testing"
        INSTALLATION = "installation", "Installation"

    image = models.ImageField(
        "Photo", upload_to="gallery/", validators=[MaxFileSizeValidator(MAX_IMAGE_MB)]
    )
    alt_text = models.CharField(
        "Photo description",
        max_length=150,
        help_text="Describe the photo, e.g. 'Drum assembly during testing'.",
    )
    title = models.CharField(max_length=100, blank=True)
    caption = models.CharField(max_length=200, blank=True)
    category = models.CharField(max_length=20, choices=Category, default=Category.PROTOTYPE)
    is_published = models.BooleanField("Published", default=True)
    sort_order = models.PositiveIntegerField("Order", default=0)

    class Meta:
        ordering = ["sort_order", "-id"]
        verbose_name = "gallery photo"

    def __str__(self):
        return self.title or self.alt_text


class Testimonial(models.Model):
    name = models.CharField("Customer name", max_length=100)
    location = models.CharField(max_length=100, blank=True, help_text="e.g. Pune")
    quote = models.TextField()
    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="testimonials",
    )
    is_published = models.BooleanField(
        "Published", default=False, help_text="Only publish real feedback from real customers."
    )
    sort_order = models.PositiveIntegerField("Order", default=0)

    class Meta:
        ordering = ["sort_order", "-id"]

    def __str__(self):
        return f"{self.name} ({self.location})" if self.location else self.name
