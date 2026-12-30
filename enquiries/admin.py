from django.contrib import admin

from .models import CustomerEnquiry


@admin.register(CustomerEnquiry)
class CustomerEnquiryAdmin(admin.ModelAdmin):
    list_display = (
        'reference_code',
        'full_name',
        'company_name',
        'enquiry_type',
        'machinery',
        'quantity',
        'status',
        'created_at',
    )
    list_filter = ('status', 'enquiry_type', 'preferred_contact', 'created_at')
    search_fields = ('reference_code', 'full_name', 'email', 'company_name', 'subject', 'message')
    readonly_fields = ('reference_code', 'created_at', 'updated_at')
    list_editable = ('status',)
    fieldsets = (
        ('Enquiry Reference', {
            'fields': ('reference_code', 'status', 'enquiry_type', 'machinery', 'user'),
        }),
        ('Customer Contact', {
            'fields': ('full_name', 'email', 'phone', 'company_name', 'country', 'preferred_contact'),
        }),
        ('Requirement Details', {
            'fields': ('subject', 'quantity', 'budget', 'message'),
        }),
        ('Internal Tracking', {
            'fields': ('staff_notes', 'created_at', 'updated_at'),
        }),
    )
