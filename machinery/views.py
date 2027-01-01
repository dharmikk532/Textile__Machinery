from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from categories.models import Category

from .models import Machinery


def machinery_list(request):
    machines_qs = Machinery.objects.filter(
        is_active=True,
        category__is_active=True,
    ).select_related('category')

    q = request.GET.get('q', '').strip()
    division = request.GET.get('division', '').strip()
    category_slug = request.GET.get('category', '').strip()
    condition = request.GET.get('condition', '').strip()
    stock_status = request.GET.get('stock', '').strip()
    brand = request.GET.get('brand', '').strip()
    sort = request.GET.get('sort', 'featured').strip()
    min_price_raw = request.GET.get('min_price', '').strip()
    max_price_raw = request.GET.get('max_price', '').strip()

    if q:
        machines_qs = machines_qs.filter(
            Q(name__icontains=q)
            | Q(sku__icontains=q)
            | Q(brand__icontains=q)
            | Q(model_number__icontains=q)
            | Q(short_description__icontains=q)
            | Q(description__icontains=q)
        )

    if division in dict(Category.DIVISION_CHOICES):
        machines_qs = machines_qs.filter(category__division=division)
    else:
        division = ''

    if category_slug:
        machines_qs = machines_qs.filter(category__slug=category_slug, category__is_active=True)

    if condition in dict(Machinery.CONDITION_CHOICES):
        machines_qs = machines_qs.filter(condition=condition)

    if stock_status in dict(Machinery.STOCK_CHOICES):
        machines_qs = machines_qs.filter(stock_status=stock_status)

    if brand:
        machines_qs = machines_qs.filter(brand__iexact=brand)

    min_price = None
    max_price = None
    if min_price_raw:
        try:
            min_price = Decimal(min_price_raw)
            if not min_price.is_finite() or min_price < 0:
                raise InvalidOperation()
            machines_qs = machines_qs.filter(price_on_request=False, price__gte=min_price)
        except InvalidOperation:
            messages.warning(request, 'Minimum price filter was ignored because it must be a non-negative number.')
            min_price = None
            min_price_raw = ''

    if max_price_raw:
        try:
            max_price = Decimal(max_price_raw)
            if not max_price.is_finite() or max_price < 0:
                raise InvalidOperation()
            machines_qs = machines_qs.filter(price_on_request=False, price__lte=max_price)
        except InvalidOperation:
            messages.warning(request, 'Maximum price filter was ignored because it must be a non-negative number.')
            max_price = None
            max_price_raw = ''

    if min_price is not None and max_price is not None and min_price > max_price:
        messages.warning(request, 'Minimum price cannot exceed maximum price.')

    sort_map = {
        'featured': ('-is_featured', '-created_at'),
        'newest': ('-year_of_manufacture', '-created_at'),
        'name_asc': ('name',),
        'price_asc': ('price_on_request', 'price', 'name'),
        'price_desc': ('price_on_request', '-price', 'name'),
    }
    order_fields = sort_map.get(sort, sort_map['featured'])
    machines_qs = machines_qs.order_by(*order_fields)

    paginator = Paginator(machines_qs, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    categories = Category.objects.filter(is_active=True)
    brands = (
        Machinery.objects.filter(is_active=True, category__is_active=True)
        .values_list('brand', flat=True)
        .distinct()
        .order_by('brand')
    )

    return render(request, 'machinery/machinery_list.html', {
        'page_obj': page_obj,
        'categories': categories,
        'brands': brands,
        'division_choices': Category.DIVISION_CHOICES,
        'condition_choices': Machinery.CONDITION_CHOICES,
        'stock_choices': Machinery.STOCK_CHOICES,
        'filters': {
            'q': q,
            'division': division,
            'category': category_slug,
            'condition': condition,
            'stock': stock_status,
            'brand': brand,
            'sort': sort,
            'min_price': min_price_raw,
            'max_price': max_price_raw,
        },
        'total_results': paginator.count,
    })


def machinery_detail(request, slug):
    machine = get_object_or_404(
        Machinery.objects.select_related('category'),
        slug=slug,
        is_active=True,
        category__is_active=True,
    )

    specs = (
        machine.specifications.select_related('specification', 'specification__group')
        .order_by('specification__group__display_order', 'specification__display_order', 'specification__name')
    )

    grouped_specs = {}
    for item in specs:
        group_name = item.specification.group.name if item.specification.group else 'General'
        grouped_specs.setdefault(group_name, []).append(item)

    related_machines = (
        Machinery.objects.filter(category=machine.category, is_active=True)
        .exclude(pk=machine.pk)[:3]
    )

    return render(request, 'machinery/machinery_detail.html', {
        'machine': machine,
        'grouped_specs': grouped_specs,
        'gallery_images': machine.gallery.all(),
        'related_machines': related_machines,
    })
