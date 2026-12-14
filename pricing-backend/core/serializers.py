from rest_framework import serializers
from .models import Customer


class CustomerSerializer(serializers.ModelSerializer):

    class Meta:
        model = Customer
        fields = '__all__'

    def create(self, validated_data):
        # First, save the customer to generate its database ID
        customer = Customer.objects.create(**validated_data)

        # Generate the customer code using its database ID
        from django.utils import timezone

        customer.customer_code = (
            f"CUST-{timezone.localdate().year}-{customer.id:03d}"
        )

        customer.save(update_fields=['customer_code'])

        return customer