from django import template

from ..forms import EnquiryForm

register = template.Library()


@register.inclusion_tag("includes/enquiry_form.html", takes_context=True)
def enquiry_form(context, product=None):
    """The enquiry form, with `product` preselected and the current page as its source."""
    request = context.get("request")
    form = EnquiryForm(initial={"product": product, "source_page": request.path if request else ""})
    return {
        "form": form,
        "product": product,
        "site": context.get("site"),
        "csrf_token": context.get("csrf_token"),
    }
