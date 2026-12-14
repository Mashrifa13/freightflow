from rest_framework import viewsets
from .models import Customer, Agent
from .serializers import CustomerSerializer, AgentSerializer
from rest_framework.decorators import api_view
from rest_framework.response import Response


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all().order_by('-created_at')
    serializer_class = CustomerSerializer


class AgentViewSet(viewsets.ModelViewSet):
    queryset = Agent.objects.all().order_by('-created_at')
    serializer_class = AgentSerializer


@api_view(['GET'])
def home(request):
    return Response({
        "message": "FreightFlow Backend is running!",
        "status": "success"
    })