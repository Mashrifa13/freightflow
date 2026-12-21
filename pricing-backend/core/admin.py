from django.contrib import admin
from .models import Customer, Agent, Enquiry, RateRequest, AgentQuotation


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


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = (
        'agent_code',
        'name',
        'agent_type',
        'contact_person',
        'email',
        'country',
        'status',
    )

    search_fields = (
        'agent_code',
        'name',
        'email',
        'contact_person',
    )

    list_filter = ('agent_type', 'status', 'country')


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('enquiry_no', 'customer', 'shipment_mode', 'pol', 'pod', 'status', 'created_at')
    search_fields = ('enquiry_no', 'customer__name', 'pol', 'pod', 'commodity')
    list_filter = ('shipment_mode', 'status')


@admin.register(RateRequest)
class RateRequestAdmin(admin.ModelAdmin):
    list_display = ('rfq_no', 'enquiry', 'get_commodity', 'request_date', 'response_deadline', 'status')
    search_fields = ('rfq_no', 'enquiry__enquiry_no', 'enquiry__customer__name', 'enquiry__commodity')
    list_filter = ('status',)

    @admin.display(description='Commodity', ordering='enquiry__commodity')
    def get_commodity(self, obj):
        return obj.enquiry.commodity


@admin.register(AgentQuotation)
class AgentQuotationAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'rate_request',
        'get_commodity',
        'agent',
        'currency',
        'total_buying_rate',
        'quotation_date',
        'validity_date',
        'status',
    )
    search_fields = ('rate_request__rfq_no', 'rate_request__enquiry__commodity', 'agent__name', 'agent__agent_code')
    list_filter = ('status', 'currency', 'quotation_date')
    readonly_fields = ('submitted_at', 'updated_at')

    @admin.display(description='Commodity', ordering='rate_request__enquiry__commodity')
    def get_commodity(self, obj):
        return obj.rate_request.enquiry.commodity
