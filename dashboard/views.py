from functools import wraps

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.db.models import Count, ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from categories.forms import CategoryForm
from categories.models import Category
from enquiries.forms import EnquiryStatusForm
from enquiries.models import CustomerEnquiry
from machinery.forms import MachineryForm
from machinery.models import Machinery
from specifications.forms import (
    MachinerySpecificationForm,
    SpecificationDefinitionForm,
    SpecificationGroupForm,
)
from specifications.models import (
    MachinerySpecification,
    SpecificationDefinition,
    SpecificationGroup,
)

User = get_user_model()


def staff_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not request.user.is_staff:
            raise PermissionDenied('Administrator access is required to view this page.')
        return view_func(request, *args, **kwargs)
    return _wrapped


@staff_required
def dashboard_home(request):
    metrics = {
        'total_machines': Machinery.objects.count(),
        'active_machines': Machinery.objects.filter(is_active=True).count(),
        'total_categories': Category.objects.count(),
        'total_enquiries': CustomerEnquiry.objects.count(),
        'new_enquiries': CustomerEnquiry.objects.filter(status='new').count(),
        'quoted_enquiries': CustomerEnquiry.objects.filter(status='quoted').count(),
        'total_users': User.objects.count(),
        'total_specs': SpecificationDefinition.objects.count(),
    }
    recent_enquiries = CustomerEnquiry.objects.select_related('machinery')[:6]
    stock_breakdown = (
        Machinery.objects.values('stock_status')
        .annotate(count=Count('id'))
        .order_by('stock_status')
    )
    return render(request, 'dashboard/index.html', {
        'metrics': metrics,
        'recent_enquiries': recent_enquiries,
        'stock_breakdown': stock_breakdown,
    })


# --- Machinery management ---

@staff_required
def machinery_manage_list(request):
    q = request.GET.get('q', '').strip()
    machines = Machinery.objects.select_related('category').order_by('-created_at')
    if q:
        machines = machines.filter(
            Q(name__icontains=q) | Q(sku__icontains=q) | Q(brand__icontains=q)
        )
    return render(request, 'dashboard/machinery_list.html', {'machines': machines, 'q': q})


@staff_required
def machinery_create(request):
    if request.method == 'POST':
        form = MachineryForm(request.POST, request.FILES)
        if form.is_valid():
            machine = form.save()
            messages.success(request, f'Machinery "{machine.name}" was created.')
            return redirect('dashboard:machinery_edit', pk=machine.pk)
        messages.error(request, 'Please correct the errors below.')
    else:
        form = MachineryForm()
    return render(request, 'dashboard/machinery_form.html', {'form': form, 'is_edit': False})


@staff_required
def machinery_edit(request, pk):
    machine = get_object_or_404(Machinery, pk=pk)
    if request.method == 'POST':
        form = MachineryForm(request.POST, request.FILES, instance=machine)
        if form.is_valid():
            form.save()
            messages.success(request, f'Machinery "{machine.name}" was updated.')
            return redirect('dashboard:machinery_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = MachineryForm(instance=machine)

    spec_form = MachinerySpecificationForm()
    machine_specs = machine.specifications.select_related('specification', 'specification__group')
    return render(request, 'dashboard/machinery_form.html', {
        'form': form,
        'machine': machine,
        'is_edit': True,
        'spec_form': spec_form,
        'machine_specs': machine_specs,
    })


@staff_required
@require_POST
def machinery_delete(request, pk):
    machine = get_object_or_404(Machinery, pk=pk)
    name = machine.name
    machine.delete()
    messages.success(request, f'Machinery "{name}" has been deleted.')
    return redirect('dashboard:machinery_list')


@staff_required
@require_POST
def machinery_spec_add(request, pk):
    machine = get_object_or_404(Machinery, pk=pk)
    form = MachinerySpecificationForm(request.POST)
    if form.is_valid():
        spec_def = form.cleaned_data['specification']
        obj, created = MachinerySpecification.objects.update_or_create(
            machinery=machine,
            specification=spec_def,
            defaults={
                'value': form.cleaned_data['value'],
                'notes': form.cleaned_data['notes'],
            },
        )
        action = 'added to' if created else 'updated on'
        messages.success(request, f'Specification "{spec_def.name}" {action} {machine.name}.')
    else:
        error_summary = '; '.join(
            f"{field}: {', '.join(errs)}" for field, errs in form.errors.items()
        )
        messages.error(request, f'Could not add specification. {error_summary}')
    return redirect('dashboard:machinery_edit', pk=machine.pk)


@staff_required
@require_POST
def machinery_spec_remove(request, pk, spec_pk):
    machine = get_object_or_404(Machinery, pk=pk)
    mspec = get_object_or_404(MachinerySpecification, pk=spec_pk, machinery=machine)
    name = mspec.specification.name
    mspec.delete()
    messages.success(request, f'Specification "{name}" removed from {machine.name}.')
    return redirect('dashboard:machinery_edit', pk=machine.pk)


# --- Category management ---

@staff_required
def category_manage_list(request):
    categories = Category.objects.annotate(machine_count=Count('machines'))
    return render(request, 'dashboard/category_list.html', {'categories': categories})


@staff_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            cat = form.save()
            messages.success(request, f'Category "{cat.name}" was created.')
            return redirect('dashboard:category_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = CategoryForm()
    return render(request, 'dashboard/category_form.html', {'form': form, 'is_edit': False})


@staff_required
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f'Category "{category.name}" was updated.')
            return redirect('dashboard:category_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'dashboard/category_form.html', {
        'form': form,
        'category': category,
        'is_edit': True,
    })


