from django.shortcuts import render

from machinery.models import Machinery

from .models import MachinerySpecification, SpecificationGroup


def specification_catalog(request):
    groups = SpecificationGroup.objects.prefetch_related('definitions').all()
    all_machines = (
        Machinery.objects.filter(is_active=True, category__is_active=True)
        .select_related('category')
        .order_by('name')
    )
    return render(request, 'specifications/specification_catalog.html', {
        'groups': groups,
        'all_machines': all_machines,
    })


def compare_machinery(request):
    raw_ids = request.GET.getlist('ids')
    id_values = []
    for item in raw_ids:
        for part in item.split(','):
            part = part.strip()
            if part.isdigit():
                val = int(part)
                if val not in id_values:
                    id_values.append(val)
    id_values = id_values[:4]

    all_machines = (
        Machinery.objects.filter(is_active=True, category__is_active=True)
        .select_related('category')
        .order_by('name')
    )
    selected_machines = list(
        Machinery.objects.filter(pk__in=id_values, is_active=True, category__is_active=True)
        .select_related('category')
        .prefetch_related('specifications__specification__group')
    )

    # Preserve selection order
    order_map = {pk: idx for idx, pk in enumerate(id_values)}
    selected_machines.sort(key=lambda m: order_map.get(m.pk, 999))

    spec_rows = []
    if selected_machines:
        spec_defs = {}
        machine_spec_map = {}
        for machine in selected_machines:
            machine_spec_map[machine.pk] = {}
            for mspec in machine.specifications.all():
                sdef = mspec.specification
                spec_defs[sdef.pk] = sdef
                machine_spec_map[machine.pk][sdef.pk] = mspec.formatted_value()

        sorted_defs = sorted(
            spec_defs.values(),
            key=lambda s: (
                s.group.display_order if s.group else 999,
                s.display_order,
                s.name,
            ),
        )
        for sdef in sorted_defs:
            spec_rows.append({
                'group': sdef.group.name if sdef.group else 'General',
                'name': sdef.name,
                'values': [machine_spec_map[m.pk].get(sdef.pk, '—') for m in selected_machines],
            })

    return render(request, 'specifications/compare.html', {
        'all_machines': all_machines,
        'selected_machines': selected_machines,
        'selected_ids': [m.pk for m in selected_machines],
        'spec_rows': spec_rows,
    })
