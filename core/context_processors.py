import re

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

    raw_phone = getattr(settings, 'SITE_PHONE', '')
    phone_href = re.sub(r'[^\d+]', '', raw_phone)

    return {
        'site_name': getattr(settings, 'SITE_NAME', 'Kim Textile Machinery'),
        'site_tagline': getattr(settings, 'SITE_TAGLINE', ''),
        'site_email': getattr(settings, 'SITE_EMAIL', ''),
        'site_phone': raw_phone,
        'site_phone_href': phone_href,
        'site_address': getattr(settings, 'SITE_ADDRESS', ''),
        'site_hours': getattr(settings, 'SITE_HOURS', 'Mon–Fri: 09:00 – 18:00 KST'),
        'site_established': getattr(settings, 'SITE_ESTABLISHED', 1998),
        'site_years_experience': getattr(settings, 'SITE_YEARS_EXPERIENCE', 28),
        'site_countries_served': getattr(settings, 'SITE_COUNTRIES_SERVED', 45),
        'nav_categories': nav_categories,
        'open_enquiries_count': open_enquiries_count,
    }
