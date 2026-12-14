from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        'customer_code',
        'name',
        'customer_type',
        'contact_person',
        'email',
        'country',
        'status',
    )

    search_fields = (
        'customer_code',
        'name',
        'email',
        'contact_person',
    )

    list_filter = ('customer_type', 'status', 'country')