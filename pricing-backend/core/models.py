
from django.db import models


class Customer(models.Model):

    CUSTOMER_TYPES = [
        ('Shipper', 'Shipper'),
        ('Consignee', 'Consignee'),
        ('Freight Forwarder', 'Freight Forwarder'),
        ('Customs Broker', 'Customs Broker'),
        ('Third Party Logistics (3PL)', 'Third Party Logistics (3PL)'),
    ]

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Pending', 'Pending'),
        ('Inactive', 'Inactive'),
        ('Suspended', 'Suspended'),
    ]

    customer_code = models.CharField(
        max_length=30,
        unique=True,
        blank=True
    )

    name = models.CharField(max_length=255)

    customer_type = models.CharField(
        max_length=50,
        choices=CUSTOMER_TYPES
    )

    company_registration_number = models.CharField(
        max_length=100,
        blank=True
    )

    tax_vat_number = models.CharField(
        max_length=100,
        blank=True
    )

    website = models.URLField(blank=True)

    contact_person = models.CharField(max_length=150)

    email = models.EmailField()

    phone = models.CharField(max_length=30)

    alternate_phone = models.CharField(
        max_length=30,
        blank=True
    )

    country = models.CharField(max_length=100)

    state = models.CharField(max_length=100, blank=True)

    city = models.CharField(max_length=100, blank=True)

    postal_code = models.CharField(max_length=20, blank=True)

    address = models.TextField(blank=True)

    credit_limit = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True
    )

    credit_days = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Active'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.customer_code} - {self.name}"


class Agent(models.Model):

    AGENT_TYPES = [
        ('Origin Agent', 'Origin Agent'),
        ('Destination Agent', 'Destination Agent'),
        ('Customs Broker', 'Customs Broker'),
        ('Transporter / Haulier', 'Transporter / Haulier'),
        ('Warehouse Partner', 'Warehouse Partner'),
        ('Co-Loader', 'Co-Loader'),
    ]

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Pending', 'Pending'),
        ('Inactive', 'Inactive'),
        ('Suspended', 'Suspended'),
    ]

    agent_code = models.CharField(
        max_length=30,
        unique=True,
        blank=True
    )

    name = models.CharField(max_length=255)

    agent_type = models.CharField(
        max_length=50,
        choices=AGENT_TYPES
    )

    company_registration_number = models.CharField(
        max_length=100,
        blank=True
    )

    tax_vat_number = models.CharField(
        max_length=100,
        blank=True
    )

    website = models.URLField(blank=True)

    contact_person = models.CharField(max_length=150)

    email = models.EmailField()

    phone = models.CharField(max_length=30)

    alternate_phone = models.CharField(
        max_length=30,
        blank=True
    )

    country = models.CharField(max_length=100)

    state = models.CharField(max_length=100, blank=True)

    city = models.CharField(max_length=100, blank=True)

    postal_code = models.CharField(max_length=20, blank=True)

    address = models.TextField(blank=True)

    credit_limit = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True
    )

    credit_days = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Active'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.agent_code} - {self.name}"


class Enquiry(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Pricing', 'Pricing'),
        ('In Progress', 'In Progress'),
        ('Quoted', 'Quoted'),
        ('Closed', 'Closed'),
        ('Cancelled', 'Cancelled'),
    ]

    enquiry_no = models.CharField(max_length=30, unique=True, blank=True)
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name='enquiries'
    )
    contact_person = models.CharField(max_length=150, blank=True)
    enquiry_date = models.DateField()
    shipment_mode = models.CharField(max_length=20)
    shipment_type = models.CharField(max_length=20, blank=True)
    pol = models.CharField(max_length=255)
    pod = models.CharField(max_length=255)
    incoterms = models.CharField(max_length=10, blank=True)
    expected_shipping_date = models.DateField(null=True, blank=True)
    commodity = models.CharField(max_length=255)
    cargo_description = models.TextField(blank=True)
    no_of_packages = models.PositiveIntegerField(null=True, blank=True)
    gross_weight = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    gross_weight_unit = models.CharField(max_length=10, default='kg')
    volume_cbm = models.DecimalField(max_digits=12, decimal_places=3, null=True, blank=True)
    containers = models.JSONField(default=list, blank=True)
    special_instructions = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.enquiry_no


class RateRequest(models.Model):
    STATUS_CHOICES = [
        ('Draft', 'Draft'),
        ('Sent', 'Sent'),
        ('Partially Responded', 'Partially Responded'),
        ('Responses Received', 'Responses Received'),
        ('Closed', 'Closed'),
        ('Cancelled', 'Cancelled'),
    ]

    rfq_no = models.CharField(max_length=30, unique=True, blank=True)
    enquiry = models.ForeignKey(
        Enquiry, on_delete=models.PROTECT, related_name='rate_requests'
    )
    request_date = models.DateField()
    response_deadline = models.DateField()
    special_instructions = models.TextField(blank=True)
    agents = models.JSONField(default=list, blank=True)
    email_subject = models.CharField(max_length=255, blank=True)
    email_body = models.TextField(blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.rfq_no


class RFQInvitation(models.Model):
    STATUS_CHOICES = [('Sent', 'Sent'), ('Submitted', 'Submitted'), ('Expired', 'Expired')]

    rate_request = models.ForeignKey(RateRequest, on_delete=models.CASCADE, related_name='invitations')
    agent = models.ForeignKey(Agent, on_delete=models.PROTECT, related_name='rfq_invitations')
    token_hash = models.CharField(max_length=64, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Sent')
    sent_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['rate_request', 'agent'], name='one_invitation_per_rfq_agent'),
        ]


class AgentQuotation(models.Model):
    rate_request = models.ForeignKey(RateRequest, on_delete=models.CASCADE, related_name='agent_quotations')
    agent = models.ForeignKey(Agent, on_delete=models.PROTECT, related_name='quotations')
    quotation_date = models.DateField()
    validity_date = models.DateField()
    currency = models.CharField(max_length=10, default='USD')
    freight_charges = models.JSONField(default=list, blank=True)
    origin_charges = models.JSONField(default=list, blank=True)
    destination_charges = models.JSONField(default=list, blank=True)
    other_charges = models.JSONField(default=list, blank=True)
    total_freight = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_origin = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_destination = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_other = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_buying_rate = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(max_length=30, default='Pending Review')
    remarks = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['rate_request', 'agent'], name='one_quote_per_rfq_agent'),
        ]
