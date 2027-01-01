from django.contrib import admin

from .models import Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'division', 'display_order', 'is_active', 'machine_count', 'updated_at')
    list_filter = ('division', 'is_active')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('division', 'display_order', 'is_active')

    @admin.display(description='Machines')
    def machine_count(self, obj):
        return obj.machines.count()
