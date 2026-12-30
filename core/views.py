from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import redirect, render

from categories.models import Category
from enquiries.forms import CustomerEnquiryForm
from machinery.models import Machinery


def home(request):
    featured_machines = (
        Machinery.objects.filter(is_active=True, is_featured=True)
        .select_related('category')[:6]
    )
    if not featured_machines:
        featured_machines = (
            Machinery.objects.filter(is_active=True)
            .select_related('category')[:6]
        )

    categories = (
        Category.objects.filter(is_active=True)
        .annotate(active_machine_count=Count('machines', filter=Q(machines__is_active=True)))[:6]
    )

    stats = {
        'total_machines': Machinery.objects.filter(is_active=True).count(),
        'total_categories': Category.objects.filter(is_active=True).count(),
        'years_experience': 28,
        'countries_served': 45,
    }

    return render(request, 'core/home.html', {
        'featured_machines': featured_machines,
        'categories': categories,
        'stats': stats,
    })


def about(request):
    categories_count = Category.objects.filter(is_active=True).count()
    machines_count = Machinery.objects.filter(is_active=True).count()
    return render(request, 'core/about.html', {
        'categories_count': categories_count,
        'machines_count': machines_count,
    })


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
            request.session['last_enquiry_ref'] = enquiry.reference_code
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
