import re
from decimal import Decimal
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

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


def make_test_image(name='test.png'):
    buf = BytesIO()
    img = Image.new('RGB', (40, 40), color=(29, 78, 216))
    img.save(buf, format='PNG')
    buf.seek(0)
    return SimpleUploadedFile(name, buf.read(), content_type='image/png')


class BaseProjectTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username='staffuser',
            email='staff@kimtextile.test',
            password='StrongPassword123!',
            first_name='Staff',
            last_name='Admin',
            is_staff=True,
        )
        cls.buyer = User.objects.create_user(
            username='buyeruser',
            email='buyer@kimtextile.test',
            password='StrongPassword123!',
            first_name='Buyer',
            last_name='One',
        )
        cls.other_buyer = User.objects.create_user(
            username='otherbuyer',
            email='other@kimtextile.test',
            password='StrongPassword123!',
            first_name='Buyer',
            last_name='Two',
        )
        cls.cat_loom = Category.objects.create(
            name='Air-Jet Looms',
            division='textile_machinery',
            description='High-speed weaving looms.',
            display_order=1,
            is_active=True,
        )
        cls.cat_spin = Category.objects.create(
            name='Spinning Frames',
            division='textile_machinery',
            description='Modern ring spinning.',
            display_order=2,
            is_active=True,
        )
        cls.cat_industrial = Category.objects.create(
            name='Quality Testing Equipment',
            division='industrial_equipment',
            description='Industrial inspection and lab testing systems.',
            display_order=3,
            is_active=True,
        )
        cls.cat_hidden = Category.objects.create(
            name='Archived Category',
            division='textile_machinery',
            description='Should not appear publicly.',
            is_active=False,
        )
        cls.machine_1 = Machinery.objects.create(
            name='AeroWeave 9000',
            sku='KTM-TEST-9000',
            category=cls.cat_loom,
            brand='KimTech',
            model_number='AW9000',
            year_of_manufacture=2025,
            condition='new',
            price=Decimal('75000.00'),
            currency='USD',
            stock_status='available',
            short_description='High-speed air-jet loom',
            description='Detailed description for AeroWeave 9000.',
            is_featured=True,
            is_active=True,
        )
        cls.machine_2 = Machinery.objects.create(
            name='CompactSpin 500',
            sku='KTM-TEST-0500',
            category=cls.cat_spin,
            brand='Tsudakoma',
            model_number='CS500',
            year_of_manufacture=2022,
            condition='refurbished',
            price=None,
            price_on_request=True,
            stock_status='limited',
            short_description='Energy-efficient spinning frame',
            description='Detailed description for CompactSpin 500.',
            is_featured=False,
            is_active=True,
        )
        cls.machine_industrial = Machinery.objects.create(
            name='LabSpec UT-50 Tester',
            sku='KTM-TEST-LAB50',
            category=cls.cat_industrial,
            brand='TestCore',
            model_number='UT50',
            year_of_manufacture=2025,
            condition='new',
            price=Decimal('12800.00'),
            currency='USD',
            stock_status='available',
            short_description='Industrial tensile tester',
            description='Detailed description for LabSpec UT-50 Tester.',
            is_featured=False,
            is_active=True,
        )
        cls.machine_in_hidden_cat = Machinery.objects.create(
            name='Orphan Active Machine',
            sku='KTM-ORPHAN-01',
            category=cls.cat_hidden,
            brand='KimTech',
            model_number='ORPHAN-1',
            year_of_manufacture=2025,
            condition='new',
            price=Decimal('5000.00'),
            stock_status='available',
            short_description='Active machine inside unpublished category',
            description='Must never be publicly visible.',
            is_featured=True,
            is_active=True,
        )
        cls.machine_hidden = Machinery.objects.create(
            name='Internal Prototype',
            sku='KTM-HIDDEN-01',
            category=cls.cat_loom,
            brand='KimTech',
            model_number='PROTO-1',
            year_of_manufacture=2025,
            condition='new',
            price=Decimal('1000.00'),
            stock_status='sold',
            short_description='Hidden machine',
            description='Not public.',
            is_active=False,
        )
        cls.spec_group = SpecificationGroup.objects.create(name='Performance', display_order=1)
        cls.spec_speed = SpecificationDefinition.objects.create(
            group=cls.spec_group,
            name='Operating Speed',
            unit='rpm',
            display_order=1,
        )
        MachinerySpecification.objects.create(
            machinery=cls.machine_1,
            specification=cls.spec_speed,
            value='1050',
        )
        MachinerySpecification.objects.create(
            machinery=cls.machine_2,
            specification=cls.spec_speed,
            value='22000',
        )


