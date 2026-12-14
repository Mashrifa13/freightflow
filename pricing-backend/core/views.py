from rest_framework import viewsets
from .models import Customer
from .serializers import CustomerSerializer
from rest_framework.decorators import api_view
from rest_framework.response import Response


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all().order_by('-created_at')
    serializer_class = CustomerSerializer

@api_view(['GET'])
def home(request):
    return Response({
        "message": "FreightFlow Backend is running!",
        "status": "success"
    })