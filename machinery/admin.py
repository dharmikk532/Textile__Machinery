from django.contrib import admin

from specifications.models import MachinerySpecification

from .models import Machinery, MachineryImage


class MachineryImageInline(admin.TabularInline):
    model = MachineryImage
    extra = 1
    fields = ('image', 'alt_text', 'display_order')


class MachinerySpecificationInline(admin.TabularInline):
    model = MachinerySpecification
    extra = 1
    autocomplete_fields = ('specification',)
    fields = ('specification', 'value', 'notes')


@admin.register(Machinery)
class MachineryAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'sku',
        'category',
        'brand',
        'condition',
        'stock_status',
        'is_featured',
        'is_active',
    )
    list_filter = ('category', 'condition', 'stock_status', 'is_featured', 'is_active', 'brand')
    search_fields = ('name', 'sku', 'brand', 'model_number', 'short_description')
    prepopulated_fields = {'slug': ('brand', 'name')}
    list_editable = ('stock_status', 'is_featured', 'is_active')
    inlines = (MachinerySpecificationInline, MachineryImageInline)
    fieldsets = (
        ('Core Information', {
            'fields': ('name', 'slug', 'sku', 'category', 'brand', 'model_number', 'year_of_manufacture'),
        }),
        ('Pricing & Availability', {
            'fields': ('condition', 'price', 'currency', 'price_on_request', 'stock_status'),
        }),
        ('Description & Media', {
            'fields': ('short_description', 'description', 'main_image', 'brochure'),
        }),
        ('Visibility', {
            'fields': ('is_featured', 'is_active'),
        }),
    )


@admin.register(MachineryImage)
class MachineryImageAdmin(admin.ModelAdmin):
    list_display = ('machinery', 'alt_text', 'display_order', 'created_at')
    search_fields = ('machinery__name', 'alt_text')
