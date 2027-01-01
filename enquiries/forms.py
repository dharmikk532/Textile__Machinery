from django import forms

from machinery.models import Machinery

from .models import CustomerEnquiry


class CustomerEnquiryForm(forms.ModelForm):
    class Meta:
        model = CustomerEnquiry
        fields = (
            'enquiry_type',
            'machinery',
            'full_name',
            'email',
            'phone',
            'company_name',
            'country',
            'quantity',
            'budget',
            'preferred_contact',
            'subject',
            'message',
        )
        widgets = {
            'enquiry_type': forms.Select(attrs={'class': 'form-select'}),
            'machinery': forms.Select(attrs={'class': 'form-select'}),
            'full_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Full name', 'autocomplete': 'name'}),
            'email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'name@company.com', 'autocomplete': 'email'}),
            'phone': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+82 2-555-0100', 'autocomplete': 'tel'}),
            'company_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Textile Mill / Company name', 'autocomplete': 'organization'}),
            'country': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Country', 'autocomplete': 'country-name'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-input', 'min': 1}),
            'budget': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. $50,000 – $120,000'}),
            'preferred_contact': forms.Select(attrs={'class': 'form-select'}),
            'subject': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Brief subject of your enquiry'}),
            'message': forms.Textarea(attrs={
                'class': 'form-textarea',
                'rows': 5,
                'placeholder': 'Share production requirements, target fabric types, delivery timeline, or installation location…',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['machinery'].queryset = (
            Machinery.objects.filter(is_active=True, category__is_active=True).order_by('name')
        )
        self.fields['machinery'].required = False
        self.fields['machinery'].empty_label = '— General / Not machine-specific —'

    def clean_company_name(self):
        return self.cleaned_data.get('company_name', '').strip()

    def clean_country(self):
        return self.cleaned_data.get('country', '').strip()

    def clean_budget(self):
        return self.cleaned_data.get('budget', '').strip()

    def clean_full_name(self):
        value = self.cleaned_data['full_name'].strip()
        if len(value) < 2:
            raise forms.ValidationError('Please enter your full name (at least 2 characters).')
        return value

    def clean_subject(self):
        value = self.cleaned_data['subject'].strip()
        if len(value) < 3:
            raise forms.ValidationError('Please enter a subject (at least 3 characters).')
        return value

    def clean_message(self):
        value = self.cleaned_data['message'].strip()
        if len(value) < 10:
            raise forms.ValidationError('Please provide at least 10 characters describing your requirement.')
        return value


class EnquiryStatusForm(forms.ModelForm):
    class Meta:
        model = CustomerEnquiry
        fields = ('status', 'staff_notes')
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'staff_notes': forms.Textarea(attrs={
                'class': 'form-textarea',
                'rows': 4,
                'placeholder': 'Add quotation details, follow-up dates, or internal notes…',
            }),
        }
