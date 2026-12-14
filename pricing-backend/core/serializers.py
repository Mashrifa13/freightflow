from django.utils import timezone
from rest_framework import serializers
from .models import Customer, Agent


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