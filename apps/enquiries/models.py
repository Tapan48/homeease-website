from django.db import models

from common.models import TimeStampedModel


class Enquiry(TimeStampedModel):
    class Status(models.TextChoices):
        NEW = "new", "New"
        CONTACTED = "contacted", "Contacted"
        CLOSED = "closed", "Closed"

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="enquiries",
        help_text="The product the customer asked about, if any.",
    )
    message = models.TextField(blank=True)
    source_page = models.CharField(
        "Sent from page", max_length=200, blank=True, help_text="The page the form was sent from."
    )
    status = models.CharField(max_length=20, choices=Status, default=Status.NEW)
    notes = models.TextField(
        "Our notes", blank=True, help_text="Private notes, e.g. 'Called on 3 Dec, wants a demo'."
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "enquiries"

    def __str__(self):
        return f"{self.name} ({self.phone})"
