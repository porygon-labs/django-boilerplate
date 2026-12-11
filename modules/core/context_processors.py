from django.conf import settings


def site(request):
    """Expose the product name and environment to every template."""
    return {"site_name": settings.SITE_NAME, "site_debug": settings.DEBUG}
