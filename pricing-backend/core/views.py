from copy import deepcopy
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import secrets
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import EmailMessage, mailers
from django.core.validators import validate_email
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework import status, viewsets
from .models import AgentQuotation, Customer, Agent, Enquiry, RFQInvitation, RateRequest
from .serializers import (
    AgentQuotationSerializer,
    CustomerSerializer,
    AgentSerializer,
    EnquirySerializer,
    PublicRateRequestSerializer,
    RateRequestSerializer,
)
from rest_framework.decorators import action, api_view
from rest_framework.response import Response


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all().order_by('-created_at')
    serializer_class = CustomerSerializer


class AgentViewSet(viewsets.ModelViewSet):
    queryset = Agent.objects.all().order_by('-created_at')
    serializer_class = AgentSerializer


class EnquiryViewSet(viewsets.ModelViewSet):
    queryset = Enquiry.objects.select_related('customer').all().order_by('-created_at')
    serializer_class = EnquirySerializer


class RateRequestViewSet(viewsets.ModelViewSet):
    queryset = RateRequest.objects.select_related('enquiry__customer').all().order_by('-created_at')
    serializer_class = RateRequestSerializer

    @action(detail=True, methods=['post'])
    def send(self, request, pk=None):
        """Deliver the reviewed RFQ separately to every valid agent email."""
        rate_request = self.get_object()
        subject = (request.data.get('email_subject') or '').strip()
        body = (request.data.get('email_body') or '').strip()

        if not subject or not body:
            return Response(
                {'detail': 'Email subject and body are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        mailer_config = settings.MAILERS.get('default', {})
        mailer_options = mailer_config.get('OPTIONS', {})
        mailer_backend = mailer_config.get(
            'BACKEND', 'django.core.mail.backends.smtp.EmailBackend'
        )
        if (
            mailer_backend == 'django.core.mail.backends.smtp.EmailBackend'
            and not mailer_options.get('host')
        ):
            return Response(
                {
                    'detail': (
                        'SMTP is not configured. Set EMAIL_HOST and the SMTP '
                        'credentials in pricing-backend/.env, then restart Django.'
                    )
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        recipients = deepcopy(rate_request.agents or [])
        if not recipients:
            return Response(
                {'detail': 'Select at least one agent before sending an RFQ.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        successful_deliveries = 0
        now = timezone.now().isoformat()
        for agent in recipients:
            email = (agent.get('email') or '').strip()
            agent_id = agent.get('agent_id') or agent.get('id')
            linked_agent = Agent.objects.filter(pk=agent_id).first()
            if not linked_agent:
                agent.update({
                    'email_status': 'Failed', 'email_sent_at': None,
                    'email_error': 'The selected agent no longer exists.',
                })
                continue
            try:
                validate_email(email)
            except ValidationError:
                agent.update({
                    'email_status': 'Failed',
                    'email_sent_at': None,
                    'email_error': 'A valid recipient email address is required.',
                })
                continue

            raw_token = secrets.token_urlsafe(32)
            invitation, _ = RFQInvitation.objects.update_or_create(
                rate_request=rate_request,
                agent=linked_agent,
                defaults={
                    'token_hash': sha256(raw_token.encode()).hexdigest(),
                    'status': 'Sent',
                    'sent_at': timezone.now(),
                    'submitted_at': None,
                },
            )
            response_url = f'{settings.PUBLIC_FRONTEND_URL}/rfq-response/{raw_token}'
            message_body = (
                f'{body}\n\nSubmit your quotation securely here:\n{response_url}\n\n'
                f'This link is valid until {rate_request.response_deadline}.'
            )
            try:
                EmailMessage(subject=subject, body=message_body, to=[email]).send(
                    using='default'
                )
            except Exception as exc:
                agent.update({
                    'email_status': 'Failed',
                    'email_sent_at': None,
                    'email_error': str(exc),
                })
            else:
                successful_deliveries += 1
                agent.update({
                    'email_status': 'Sent',
                    'email_sent_at': now,
                    'email_error': '',
                    'response_status': agent.get('response_status') or 'Pending',
                })

        rate_request.email_subject = subject
        rate_request.email_body = body
        rate_request.agents = recipients
        rate_request.status = 'Sent' if successful_deliveries else 'Draft'
        rate_request.save(update_fields=[
            'email_subject', 'email_body', 'agents', 'status', 'updated_at',
        ])
        return Response(self.get_serializer(rate_request).data)


class AgentQuotationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AgentQuotation.objects.select_related(
        'agent', 'rate_request__enquiry__customer'
    ).all().order_by('-updated_at')
    serializer_class = AgentQuotationSerializer


def _find_invitation(token):
    cleaned = (token or '').strip().rstrip('.,;)>')
    return RFQInvitation.objects.select_related(
        'agent', 'rate_request__enquiry__customer'
    ).filter(token_hash=sha256(cleaned.encode()).hexdigest()).first()


def _invitation_error(invitation):
    if not invitation:
        return 'This quotation link is invalid.'
    rfq = invitation.rate_request
    if rfq.status in ('Closed', 'Cancelled'):
        return 'This RFQ is no longer accepting quotations.'
    if timezone.localdate() > rfq.response_deadline:
        invitation.status = 'Expired'
        invitation.save(update_fields=['status', 'updated_at'])
        return 'This quotation link has expired.'
    return None


def _normalise_charges(value):
    if not isinstance(value, list):
        raise ValueError('Charge sections must be lists.')
    cleaned, total = [], Decimal('0')
    for item in value:
        if not isinstance(item, dict) or not str(item.get('description', '')).strip():
            raise ValueError('Each charge needs a description.')
        try:
            amount = Decimal(str(item.get('amount', '')))
        except (InvalidOperation, TypeError):
            raise ValueError('Each charge amount must be a number.')
        if amount < 0:
            raise ValueError('Charge amounts cannot be negative.')
        total += amount
        cleaned.append({'description': str(item['description']).strip(), 'amount': str(amount)})
    return cleaned, total


@api_view(['GET', 'PUT'])
def public_rfq_response(request, token):
    invitation = _find_invitation(token)
    error = _invitation_error(invitation)
    if error:
        return Response({'detail': error}, status=status.HTTP_404_NOT_FOUND)

    rfq = invitation.rate_request
    if request.method == 'GET':
        quote = AgentQuotation.objects.filter(rate_request=rfq, agent=invitation.agent).first()
        return Response({
            'rfq': PublicRateRequestSerializer(rfq).data,
            'agent': {'name': invitation.agent.name, 'email': invitation.agent.email},
            'quotation': AgentQuotationSerializer(quote).data if quote else None,
        })

    valid_until = parse_date(str(request.data.get('validity_date', '')))
    if not valid_until:
        return Response({'detail': 'A valid rate validity date is required.'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        freight, total_freight = _normalise_charges(request.data.get('freight_charges', []))
        origin, total_origin = _normalise_charges(request.data.get('origin_charges', []))
        destination, total_destination = _normalise_charges(request.data.get('destination_charges', []))
        other, total_other = _normalise_charges(request.data.get('other_charges', []))
    except ValueError as exc:
        return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    total = total_freight + total_origin + total_destination + total_other
    if total <= 0:
        return Response({'detail': 'Enter at least one charge greater than zero.'}, status=status.HTTP_400_BAD_REQUEST)

    quote, _ = AgentQuotation.objects.update_or_create(
        rate_request=rfq, agent=invitation.agent,
        defaults={
            'quotation_date': timezone.localdate(), 'validity_date': valid_until,
            'currency': str(request.data.get('currency', 'USD'))[:10],
            'freight_charges': freight, 'origin_charges': origin,
            'destination_charges': destination, 'other_charges': other,
            'total_freight': total_freight, 'total_origin': total_origin,
            'total_destination': total_destination, 'total_other': total_other,
            'total_buying_rate': total, 'remarks': str(request.data.get('remarks', '')).strip(),
            'status': 'Pending Review',
        },
    )
    invitation.status = 'Submitted'
    invitation.submitted_at = timezone.now()
    invitation.save(update_fields=['status', 'submitted_at', 'updated_at'])
    agents = deepcopy(rfq.agents)
    for agent in agents:
        if str(agent.get('agent_id') or agent.get('id')) == str(invitation.agent_id):
            agent['response_status'] = 'Quoted'
            agent['responded_at'] = timezone.now().isoformat()
            agent['quoted_rate'] = str(total)
            agent['currency'] = quote.currency
    quoted_count = AgentQuotation.objects.filter(rate_request=rfq).count()
    rfq.agents = agents
    rfq.status = 'Responses Received' if quoted_count >= len(agents) else 'Partially Responded'
    rfq.save(update_fields=['agents', 'status', 'updated_at'])
    return Response({'quotation': AgentQuotationSerializer(quote).data})


@api_view(['GET'])
def home(request):
    return Response({
        "message": "FreightFlow Backend is running!",
        "status": "success"
    })