class PublicPagesAndLayoutTests(BaseProjectTestCase):
    def test_public_pages_load_and_have_responsive_layout_markers(self):
        urls = [
            reverse('core:home'),
            reverse('core:about'),
            reverse('core:textile_machinery'),
            reverse('core:industrial_equipment'),
            reverse('core:services'),
            reverse('core:contact'),
            reverse('categories:list'),
            reverse('categories:detail', kwargs={'slug': self.cat_loom.slug}),
            reverse('machinery:list'),
            reverse('machinery:detail', kwargs={'slug': self.machine_1.slug}),
            reverse('specifications:catalog'),
            reverse('specifications:compare'),
            reverse('enquiries:create'),
            reverse('accounts:login'),
            reverse('accounts:register'),
        ]
        for url in urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f'Failed loading {url}')
            content = resp.content.decode('utf-8')
            self.assertIn('name="viewport"', content)
            self.assertIn('data-nav-toggle', content)
            self.assertIn('id="primary-nav-menu"', content)
            self.assertIn('class="skip-link"', content)

    def test_textile_and_industrial_pages_separate_divisions_and_hide_unpublished(self):
        textile_resp = self.client.get(reverse('core:textile_machinery'))
        self.assertEqual(textile_resp.status_code, 200)
        self.assertContains(textile_resp, 'AeroWeave 9000')
        self.assertContains(textile_resp, 'CompactSpin 500')
        self.assertNotContains(textile_resp, 'LabSpec UT-50 Tester')
        self.assertNotContains(textile_resp, 'Internal Prototype')
        self.assertNotContains(textile_resp, 'Orphan Active Machine')
        self.assertNotContains(textile_resp, 'Archived Category')

        # Category sub-filter within Textile Machinery division
        filtered = self.client.get(reverse('core:textile_machinery'), {'category': self.cat_spin.slug})
        self.assertContains(filtered, 'CompactSpin 500')
        self.assertNotContains(filtered, 'AeroWeave 9000')

        industrial_resp = self.client.get(reverse('core:industrial_equipment'))
        self.assertEqual(industrial_resp.status_code, 200)
        self.assertContains(industrial_resp, 'LabSpec UT-50 Tester')
        self.assertNotContains(industrial_resp, 'AeroWeave 9000')
        self.assertNotContains(industrial_resp, 'CompactSpin 500')

        # Division filter on full catalogue page
        cat_ind = self.client.get(reverse('machinery:list'), {'division': 'industrial_equipment'})
        self.assertContains(cat_ind, 'LabSpec UT-50 Tester')
        self.assertNotContains(cat_ind, 'AeroWeave 9000')

    def test_internal_links_on_public_pages_do_not_404(self):
        pages = [
            reverse('core:home'),
            reverse('core:about'),
            reverse('core:textile_machinery'),
            reverse('core:industrial_equipment'),
            reverse('core:services'),
            reverse('core:contact'),
            reverse('machinery:list'),
            reverse('machinery:detail', kwargs={'slug': self.machine_1.slug}),
            reverse('categories:list'),
            reverse('enquiries:create'),
        ]
        for start_url in pages:
            resp = self.client.get(start_url)
            self.assertEqual(resp.status_code, 200)
            html = resp.content.decode('utf-8')
            hrefs = set(re.findall(r'href="(/[^"#]*)"', html))
            for href in hrefs:
                if href.startswith('/static/') or href.startswith('/media/'):
                    continue
                target = self.client.get(href)
                self.assertIn(
                    target.status_code,
                    (200, 302),
                    f'Broken link {href} found on {start_url} (got {target.status_code})',
                )

    def test_unpublished_category_hides_its_active_machines_everywhere(self):
        # Detail view must 404
        self.assertEqual(
            self.client.get(reverse('machinery:detail', kwargs={'slug': self.machine_in_hidden_cat.slug})).status_code,
            404,
        )
        # Home, catalogue, compare, enquiry form must exclude orphan active machine
        for url in [
            reverse('core:home'),
            reverse('machinery:list'),
            reverse('specifications:compare'),
            reverse('enquiries:create'),
        ]:
            resp = self.client.get(url)
            self.assertNotContains(resp, 'Orphan Active Machine', msg_prefix=f'Leaked on {url}')

    def test_inactive_category_and_machine_return_404(self):
        self.assertEqual(
            self.client.get(reverse('categories:detail', kwargs={'slug': self.cat_hidden.slug})).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(reverse('machinery:detail', kwargs={'slug': self.machine_hidden.slug})).status_code,
            404,
        )
        self.assertEqual(self.client.get('/nonexistent-route-xyz/').status_code, 404)

    def test_machinery_search_filters_and_invalid_price_handling(self):
        resp = self.client.get(reverse('machinery:list'), {'q': 'AeroWeave'})
        self.assertContains(resp, 'AeroWeave 9000')
        self.assertNotContains(resp, 'CompactSpin 500')

        resp = self.client.get(reverse('machinery:list'), {'category': self.cat_spin.slug})
        self.assertContains(resp, 'CompactSpin 500')
        self.assertNotContains(resp, 'AeroWeave 9000')

        # Invalid non-numeric, negative, NaN, and Infinity price filters must not crash
        resp = self.client.get(reverse('machinery:list'), {'min_price': 'abc', 'max_price': '-5'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'ignored')

        resp = self.client.get(reverse('machinery:list'), {'min_price': 'NaN', 'max_price': 'Infinity'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'ignored')

        resp = self.client.get(reverse('machinery:list'), {'min_price': '90000', 'max_price': '10000'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Minimum price cannot exceed maximum price')

    def test_compare_machinery_matrix(self):
        resp = self.client.get(
            reverse('specifications:compare'),
            {'ids': [str(self.machine_1.pk), str(self.machine_2.pk), 'invalid']},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Operating Speed')
        self.assertContains(resp, '1050 rpm')
        self.assertContains(resp, '22000 rpm')


class AccountsWorkflowTests(BaseProjectTestCase):
    def test_registration_creates_profile_and_rejects_duplicate_email(self):
        resp = self.client.post(reverse('accounts:register'), {
            'username': 'newmillbuyer',
            'first_name': 'Sora',
            'last_name': 'Lee',
            'email': 'sora@mill.example.com',
            'company_name': 'Sora Textiles',
            'phone': '+82 10-5555-1234',
            'country': 'South Korea',
            'password1': 'SafeTextilePass!99',
            'password2': 'SafeTextilePass!99',
        })
        self.assertRedirects(resp, reverse('accounts:profile'))
        user = User.objects.get(username='newmillbuyer')
        self.assertTrue(UserProfile.objects.filter(user=user, company_name='Sora Textiles').exists())

        self.client.post(reverse('accounts:logout'))
        dup = self.client.post(reverse('accounts:register'), {
            'username': 'anotheruser',
            'first_name': 'Dup',
            'last_name': 'User',
            'email': 'SORA@mill.example.com',
            'password1': 'SafeTextilePass!99',
            'password2': 'SafeTextilePass!99',
        })
        self.assertEqual(dup.status_code, 200)
        self.assertContains(dup, 'already exists')

    def test_login_invalid_and_open_redirect_blocked(self):
        bad = self.client.post(reverse('accounts:login'), {'username': 'buyeruser', 'password': 'wrong'})
        self.assertEqual(bad.status_code, 200)
        self.assertContains(bad, 'Invalid username or password')

        resp = self.client.post(
            reverse('accounts:login'),
            {'username': 'buyeruser', 'password': 'StrongPassword123!', 'next': 'https://evil.example/phish'},
        )
        self.assertRedirects(resp, reverse('accounts:profile'))

    def test_logout_get_disallowed_and_profile_requires_login(self):
        self.assertEqual(self.client.get(reverse('accounts:profile')).status_code, 302)
        self.assertEqual(self.client.get(reverse('accounts:logout')).status_code, 405)

    def test_profile_update_with_avatar(self):
        self.client.force_login(self.buyer)
        resp = self.client.post(reverse('accounts:profile'), {
            'first_name': 'Updated',
            'last_name': 'Buyer',
            'email': 'buyer@kimtextile.test',
            'company_name': 'Updated Mill Co.',
            'phone': '+82 2-555-7777',
            'country': 'Vietnam',
            'city': 'Ho Chi Minh City',
            'avatar': make_test_image('avatar.png'),
        })
        self.assertRedirects(resp, reverse('accounts:profile'))
        self.buyer.refresh_from_db()
        self.assertEqual(self.buyer.first_name, 'Updated')
        self.assertEqual(self.buyer.profile.company_name, 'Updated Mill Co.')


class EnquiryWorkflowAndPermissionTests(BaseProjectTestCase):
    def test_valid_anonymous_enquiry_and_session_confirmation(self):
        resp = self.client.post(reverse('enquiries:create'), {
            'enquiry_type': 'quote',
            'machinery': self.machine_1.pk,
            'full_name': 'Marcus Tan',
            'email': 'marcus@texcorp.example.com',
            'phone': '+65 6555 0123',
            'company_name': 'TexCorp',
            'country': 'Singapore',
            'quantity': 2,
            'budget': '$150,000',
            'preferred_contact': 'email',
            'subject': 'Need CIF quote for 2 looms',
            'message': 'Please send commercial quotation and estimated delivery time.',
        })
        enquiry = CustomerEnquiry.objects.get(email='marcus@texcorp.example.com')
        self.assertRedirects(resp, reverse('enquiries:success', kwargs={'reference_code': enquiry.reference_code}))
        self.assertTrue(enquiry.reference_code.startswith('ENQ-'))

        # Another anonymous session must NOT be able to view the confirmation
        other_client = self.client_class()
        self.assertEqual(
            other_client.get(reverse('enquiries:success', kwargs={'reference_code': enquiry.reference_code})).status_code,
            403,
        )

        # Submitting a second enquiry in the same session keeps the first confirmation accessible
        resp2 = self.client.post(reverse('core:contact'), {
            'enquiry_type': 'general',
            'full_name': 'Marcus Tan',
            'email': 'marcus2@texcorp.example.com',
            'phone': '+65 6555 0199',
            'quantity': 1,
            'preferred_contact': 'email',
            'subject': 'Follow-up contact question',
            'message': 'Checking commissioning availability for next quarter.',
        })
        enquiry2 = CustomerEnquiry.objects.get(email='marcus2@texcorp.example.com')
        self.assertRedirects(resp2, reverse('enquiries:success', kwargs={'reference_code': enquiry2.reference_code}))
        self.assertEqual(
            self.client.get(reverse('enquiries:success', kwargs={'reference_code': enquiry.reference_code})).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse('enquiries:success', kwargs={'reference_code': enquiry2.reference_code})).status_code,
            200,
        )

    def test_invalid_enquiry_validation_errors(self):
        resp = self.client.post(reverse('enquiries:create'), {
            'enquiry_type': 'quote',
            'full_name': 'A',
            'email': 'not-an-email',
            'phone': 'abc',
            'quantity': 0,
            'preferred_contact': 'email',
            'subject': 'Hi',
            'message': 'Too short',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'has-error')
        self.assertContains(resp, 'Enter a valid email address')
        self.assertContains(resp, 'Enter a valid phone number')
        self.assertContains(resp, 'at least 10 characters')
        self.assertEqual(CustomerEnquiry.objects.count(), 0)

        # Phone containing only punctuation/spaces must be rejected
        resp_punct = self.client.post(reverse('enquiries:create'), {
            'enquiry_type': 'quote',
            'full_name': 'Valid Name',
            'email': 'valid@example.com',
            'phone': '--- --- ()',
            'quantity': 1,
            'preferred_contact': 'email',
            'subject': 'Valid subject',
            'message': 'Valid requirement message with sufficient length.',
        })
        self.assertEqual(resp_punct.status_code, 200)
        self.assertContains(resp_punct, 'Enter a valid phone number')
        self.assertEqual(CustomerEnquiry.objects.count(), 0)

    def test_enquiry_ownership_permissions(self):
        enq = CustomerEnquiry.objects.create(
            user=self.buyer,
            machinery=self.machine_1,
            enquiry_type='quote',
            full_name='Buyer One',
            email=self.buyer.email,
            phone='+82 2-555-0100',
            quantity=1,
            preferred_contact='email',
            subject='Private enquiry',
            message='Please send me pricing for one unit.',
        )
        # Anonymous redirected
        self.assertEqual(self.client.get(enq.get_absolute_url()).status_code, 302)
        # Other buyer forbidden
        self.client.force_login(self.other_buyer)
        self.assertEqual(self.client.get(enq.get_absolute_url()).status_code, 403)
        # Owner allowed
        self.client.force_login(self.buyer)
        self.assertEqual(self.client.get(enq.get_absolute_url()).status_code, 200)
        # Staff allowed
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(enq.get_absolute_url()).status_code, 200)


class DashboardAndAdminPermissionTests(BaseProjectTestCase):
    def test_dashboard_access_control(self):
        dash_urls = [
            reverse('dashboard:home'),
            reverse('dashboard:machinery_list'),
            reverse('dashboard:category_list'),
            reverse('dashboard:specification_list'),
            reverse('dashboard:enquiry_list'),
            reverse('dashboard:user_list'),
        ]
        # Anonymous -> redirect to login
        for url in dash_urls:
            self.assertEqual(self.client.get(url).status_code, 302)

        # Non-staff buyer -> 403 Forbidden
        self.client.force_login(self.buyer)
        for url in dash_urls:
            self.assertEqual(self.client.get(url).status_code, 403)

        # Staff -> 200 OK
        self.client.force_login(self.staff)
        for url in dash_urls:
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_dashboard_machinery_validation_and_crud(self):
        self.client.force_login(self.staff)
        # Missing price AND price_on_request unchecked, invalid brochure extension
        bad_brochure = SimpleUploadedFile('evil.exe', b'MZfake', content_type='application/octet-stream')
        bad_resp = self.client.post(reverse('dashboard:machinery_create'), {
            'name': 'Bad Loom',
            'sku': 'KTM-BAD-01',
            'category': self.cat_loom.pk,
            'brand': 'KimTech',
            'model_number': 'B1',
            'year_of_manufacture': 1900,
            'condition': 'new',
            'currency': 'USD',
            'stock_status': 'available',
            'short_description': 'Bad data test',
            'description': 'Should fail validation.',
            'brochure': bad_brochure,
        })
        self.assertEqual(bad_resp.status_code, 200)
        self.assertContains(bad_resp, 'Provide a price or check')
        self.assertContains(bad_resp, 'must be between 1970')
        self.assertContains(bad_resp, 'must be a PDF file')

        # Valid create with image upload and PDF brochure
        pdf = SimpleUploadedFile('brochure.pdf', b'%PDF-1.4\n%test', content_type='application/pdf')
        good_resp = self.client.post(reverse('dashboard:machinery_create'), {
            'name': 'TurboLoom X1',
            'sku': 'KTM-X1-2025',
            'category': self.cat_loom.pk,
            'brand': 'KimTech',
            'model_number': 'TL-X1',
            'year_of_manufacture': 2025,
            'condition': 'new',
            'price': '88000.00',
            'currency': 'USD',
            'stock_status': 'available',
            'short_description': 'High-output weaving unit',
            'description': 'Full commercial description of TurboLoom X1.',
            'main_image': make_test_image('turboloom.png'),
            'brochure': pdf,
            'is_active': 'on',
        })
        machine = Machinery.objects.get(sku='KTM-X1-2025')
        self.assertRedirects(good_resp, reverse('dashboard:machinery_edit', kwargs={'pk': machine.pk}))

        # Attach & remove specification
        add_spec = self.client.post(reverse('dashboard:machinery_spec_add', kwargs={'pk': machine.pk}), {
            'specification': self.spec_speed.pk,
            'value': '1200',
            'notes': 'Max tested',
        })
        self.assertRedirects(add_spec, reverse('dashboard:machinery_edit', kwargs={'pk': machine.pk}))
        mspec = MachinerySpecification.objects.get(machinery=machine, specification=self.spec_speed)
        self.assertEqual(mspec.value, '1200')

        self.client.post(reverse('dashboard:machinery_spec_remove', kwargs={'pk': machine.pk, 'spec_pk': mspec.pk}))
        self.assertFalse(MachinerySpecification.objects.filter(pk=mspec.pk).exists())

        # Delete machine
        self.client.post(reverse('dashboard:machinery_delete', kwargs={'pk': machine.pk}))
        self.assertFalse(Machinery.objects.filter(pk=machine.pk).exists())

    def test_protected_category_and_spec_deletion_handled_gracefully(self):
        self.client.force_login(self.staff)
        # Category with machines must NOT crash with 500
        resp = self.client.post(reverse('dashboard:category_delete', kwargs={'pk': self.cat_loom.pk}), follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(Category.objects.filter(pk=self.cat_loom.pk).exists())
        self.assertContains(resp, 'Cannot delete')

        # Specification used by machines must NOT crash with 500
        resp = self.client.post(
            reverse('dashboard:specification_def_delete', kwargs={'pk': self.spec_speed.pk}),
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(SpecificationDefinition.objects.filter(pk=self.spec_speed.pk).exists())
        self.assertContains(resp, 'Cannot delete')

    def test_django_admin_registered_models_load(self):
        self.client.force_login(self.staff)
        admin_user = User.objects.create_superuser('superadmin', 'super@test.com', 'SuperPass123!')
        self.client.force_login(admin_user)
        for url_name in [
            'admin:index',
            'admin:categories_category_changelist',
            'admin:machinery_machinery_changelist',
            'admin:specifications_specificationdefinition_changelist',
            'admin:enquiries_customerenquiry_changelist',
            'admin:accounts_userprofile_changelist',
        ]:
            resp = self.client.get(reverse(url_name))
            self.assertEqual(resp.status_code, 200, f'Admin page failed: {url_name}')
