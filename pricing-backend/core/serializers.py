from django.utils import timezone
from rest_framework import serializers
from .models import AgentQuotation, Customer, Agent, Enquiry, RateRequest


class CustomerSerializer(serializers.ModelSerializer):

    class Meta:
        model = Customer
        fields = '__all__'

    def create(self, validated_data):
        # First, save the customer to generate its database ID
        customer = Customer.objects.create(**validated_data)

        # Generate the customer code using its database ID
        customer.customer_code = (
            f"CUST-{timezone.localdate().year}-{customer.id:03d}"
        )

        customer.save(update_fields=['customer_code'])

        return customer


class AgentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Agent
        fields = '__all__'

    def create(self, validated_data):
        # First, save the agent to generate its database ID
        agent = Agent.objects.create(**validated_data)

        # Generate the agent code using its database ID
        agent.agent_code = (
            f"AGT-{timezone.localdate().year}-{agent.id:03d}"
        )

        agent.save(update_fields=['agent_code'])

        return agent


class EnquirySerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)

    class Meta:
        model = Enquiry
        fields = '__all__'
        read_only_fields = ('enquiry_no', 'created_at', 'updated_at')

    def create(self, validated_data):
        enquiry = Enquiry.objects.create(**validated_data)
        enquiry.enquiry_no = (
            f"ENQ-{timezone.localdate().year}-{enquiry.id:03d}"
        )
        enquiry.save(update_fields=['enquiry_no'])
        return enquiry


class RateRequestSerializer(serializers.ModelSerializer):
    enquiry_no = serializers.CharField(source='enquiry.enquiry_no', read_only=True)
    customer_name = serializers.CharField(source='enquiry.customer.name', read_only=True)
    shipment_mode = serializers.CharField(source='enquiry.shipment_mode', read_only=True)
    shipment_type = serializers.CharField(source='enquiry.shipment_type', read_only=True)
    pol = serializers.CharField(source='enquiry.pol', read_only=True)
    pod = serializers.CharField(source='enquiry.pod', read_only=True)
    incoterms = serializers.CharField(source='enquiry.incoterms', read_only=True)
    expected_shipping_date = serializers.DateField(source='enquiry.expected_shipping_date', read_only=True)
    commodity = serializers.CharField(source='enquiry.commodity', read_only=True)
    cargo_description = serializers.CharField(source='enquiry.cargo_description', read_only=True)
    no_of_packages = serializers.IntegerField(source='enquiry.no_of_packages', read_only=True)
    gross_weight = serializers.DecimalField(source='enquiry.gross_weight', max_digits=12, decimal_places=2, read_only=True)
    gross_weight_unit = serializers.CharField(source='enquiry.gross_weight_unit', read_only=True)
    volume_cbm = serializers.DecimalField(source='enquiry.volume_cbm', max_digits=12, decimal_places=3, read_only=True)
    containers = serializers.JSONField(source='enquiry.containers', read_only=True)

    class Meta:
        model = RateRequest
        fields = '__all__'
        read_only_fields = ('rfq_no', 'created_at', 'updated_at')

    def create(self, validated_data):
        rate_request = RateRequest.objects.create(**validated_data)
        rate_request.rfq_no = (
            f"RFQ-{timezone.localdate().year}-{rate_request.id:03d}"
        )
        rate_request.save(update_fields=['rfq_no'])
        return rate_request


class PublicRateRequestSerializer(serializers.ModelSerializer):
    enquiry_no = serializers.CharField(source='enquiry.enquiry_no', read_only=True)
    shipment_mode = serializers.CharField(source='enquiry.shipment_mode', read_only=True)
    shipment_type = serializers.CharField(source='enquiry.shipment_type', read_only=True)
    pol = serializers.CharField(source='enquiry.pol', read_only=True)
    pod = serializers.CharField(source='enquiry.pod', read_only=True)
    incoterms = serializers.CharField(source='enquiry.incoterms', read_only=True)
    expected_shipping_date = serializers.DateField(source='enquiry.expected_shipping_date', read_only=True)
    commodity = serializers.CharField(source='enquiry.commodity', read_only=True)
    cargo_description = serializers.CharField(source='enquiry.cargo_description', read_only=True)
    no_of_packages = serializers.IntegerField(source='enquiry.no_of_packages', read_only=True)
    gross_weight = serializers.DecimalField(source='enquiry.gross_weight', max_digits=12, decimal_places=2, read_only=True)
    gross_weight_unit = serializers.CharField(source='enquiry.gross_weight_unit', read_only=True)
    volume_cbm = serializers.DecimalField(source='enquiry.volume_cbm', max_digits=12, decimal_places=3, read_only=True)
    containers = serializers.JSONField(source='enquiry.containers', read_only=True)

    class Meta:
        model = RateRequest
        fields = (
            'id', 'rfq_no', 'enquiry_no', 'request_date', 'response_deadline',
            'special_instructions', 'status', 'shipment_mode', 'shipment_type',
            'pol', 'pod', 'incoterms', 'expected_shipping_date', 'commodity',
            'cargo_description', 'no_of_packages', 'gross_weight',
            'gross_weight_unit', 'volume_cbm', 'containers',
        )


class AgentQuotationSerializer(serializers.ModelSerializer):
    quotation_no = serializers.SerializerMethodField()
    rfq_no = serializers.CharField(source='rate_request.rfq_no', read_only=True)
    enquiry_no = serializers.CharField(source='rate_request.enquiry.enquiry_no', read_only=True)
    customer_name = serializers.CharField(source='rate_request.enquiry.customer.name', read_only=True)
    pol = serializers.CharField(source='rate_request.enquiry.pol', read_only=True)
    pod = serializers.CharField(source='rate_request.enquiry.pod', read_only=True)
    shipment_mode = serializers.CharField(source='rate_request.enquiry.shipment_mode', read_only=True)
    shipment_type = serializers.CharField(source='rate_request.enquiry.shipment_type', read_only=True)
    commodity = serializers.CharField(source='rate_request.enquiry.commodity', read_only=True)
    cargo_description = serializers.CharField(source='rate_request.enquiry.cargo_description', read_only=True)
    no_of_packages = serializers.IntegerField(source='rate_request.enquiry.no_of_packages', read_only=True)
    gross_weight = serializers.DecimalField(source='rate_request.enquiry.gross_weight', max_digits=12, decimal_places=2, read_only=True)
    gross_weight_unit = serializers.CharField(source='rate_request.enquiry.gross_weight_unit', read_only=True)
    volume_cbm = serializers.DecimalField(source='rate_request.enquiry.volume_cbm', max_digits=12, decimal_places=3, read_only=True)
    containers = serializers.JSONField(source='rate_request.enquiry.containers', read_only=True)
    agent_name = serializers.CharField(source='agent.name', read_only=True)
    agent_id = serializers.IntegerField(source='agent.id', read_only=True)

    class Meta:
        model = AgentQuotation
        fields = '__all__'
        read_only_fields = ('rate_request', 'agent', 'submitted_at', 'updated_at')

    def get_quotation_no(self, obj):
        return f'QUO-{obj.submitted_at.year}-{obj.id:03d}'
