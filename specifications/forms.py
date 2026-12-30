from django import forms

from .models import MachinerySpecification, SpecificationDefinition, SpecificationGroup


class SpecificationGroupForm(forms.ModelForm):
    class Meta:
        model = SpecificationGroup
        fields = ('name', 'display_order')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Performance'}),
            'display_order': forms.NumberInput(attrs={'class': 'form-input', 'min': 0}),
        }


class SpecificationDefinitionForm(forms.ModelForm):
    class Meta:
        model = SpecificationDefinition
        fields = ('group', 'name', 'unit', 'description', 'display_order')
        widgets = {
            'group': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Max Weaving Width'}),
            'unit': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. cm, rpm, kW'}),
            'description': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Short description'}),
            'display_order': forms.NumberInput(attrs={'class': 'form-input', 'min': 0}),
        }


class MachinerySpecificationForm(forms.ModelForm):
    class Meta:
        model = MachinerySpecification
        fields = ('specification', 'value', 'notes')
        widgets = {
            'specification': forms.Select(attrs={'class': 'form-select'}),
            'value': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. 190 - 390'}),
            'notes': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Optional note'}),
        }
