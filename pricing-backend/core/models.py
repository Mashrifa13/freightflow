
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
