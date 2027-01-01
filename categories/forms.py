from django import forms

from .models import Category


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name', 'slug', 'division', 'description', 'image', 'icon', 'display_order', 'is_active')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Air-Jet Looms'}),
            'slug': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Leave blank to auto-generate'}),
            'division': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-textarea', 'rows': 4}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-file'}),
            'icon': forms.Select(attrs={'class': 'form-select'}),
            'display_order': forms.NumberInput(attrs={'class': 'form-input', 'min': 0}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }
