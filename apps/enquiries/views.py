from django.conf import settings
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_http_methods
from django_ratelimit.decorators import ratelimit

from apps.catalog.models import Product

from .emails import notify_owner
from .forms import EnquiryForm

THANKS_SESSION_KEY = "enquiry_thanks"


@require_http_methods(["GET", "POST"])
@ratelimit(key="ip", rate=settings.ENQUIRY_RATE, method="POST", block=False)
def enquire(request):
    limited = getattr(request, "limited", False)
    if request.method == "POST":
        if request.POST.get("website"):
            # Honeypot filled: a bot. Act as if it worked, save nothing.
            return redirect("enquiries:thanks")
        form = EnquiryForm(request.POST)
        if not limited and form.is_valid():
            enquiry = form.save()  # save first: an email failure must never lose a lead
            notify_owner(enquiry, request)
            request.session[THANKS_SESSION_KEY] = {
                "name": enquiry.name,
                "product": enquiry.product.name if enquiry.product else "",
            }
            return redirect("enquiries:thanks")
    else:
        product = Product.objects.filter(
            is_published=True, slug=request.GET.get("product", "")
        ).first()
        form = EnquiryForm(initial={"product": product, "source_page": request.path})
    return render(request, "enquiries/enquire.html", {"form": form, "limited": limited})


@require_GET
def thanks(request):
    details = request.session.get(THANKS_SESSION_KEY, {})
    return render(
        request,
        "enquiries/thanks.html",
        {"name": details.get("name", ""), "whatsapp_product": details.get("product", "")},
    )
