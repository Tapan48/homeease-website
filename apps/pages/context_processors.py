from .models import SiteSettings


def site_settings(request):
    """Expose contact details and links to every template as `site`."""
    return {"site": SiteSettings.load()}
