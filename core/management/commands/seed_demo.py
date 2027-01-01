from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from accounts.models import UserProfile
from categories.models import Category
from enquiries.models import CustomerEnquiry
from machinery.models import Machinery
from specifications.models import (
    MachinerySpecification,
    SpecificationDefinition,
    SpecificationGroup,
)

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed realistic demo data for Kim Textile Machinery (idempotent).'

    def handle(self, *args, **options):
        # Demo users
        admin_user, admin_created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@kimtextilemachinery.com',
                'first_name': 'Min-Jun',
                'last_name': 'Kim',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if admin_created:
            admin_user.set_password('AdminPass123!')
            admin_user.save()
            UserProfile.objects.update_or_create(
                user=admin_user,
                defaults={
                    'company_name': 'Kim Textile Machinery HQ',
                    'phone': '+82 2-555-0194',
                    'country': 'South Korea',
                    'city': 'Seoul',
                },
            )

        buyer_user, buyer_created = User.objects.get_or_create(
            username='buyer',
            defaults={
                'email': 'procurement@hanatex.example.com',
                'first_name': 'Ji-Hoon',
                'last_name': 'Park',
            },
        )
        if buyer_created:
            buyer_user.set_password('BuyerPass123!')
            buyer_user.save()
            UserProfile.objects.update_or_create(
                user=buyer_user,
                defaults={
                    'company_name': 'HanaTex Fabrics Ltd.',
                    'phone': '+82 53-555-0148',
                    'country': 'South Korea',
                    'city': 'Daegu',
                },
            )

        # Categories
        category_data = [
            ('Air-Jet & Water-Jet Looms', 'textile_machinery', 'loom', 1, 'High-speed shuttleless weaving looms engineered for cotton, denim, filament, and technical fabrics.'),
            ('Spinning & Winding Systems', 'textile_machinery', 'spool', 2, 'Ring spinning frames, compact yarn systems, and automated cone winders built for energy efficiency.'),
            ('Dyeing & Finishing Lines', 'textile_machinery', 'droplet', 3, 'Soft-flow jet dyeing machines, stenters, sanforizing units, and heat-setting lines.'),
            ('Circular & Flat Knitting', 'textile_machinery', 'scissors', 4, 'High-gauge single jersey, interlock, rib, and computerized flat knitting machinery.'),
            ('Non-Woven & Coating Units', 'industrial_equipment', 'layers', 5, 'Needle-punch lines, thermal bonding calendars, and precision textile coating machines.'),
            ('Quality Testing Equipment', 'industrial_equipment', 'gauge', 6, 'Laboratory tensile testers, GSM cutters, color matching cabinets, and fabric inspection tables.'),
        ]
        categories = {}
        for name, division, icon, order, desc in category_data:
            cat, created = Category.objects.get_or_create(
                name=name,
                defaults={
                    'division': division,
                    'icon': icon,
                    'display_order': order,
                    'description': desc,
                    'is_active': True,
                },
            )
            if not created and cat.division != division:
                cat.division = division
                cat.save(update_fields=['division'])
            categories[name] = cat

        # Specification Groups & Definitions
        groups_map = {}
        for g_name, g_order in [('Performance', 1), ('Dimensions & Capacity', 2), ('Electrical & Utilities', 3)]:
            grp, _ = SpecificationGroup.objects.get_or_create(
                name=g_name,
                defaults={'display_order': g_order},
            )
            groups_map[g_name] = grp

        spec_defs_data = [
            ('Performance', 'Operating Speed', 'rpm', 1),
            ('Performance', 'Working Width', 'cm', 2),
            ('Performance', 'Production Capacity', 'kg/hr', 3),
            ('Performance', 'Weft / Color Selection', 'colors', 4),
            ('Dimensions & Capacity', 'Footprint (L × W × H)', 'mm', 1),
            ('Dimensions & Capacity', 'Net Weight', 'kg', 2),
            ('Electrical & Utilities', 'Main Motor Power', 'kW', 1),
            ('Electrical & Utilities', 'Voltage Supply', 'V / Hz', 2),
            ('Electrical & Utilities', 'Compressed Air Pressure', 'bar', 3),
        ]
        spec_defs = {}
        for g_name, s_name, unit, order in spec_defs_data:
            sdef, _ = SpecificationDefinition.objects.get_or_create(
                group=groups_map[g_name],
                name=s_name,
                defaults={'unit': unit, 'display_order': order},
            )
            spec_defs[s_name] = sdef

        # Machinery products
        machines_data = [
            {
                'name': 'KTM AeroWeave 9200i Air-Jet Loom',
                'sku': 'KTM-AJL-9200',
                'category': 'Air-Jet & Water-Jet Looms',
                'brand': 'KimTech',
                'model_number': 'AW-9200i',
                'year_of_manufacture': 2025,
                'condition': 'new',
                'price': Decimal('78500.00'),
                'currency': 'USD',
                'price_on_request': False,
                'stock_status': 'available',
                'is_featured': True,
                'short_description': 'Next-generation low-air-consumption air-jet loom for high-density apparel and home textiles.',
                'description': (
                    'Designed for continuous 24/7 mill operation, the AeroWeave 9200i combines digital relay-nozzle control '
                    'with reinforced sley geometry to reduce compressed air consumption by up to 18%. Ideal for cotton, '
                    'polyester blends, bed sheeting, and lightweight technical textiles.'
                ),
                'specs': {
                    'Operating Speed': '1,050',
                    'Working Width': '190 – 360',
                    'Weft / Color Selection': '4',
                    'Footprint (L × W × H)': '4,100 × 2,150 × 1,820',
                    'Net Weight': '3,450',
                    'Main Motor Power': '7.5',
                    'Voltage Supply': '380V / 50–60Hz',
                    'Compressed Air Pressure': '5.5',
                },
            },
            {
                'name': 'HydroJet Pro 8100 Water-Jet Loom',
                'sku': 'KTM-WJL-8100',
                'category': 'Air-Jet & Water-Jet Looms',
                'brand': 'Tsudakoma',
                'model_number': 'ZW8100-HJ',
                'year_of_manufacture': 2023,
                'condition': 'refurbished',
                'price': Decimal('52000.00'),
                'currency': 'USD',
                'price_on_request': False,
                'stock_status': 'limited',
                'is_featured': True,
                'short_description': 'Factory-refurbished high-speed water-jet loom optimized for synthetic filament weaving.',
                'description': (
                    'Fully inspected with new pump seals, upgraded electronic let-off controller, and corrosion-resistant '
                    'stainless wet-zone guards. Ready for polyester taffeta, nylon ripstop, and lining fabric mills.'
                ),
                'specs': {
                    'Operating Speed': '1,100',
                    'Working Width': '210',
                    'Weft / Color Selection': '2',
                    'Net Weight': '2,980',
                    'Main Motor Power': '4.5',
                    'Voltage Supply': '380V / 50Hz',
                },
            },
            {
                'name': 'CompactSpin CS-1200 Ring Spinning Frame',
                'sku': 'KTM-SPF-1200',
                'category': 'Spinning & Winding Systems',
                'brand': 'KimTech',
                'model_number': 'CS-1200',
                'year_of_manufacture': 2025,
                'condition': 'new',
                'price': None,
                'currency': 'USD',
                'price_on_request': True,
                'stock_status': 'available',
                'is_featured': True,
                'short_description': '1,200-spindle compact ring spinning frame with servo drafting and automatic doffing.',
                'description': (
                    'Engineered for superior yarn evenness and low hairiness across Ne 20 to Ne 80 cotton and blended yarns. '
                    'Features integrated energy monitoring, suction compacting zone, and centralized inverter drive.'
                ),
                'specs': {
                    'Operating Speed': '22,000',
                    'Production Capacity': '145',
                    'Footprint (L × W × H)': '45,600 × 1,450 × 2,100',
                    'Main Motor Power': '75',
                    'Voltage Supply': '400V / 50Hz',
                    'Compressed Air Pressure': '6.5',
                },
            },
            {
                'name': 'EcoFlow HT-400 Soft-Flow Jet Dyeing Machine',
                'sku': 'KTM-DYE-0400',
                'category': 'Dyeing & Finishing Lines',
                'brand': 'Daewoo Tex',
                'model_number': 'EF-HT400',
                'year_of_manufacture': 2024,
                'condition': 'new',
                'price': Decimal('94000.00'),
                'currency': 'USD',
                'price_on_request': False,
                'stock_status': 'available',
                'is_featured': True,
                'short_description': 'Ultra-low liquor ratio (1:5) high-temperature dyeing machine for knits and wovens.',
                'description': (
                    'Built with 316L stainless steel pressure vessel and precision PLC dosing pump, EcoFlow HT-400 reduces '
                    'water, steam, and chemical dye consumption while delivering uniform shade reproducibility.'
                ),
                'specs': {
                    'Production Capacity': '400',
                    'Net Weight': '4,800',
                    'Main Motor Power': '18.5',
                    'Voltage Supply': '380V / 60Hz',
                    'Compressed Air Pressure': '6.0',
                },
            },
            {
                'name': 'KnitMax SJ-34 Single Jersey Circular Machine',
                'sku': 'KTM-CKN-0034',
                'category': 'Circular & Flat Knitting',
                'brand': 'ShimaKnit',
                'model_number': 'SJ-34-E28',
                'year_of_manufacture': 2024,
                'condition': 'new',
                'price': Decimal('46500.00'),
                'currency': 'USD',
                'price_on_request': False,
                'stock_status': 'available',
                'is_featured': True,
                'short_description': '34-inch, E28 gauge high-speed circular knitting machine with 108 feeders.',
                'description': (
                    'Ideal for sportswear, combed cotton T-shirts, and elastane single jersey fabrics. Features precision '
                    'cam tracks, automatic oil mist lubrication, and real-time yarn break detection sensors.'
                ),
                'specs': {
                    'Operating Speed': '38',
                    'Production Capacity': '32',
                    'Footprint (L × W × H)': '2,350 × 2,350 × 2,500',
                    'Net Weight': '2,650',
                    'Main Motor Power': '5.5',
                    'Voltage Supply': '380V / 50Hz',
                },
            },
            {
                'name': 'ThermoBond NB-260 Non-Woven Calendar Line',
                'sku': 'KTM-NVW-0260',
                'category': 'Non-Woven & Coating Units',
                'brand': 'KimTech',
                'model_number': 'NB-260T',
                'year_of_manufacture': 2022,
                'condition': 'used',
                'price': Decimal('64000.00'),
                'currency': 'USD',
                'price_on_request': False,
                'stock_status': 'reserved',
                'is_featured': True,
                'short_description': 'Inspected thermal bonding calendar for medical, filtration, and hygiene non-wovens.',
                'description': (
                    'Includes dual precision-ground steel rollers with thermal oil heating, automated tension control, '
                    'and edge trimming unit. Full inspection logs and video trial available on request.'
                ),
                'specs': {
                    'Working Width': '260',
                    'Production Capacity': '220',
                    'Net Weight': '8,200',
                    'Main Motor Power': '30',
                    'Voltage Supply': '400V / 50Hz',
                },
            },
            {
                'name': 'LabSpec UT-50 Universal Tensile Tester',
                'sku': 'KTM-LAB-0050',
                'category': 'Quality Testing Equipment',
                'brand': 'TestCore',
                'model_number': 'UT-50KN',
                'year_of_manufacture': 2025,
                'condition': 'new',
                'price': Decimal('12800.00'),
                'currency': 'USD',
                'price_on_request': False,
                'stock_status': 'available',
                'is_featured': False,
                'short_description': 'Digital fabric strength, elongation, and tear testing unit compliant with ISO & ASTM.',
                'description': (
                    'Compact dual-column laboratory tester equipped with pneumatic fabric grips, USB data logging, '
                    'and automated reporting templates for QA departments and textile testing labs.'
                ),
                'specs': {
                    'Working Width': '45',
                    'Footprint (L × W × H)': '820 × 640 × 1,750',
                    'Net Weight': '185',
                    'Main Motor Power': '1.2',
                    'Voltage Supply': '220V / 50–60Hz',
                },
            },
            {
                'name': 'AutoInspect AI-300 Fabric Inspection Frame',
                'sku': 'KTM-IND-0300',
                'category': 'Quality Testing Equipment',
                'brand': 'TestCore',
                'model_number': 'AI-300W',
                'year_of_manufacture': 2025,
                'condition': 'new',
                'price': Decimal('28500.00'),
                'currency': 'USD',
                'price_on_request': False,
                'stock_status': 'available',
                'is_featured': False,
                'short_description': 'Automated optical fabric inspection and roll-length metering system for export QA.',
                'description': (
                    'Designed for woven and knitted fabric rolls up to 300 cm wide, the AI-300 pairs LED backlit inspection '
                    'surfaces with precision encoder metering, automatic edge alignment, and defect logging exports.'
                ),
                'specs': {
                    'Working Width': '300',
                    'Operating Speed': '60',
                    'Footprint (L × W × H)': '3,600 × 1,450 × 2,050',
                    'Net Weight': '1,120',
                    'Main Motor Power': '2.2',
                    'Voltage Supply': '380V / 50–60Hz',
                },
            },
        ]

        created_machines = {}
        for m in machines_data:
            specs = m.pop('specs')
            cat_name = m.pop('category')
            obj, _ = Machinery.objects.get_or_create(
                sku=m['sku'],
                defaults={**m, 'category': categories[cat_name]},
            )
            created_machines[m['sku']] = obj
            for s_name, s_val in specs.items():
                MachinerySpecification.objects.get_or_create(
                    machinery=obj,
                    specification=spec_defs[s_name],
                    defaults={'value': s_val},
                )

        # Sample Customer Enquiries
        if not CustomerEnquiry.objects.exists():
            CustomerEnquiry.objects.create(
                user=buyer_user,
                machinery=created_machines['KTM-AJL-9200'],
                enquiry_type='quote',
                full_name='Ji-Hoon Park',
                email='procurement@hanatex.example.com',
                phone='+82 53-555-0148',
                company_name='HanaTex Fabrics Ltd.',
                country='South Korea',
                quantity=4,
                budget='$300,000 – $320,000',
                preferred_contact='email',
                subject='Quote for 4x AeroWeave 9200i Looms',
                message='We are expanding our sheeting weaving hall in Daegu and require CIF pricing plus commissioning timeline for four 320cm units.',
                status='new',
            )
            CustomerEnquiry.objects.create(
                machinery=created_machines['KTM-DYE-0400'],
                enquiry_type='technical',
                full_name='Ananya Sharma',
                email='a.sharma@sutratex.example.com',
                phone='+91 98200 11223',
                company_name='SutraTex Mills Pvt. Ltd.',
                country='India',
                quantity=1,
                budget='$95,000',
                preferred_contact='whatsapp',
                subject='Steam & water consumption sheet for EcoFlow HT-400',
                message='Could you share the utility consumption datasheet and required floor trench layout for the 400kg soft-flow dyeing unit?',
                status='quoted',
                staff_notes='Technical PDF sent on Monday; awaiting customer layout confirmation.',
            )

        self.stdout.write(self.style.SUCCESS(
            f'Seed complete: {Category.objects.count()} categories, '
            f'{Machinery.objects.count()} machines, '
            f'{SpecificationDefinition.objects.count()} spec definitions, '
            f'{CustomerEnquiry.objects.count()} enquiries.'
        ))
        self.stdout.write('Demo credentials:')
        self.stdout.write('  Admin: admin / AdminPass123!')
        self.stdout.write('  Buyer: buyer / BuyerPass123!')
