from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from machinery.models import Machinery

from .forms import CustomerEnquiryForm
from .models import CustomerEnquiry


def enquiry_create(request):
    initial = {}
    selected_machine = None
    machine_slug = request.GET.get('machinery', '').strip()

    if machine_slug:
        selected_machine = Machinery.objects.filter(
            slug=machine_slug,
            is_active=True,
            category__is_active=True,
        ).first()
        if selected_machine:
            initial['machinery'] = selected_machine
            initial['enquiry_type'] = 'quote'
            initial['subject'] = f'Quotation request for {selected_machine.name}'

    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        initial.setdefault('full_name', request.user.get_full_name() or request.user.username)
        initial.setdefault('email', request.user.email)
        if profile:
            initial.setdefault('phone', profile.phone)
            initial.setdefault('company_name', profile.company_name)
            initial.setdefault('country', profile.country)

    if request.method == 'POST':
        form = CustomerEnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save(commit=False)
            if request.user.is_authenticated:
                enquiry.user = request.user
            enquiry.save()
            request.session['last_enquiry_ref'] = enquiry.reference_code
            refs = list(request.session.get('submitted_enquiry_refs', []))
            if enquiry.reference_code not in refs:
                refs.append(enquiry.reference_code)
            request.session['submitted_enquiry_refs'] = refs[-10:]
            messages.success(
                request,
                f'Your enquiry has been received. Reference code: {enquiry.reference_code}.',
            )
            return redirect('enquiries:success', reference_code=enquiry.reference_code)
        messages.error(request, 'Please correct the errors highlighted in the enquiry form.')
    else:
        form = CustomerEnquiryForm(initial=initial)

    return render(request, 'enquiries/enquiry_form.html', {
        'form': form,
        'selected_machine': selected_machine,
    })


def enquiry_success(request, reference_code):
    enquiry = get_object_or_404(
        CustomerEnquiry.objects.select_related('machinery'),
        reference_code=reference_code,
    )
    submitted_refs = request.session.get('submitted_enquiry_refs', [])
    allowed = (
        request.session.get('last_enquiry_ref') == reference_code
        or reference_code in submitted_refs
        or (request.user.is_authenticated and (request.user.is_staff or enquiry.user_id == request.user.id))
    )
    if not allowed:
        raise PermissionDenied('You do not have permission to view this enquiry confirmation.')

    return render(request, 'enquiries/enquiry_success.html', {'enquiry': enquiry})


@login_required
def my_enquiries(request):
    enquiries = (
        CustomerEnquiry.objects.filter(user=request.user)
        .select_related('machinery', 'machinery__category')
    )
    return render(request, 'enquiries/my_enquiries.html', {'enquiries': enquiries})


@login_required
def enquiry_detail(request, reference_code):
    enquiry = get_object_or_404(
        CustomerEnquiry.objects.select_related('machinery', 'machinery__category', 'user'),
        reference_code=reference_code,
    )
    if not (request.user.is_staff or enquiry.user_id == request.user.id):
        raise PermissionDenied('You do not have permission to view this enquiry.')

    return render(request, 'enquiries/enquiry_detail.html', {'enquiry': enquiry})
