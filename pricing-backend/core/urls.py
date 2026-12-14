from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CustomerViewSet, AgentViewSet, home

router = DefaultRouter()
router.register('customers', CustomerViewSet, basename='customer')
router.register('agents', AgentViewSet, basename='agent')

urlpatterns = [
    path('', home, name='home'),
    path('', include(router.urls)),
]