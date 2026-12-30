from django.conf import settings

from categories.models import Category
from enquiries.models import CustomerEnquiry


def site_context(request):
    try:
        nav_categories = list(Category.objects.filter(is_active=True)[:8])
    except Exception:
        nav_categories = []

    open_enquiries_count = 0
    if request.user.is_authenticated and request.user.is_staff:
        try:
            open_enquiries_count = CustomerEnquiry.objects.filter(status='new').count()
        except Exception:
            open_enquiries_count = 0

    return {
        'site_name': getattr(settings, 'SITE_NAME', 'Kim Textile Machinery'),
        'site_tagline': getattr(settings, 'SITE_TAGLINE', ''),
        'site_email': getattr(settings, 'SITE_EMAIL', ''),
        'site_phone': getattr(settings, 'SITE_PHONE', ''),
        'site_address': getattr(settings, 'SITE_ADDRESS', ''),
        'nav_categories': nav_categories,
        'open_enquiries_count': open_enquiries_count,
    }
