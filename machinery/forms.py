from django import forms

from .models import Machinery, MachineryImage


class MachineryForm(forms.ModelForm):
    class Meta:
        model = Machinery
        fields = (
            'name',
            'slug',
            'sku',
            'category',
            'brand',
            'model_number',
            'year_of_manufacture',
            'condition',
            'price',
            'currency',
            'price_on_request',
            'stock_status',
            'short_description',
            'description',
            'main_image',
            'brochure',
            'is_featured',
            'is_active',
        )
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. OmniPlus-i Air-Jet Loom'}),
            'slug': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Auto-generated if left blank'}),
            'sku': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. KTM-AJL-9100'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'brand': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. KimTech / Tsudakoma'}),
            'model_number': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. ZAX9200i'}),
            'year_of_manufacture': forms.NumberInput(attrs={'class': 'form-input', 'min': 1970}),
            'condition': forms.Select(attrs={'class': 'form-select'}),
            'price': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01', 'min': '0'}),
            'currency': forms.Select(attrs={'class': 'form-select'}),
            'price_on_request': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
            'stock_status': forms.Select(attrs={'class': 'form-select'}),
            'short_description': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'One-line summary for listing cards'}),
            'description': forms.Textarea(attrs={'class': 'form-textarea', 'rows': 5}),
            'main_image': forms.ClearableFileInput(attrs={'class': 'form-file'}),
            'brochure': forms.ClearableFileInput(attrs={'class': 'form-file', 'accept': '.pdf'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }


class MachineryImageForm(forms.ModelForm):
    class Meta:
        model = MachineryImage
        fields = ('image', 'alt_text', 'display_order')
        widgets = {
            'image': forms.ClearableFileInput(attrs={'class': 'form-file'}),
            'alt_text': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Describe the image'}),
            'display_order': forms.NumberInput(attrs={'class': 'form-input', 'min': 0}),
        }
