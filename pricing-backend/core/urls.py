from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AgentQuotationViewSet, CustomerViewSet, AgentViewSet, EnquiryViewSet, RateRequestViewSet, home, public_rfq_response

router = DefaultRouter()
router.register('customers', CustomerViewSet, basename='customer')
router.register('agents', AgentViewSet, basename='agent')
router.register('enquiries', EnquiryViewSet, basename='enquiry')
router.register('rate-requests', RateRequestViewSet, basename='rate-request')
router.register('agent-quotations', AgentQuotationViewSet, basename='agent-quotation')

urlpatterns = [
    path('', home, name='home'),
    path('public/rfq-response/<str:token>/', public_rfq_response, name='public-rfq-response'),
    path('', include(router.urls)),
]