@staff_required
@require_POST
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    try:
        name = category.name
        category.delete()
        messages.success(request, f'Category "{name}" has been deleted.')
    except ProtectedError:
        messages.error(
            request,
            f'Cannot delete "{category.name}" because machinery products are assigned to it.',
        )
    return redirect('dashboard:category_list')


# --- Specification management ---

@staff_required
def specification_manage_list(request):
    groups = SpecificationGroup.objects.annotate(def_count=Count('definitions'))
    definitions = SpecificationDefinition.objects.select_related('group').annotate(
        usage_count=Count('machine_values')
    )
    group_form = SpecificationGroupForm()
    def_form = SpecificationDefinitionForm()
    return render(request, 'dashboard/specification_list.html', {
        'groups': groups,
        'definitions': definitions,
        'group_form': group_form,
        'def_form': def_form,
    })


@staff_required
@require_POST
def specification_group_create(request):
    form = SpecificationGroupForm(request.POST)
    if form.is_valid():
        grp = form.save()
        messages.success(request, f'Specification group "{grp.name}" created.')
    else:
        messages.error(request, 'Could not create group. Ensure the name is unique.')
    return redirect('dashboard:specification_list')


@staff_required
@require_POST
def specification_def_create(request):
    form = SpecificationDefinitionForm(request.POST)
    if form.is_valid():
        sdef = form.save()
        messages.success(request, f'Specification "{sdef.name}" created.')
    else:
        messages.error(request, 'Could not create specification definition. Check the fields.')
    return redirect('dashboard:specification_list')


@staff_required
@require_POST
def specification_def_delete(request, pk):
    sdef = get_object_or_404(SpecificationDefinition, pk=pk)
    try:
        name = sdef.name
        sdef.delete()
        messages.success(request, f'Specification "{name}" deleted.')
    except ProtectedError:
        messages.error(
            request,
            f'Cannot delete "{sdef.name}" because it is assigned to one or more machines.',
        )
    return redirect('dashboard:specification_list')


# --- Enquiry management ---

@staff_required
def enquiry_manage_list(request):
    status = request.GET.get('status', '').strip()
    q = request.GET.get('q', '').strip()
    enquiries = CustomerEnquiry.objects.select_related('machinery')
    if status in dict(CustomerEnquiry.STATUS_CHOICES):
        enquiries = enquiries.filter(status=status)
    if q:
        enquiries = enquiries.filter(
            Q(reference_code__icontains=q)
            | Q(full_name__icontains=q)
            | Q(email__icontains=q)
            | Q(company_name__icontains=q)
            | Q(subject__icontains=q)
        )
    return render(request, 'dashboard/enquiry_list.html', {
        'enquiries': enquiries,
        'selected_status': status,
        'status_choices': CustomerEnquiry.STATUS_CHOICES,
        'q': q,
    })


@staff_required
def enquiry_manage_detail(request, pk):
    enquiry = get_object_or_404(
        CustomerEnquiry.objects.select_related('machinery', 'user'),
        pk=pk,
    )
    if request.method == 'POST':
        form = EnquiryStatusForm(request.POST, instance=enquiry)
        if form.is_valid():
            form.save()
            messages.success(request, f'Enquiry {enquiry.reference_code} updated.')
            return redirect('dashboard:enquiry_detail', pk=enquiry.pk)
        messages.error(request, 'Please correct the errors below.')
    else:
        form = EnquiryStatusForm(instance=enquiry)
    return render(request, 'dashboard/enquiry_detail.html', {
        'enquiry': enquiry,
        'form': form,
    })


# --- User overview ---

@staff_required
def user_manage_list(request):
    users = User.objects.select_related('profile').annotate(
        enquiry_count=Count('enquiries')
    ).order_by('-date_joined')
    return render(request, 'dashboard/user_list.html', {'users': users})
