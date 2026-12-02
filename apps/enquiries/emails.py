import logging

from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.urls import reverse

from apps.pages.models import SiteSettings

logger = logging.getLogger(__name__)


def notify_owner(enquiry, request):
    """Email the owner about a saved enquiry. Never raises: the enquiry is already safe."""
    site = SiteSettings.load()
    recipient = site.enquiry_email or site.email
    if not recipient:
        logger.warning(
            "Enquiry %s saved, but no notification email is set in Site settings.", enquiry.pk
        )
        return False

    product = enquiry.product.name if enquiry.product else "General"
    # Collapse whitespace so customer text can't break the email headers.
    subject = " ".join(f"New enquiry: {product} – {enquiry.name}".split())[:150]
    admin_url = request.build_absolute_uri(
        reverse("admin:enquiries_enquiry_change", args=[enquiry.pk])
    )
    body = render_to_string(
        "enquiries/emails/owner_notification.txt",
        {"enquiry": enquiry, "product": product, "admin_url": admin_url, "site": site},
    )
    message = EmailMessage(
        subject, body, to=[recipient], reply_to=[enquiry.email] if enquiry.email else None
    )
    try:
        message.send()
    except Exception:  # SMTP, DNS, timeout...: log it, never lose the lead
        logger.exception("Could not send the notification email for enquiry %s.", enquiry.pk)
        return False
    return True
