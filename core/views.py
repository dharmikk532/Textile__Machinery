from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import redirect, render

from categories.models import Category
from enquiries.forms import CustomerEnquiryForm
from machinery.models import Machinery


def _record_enquiry_ref(session, reference_code):
    session['last_enquiry_ref'] = reference_code
    refs = list(session.get('submitted_enquiry_refs', []))
    if reference_code not in refs:
        refs.append(reference_code)
    session['submitted_enquiry_refs'] = refs[-10:]


def home(request):
    published_machines = Machinery.objects.filter(is_active=True, category__is_active=True)
    featured_machines = (
        published_machines.filter(is_featured=True)
        .select_related('category')[:6]
    )
    if not featured_machines:
        featured_machines = published_machines.select_related('category')[:6]

    categories = (
        Category.objects.filter(is_active=True)
        .annotate(active_machine_count=Count('machines', filter=Q(machines__is_active=True)))[:6]
    )

    stats = {
        'total_machines': published_machines.count(),
        'total_categories': Category.objects.filter(is_active=True).count(),
        'years_experience': getattr(settings, 'SITE_YEARS_EXPERIENCE', 28),
        'countries_served': getattr(settings, 'SITE_COUNTRIES_SERVED', 45),
    }

    return render(request, 'core/home.html', {
        'featured_machines': featured_machines,
        'categories': categories,
        'stats': stats,
    })


def about(request):
    categories_count = Category.objects.filter(is_active=True).count()
    machines_count = Machinery.objects.filter(is_active=True, category__is_active=True).count()
    return render(request, 'core/about.html', {
        'categories_count': categories_count,
        'machines_count': machines_count,
    })


def _division_page(request, division, template_name):
    categories = (
        Category.objects.filter(is_active=True, division=division)
        .annotate(active_machine_count=Count('machines', filter=Q(machines__is_active=True)))
    )
    selected_category = request.GET.get('category', '').strip()
    machines_qs = (
        Machinery.objects.filter(
            is_active=True,
            category__is_active=True,
            category__division=division,
        )
        .select_related('category')
    )
    if selected_category:
        machines_qs = machines_qs.filter(category__slug=selected_category)

    paginator = Paginator(machines_qs, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, template_name, {
        'division': division,
        'categories': categories,
        'selected_category': selected_category,
        'page_obj': page_obj,
        'total_machines': paginator.count,
    })


def textile_machinery(request):
    return _division_page(request, 'textile_machinery', 'core/textile_machinery.html')


def industrial_equipment(request):
    return _division_page(request, 'industrial_equipment', 'core/industrial_equipment.html')


def services(request):
    return render(request, 'core/services.html')


def contact(request):
    initial = {'enquiry_type': 'general'}
    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        initial.update({
            'full_name': request.user.get_full_name() or request.user.username,
            'email': request.user.email,
            'phone': profile.phone if profile else '',
            'company_name': profile.company_name if profile else '',
            'country': profile.country if profile else '',
        })

    if request.method == 'POST':
        form = CustomerEnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save(commit=False)
            if request.user.is_authenticated:
                enquiry.user = request.user
            enquiry.save()
            _record_enquiry_ref(request.session, enquiry.reference_code)
            messages.success(
                request,
                f'Thank you! Your enquiry ({enquiry.reference_code}) has been submitted.',
            )
            return redirect('enquiries:success', reference_code=enquiry.reference_code)
        messages.error(request, 'Please correct the highlighted errors before submitting.')
    else:
        form = CustomerEnquiryForm(initial=initial)

    return render(request, 'core/contact.html', {'form': form})


def custom_403(request, exception=None):
    return render(request, '403.html', status=403)


def custom_404(request, exception=None):
    return render(request, '404.html', status=404)


def custom_500(request):
    return render(request, '500.html', status=500)
