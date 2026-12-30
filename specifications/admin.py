from django.contrib import admin

from .models import MachinerySpecification, SpecificationDefinition, SpecificationGroup


@admin.register(SpecificationGroup)
class SpecificationGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'display_order')
    list_editable = ('display_order',)
    search_fields = ('name',)


@admin.register(SpecificationDefinition)
class SpecificationDefinitionAdmin(admin.ModelAdmin):
    list_display = ('name', 'group', 'unit', 'display_order')
    list_filter = ('group',)
    list_editable = ('display_order',)
    search_fields = ('name', 'unit', 'description')


@admin.register(MachinerySpecification)
class MachinerySpecificationAdmin(admin.ModelAdmin):
    list_display = ('machinery', 'specification', 'value', 'notes')
    list_filter = ('specification__group', 'specification')
    search_fields = ('machinery__name', 'specification__name', 'value')
    autocomplete_fields = ('machinery', 'specification')
