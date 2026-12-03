from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models

from common.images import CARD_WIDTH, LARGE_WIDTH, og_image, webp
from common.validators import MAX_IMAGE_MB, MaxFileSizeValidator


class SiteSettings(models.Model):
    """Contact details and links shown across the site. There is only ever one row (pk=1)."""

    business_name = models.CharField(max_length=100, default="HOMEEASE")
    tagline = models.CharField(max_length=150, default="Smart Products. Easier Living.")
    hero_text = models.TextField(
        "Home page intro",
        blank=True,
        help_text="One or two sentences under the tagline at the top of the home page.",
    )
    story_teaser = models.TextField(
        "Home page story",
        blank=True,
        help_text="A short paragraph about how the products were designed and tested. "
        "Links to the About page.",
    )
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
    enquiry_email = models.EmailField(
        "Send new enquiries to",
        blank=True,
        help_text="Where we email each new enquiry. Not shown on the website. "
        "Leave blank to use the email address above.",
    )
    address = models.TextField(blank=True)
    maps_url = models.URLField("Google Maps link", blank=True)
    facebook_url = models.URLField("Facebook page", blank=True)
    instagram_url = models.URLField("Instagram page", blank=True)
    youtube_url = models.URLField("YouTube channel", blank=True)
    share_image = models.ImageField(
        "Image shown when the website is shared",
        upload_to="site/",
        blank=True,
        validators=[MaxFileSizeValidator(MAX_IMAGE_MB)],
        help_text="Shown in WhatsApp/Facebook link previews for pages without their own photo. "
        "A wide photo works best; it is cropped to 1200×630.",
    )
    share_image_alt = models.CharField(
        "Share image description",
        max_length=150,
        blank=True,
        help_text="Describe the image, e.g. 'HOMEEASE products in a home kitchen'.",
    )

    share_og = og_image("share_image")

    class Meta:
        verbose_name = "site settings"
        verbose_name_plural = "site settings"

    def __str__(self):
        return "Site settings"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def clean(self):
        if self.share_image and not self.share_image_alt.strip():
            raise ValidationError({"share_image_alt": "Please describe the share image."})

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

    card = webp("image", CARD_WIDTH)
    large = webp("image", LARGE_WIDTH)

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


class PageSection(models.Model):
    """A heading + text (+ optional photo) block on the Home, About or Technology page."""

    class Page(models.TextChoices):
        HOME_WHY = "why", "Home page: Why HOMEEASE"
        ABOUT = "about", "About us"
        TECHNOLOGY = "technology", "Technology"

    page = models.CharField(max_length=20, choices=Page)
    heading = models.CharField(max_length=120)
    text = models.TextField(blank=True, help_text="Leave an empty line between paragraphs.")
    image = models.ImageField(
        "Photo",
        upload_to="sections/",
        blank=True,
        validators=[MaxFileSizeValidator(MAX_IMAGE_MB)],
    )
    image_alt = models.CharField(
        "Photo description",
        max_length=150,
        blank=True,
        help_text="Describe the photo for Google and screen readers.",
    )
    is_published = models.BooleanField("Published", default=True)
    sort_order = models.PositiveIntegerField("Order", default=0)

    image_web = webp("image", LARGE_WIDTH)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "page section"

    def __str__(self):
        return f"{self.get_page_display()}: {self.heading}"

    def clean(self):
        if self.image and not self.image_alt.strip():
            raise ValidationError({"image_alt": "Please describe the photo."})
