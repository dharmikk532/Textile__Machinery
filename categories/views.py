from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from machinery.models import Machinery

from .models import Category


def category_list(request):
    categories = (
        Category.objects.filter(is_active=True)
        .annotate(active_machine_count=Count('machines', filter=Q(machines__is_active=True)))
    )
    return render(request, 'categories/category_list.html', {'categories': categories})


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    machines_qs = Machinery.objects.filter(category=category, is_active=True).select_related('category')

    condition = request.GET.get('condition', '').strip()
    if condition in dict(Machinery.CONDITION_CHOICES):
        machines_qs = machines_qs.filter(condition=condition)

    stock = request.GET.get('stock', '').strip()
    if stock in dict(Machinery.STOCK_CHOICES):
        machines_qs = machines_qs.filter(stock_status=stock)

    paginator = Paginator(machines_qs, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'categories/category_detail.html', {
        'category': category,
        'page_obj': page_obj,
        'selected_condition': condition,
        'selected_stock': stock,
        'condition_choices': Machinery.CONDITION_CHOICES,
        'stock_choices': Machinery.STOCK_CHOICES,
    })
