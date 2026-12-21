from datetime import timedelta
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient
from .models import Agent, Customer, Enquiry, RFQInvitation, RateRequest


class AgentAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.payload = {
            'name': 'Pacific Freight Solutions Ltd.',
            'agent_type': 'Origin Agent',
            'company_registration_number': 'REG-12345',
            'tax_vat_number': 'VAT-999',
            'website': 'https://www.pacificfreight.example.com',
            'contact_person': 'David Chen',
            'email': 'pricing@pacificfreight.example.com',
            'phone': '+86 21 8765 4321',
            'alternate_phone': '',
            'country': 'China',
            'state': 'Shanghai',
            'city': 'Pudong',
            'postal_code': '200120',
            'address': 'Building 4, Logistics Park',
            'credit_limit': 50000.0,
            'credit_days': 30,
            'status': 'Active',
        }

    def test_agent_crud(self):
        # Create
        create_res = self.client.post('/api/agents/', self.payload, format='json')
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        agent_id = create_res.data['id']
        self.assertTrue(create_res.data['agent_code'].startswith('AGT-'))

        # List
        list_res = self.client.get('/api/agents/')
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_res.data), 1)

        # Partial Update (PATCH)
        patch_res = self.client.patch(
            f'/api/agents/{agent_id}/',
            {'name': 'Pacific Freight Updated', 'credit_days': 45},
            format='json',
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.data['name'], 'Pacific Freight Updated')
        self.assertEqual(patch_res.data['credit_days'], 45)

        # Delete
        delete_res = self.client.delete(f'/api/agents/{agent_id}/')
        self.assertEqual(delete_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Agent.objects.count(), 0)


class EnquiryAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.customer = Customer.objects.create(
            customer_code='CUST-2026-001',
            name='Acme Imports',
            customer_type='Shipper',
            contact_person='Jane Doe',
            email='jane@acme.example',
            phone='+1 555 0100',
            country='United States',
        )
        self.payload = {
            'customer': self.customer.id,
            'contact_person': 'Jane Doe',
            'enquiry_date': '2026-12-17',
            'shipment_mode': 'Sea',
            'shipment_type': 'FCL',
            'pol': 'Mumbai',
            'pod': 'Dubai',
            'commodity': 'Electronics',
            'containers': [{'containerType': "40'HC", 'quantity': '1'}],
        }

    def test_enquiry_crud(self):
        create_res = self.client.post('/api/enquiries/', self.payload, format='json')
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        enquiry_id = create_res.data['id']
        self.assertTrue(create_res.data['enquiry_no'].startswith('ENQ-'))
        self.assertEqual(create_res.data['customer_name'], 'Acme Imports')

        patch_res = self.client.patch(
            f'/api/enquiries/{enquiry_id}/', {'status': 'Quoted'}, format='json'
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.data['status'], 'Quoted')

        delete_res = self.client.delete(f'/api/enquiries/{enquiry_id}/')
        self.assertEqual(delete_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Enquiry.objects.count(), 0)


class RateRequestAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        customer = Customer.objects.create(
            customer_code='CUST-2026-002', name='Acme Imports',
            customer_type='Shipper', contact_person='Jane Doe',
            email='jane@acme.example', phone='+1 555 0100', country='United States',
        )
        self.enquiry = Enquiry.objects.create(
            enquiry_no='ENQ-2026-001', customer=customer,
            enquiry_date='2026-12-17', shipment_mode='Sea',
            pol='Mumbai', pod='Dubai', commodity='Electronics',
        )

    def test_rate_request_crud(self):
        payload = {
            'enquiry': self.enquiry.id,
            'request_date': '2026-12-17',
            'response_deadline': '2026-12-20',
            'agents': [{'agent_id': 1, 'agent_name': 'Pacific Freight'}],
            'status': 'Sent',
        }
        create_res = self.client.post('/api/rate-requests/', payload, format='json')
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        rfq_id = create_res.data['id']
        self.assertTrue(create_res.data['rfq_no'].startswith('RFQ-'))
        self.assertEqual(create_res.data['enquiry_no'], 'ENQ-2026-001')
        self.assertEqual(create_res.data['customer_name'], 'Acme Imports')

        patch_res = self.client.patch(
            f'/api/rate-requests/{rfq_id}/', {'status': 'Closed'}, format='json'
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.data['status'], 'Closed')
        self.assertEqual(RateRequest.objects.count(), 1)

    @override_settings(MAILERS={
        'default': {'BACKEND': 'django.core.mail.backends.locmem.EmailBackend'}
    })
    def test_send_rate_request_records_per_recipient_results(self):
        agent = Agent.objects.create(
            agent_code='AGT-2026-001',
            name='Pacific Freight',
            agent_type='Origin Agent',
            contact_person='David Chen',
            email='rates@example.com',
            phone='+86 21 8765 4321',
            country='China',
        )
        rate_request = RateRequest.objects.create(
            enquiry=self.enquiry,
            request_date='2026-12-17',
            response_deadline='2026-12-20',
            agents=[
                {'agent_id': agent.id, 'email': 'rates@example.com'},
                {'agent_id': 9999, 'email': 'not-an-email'},
            ],
        )

        response = self.client.post(
            f'/api/rate-requests/{rate_request.id}/send/',
            {'email_subject': 'RFQ', 'email_body': 'Please quote.'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'Sent')
        self.assertEqual(response.data['email_subject'], 'RFQ')
        self.assertEqual(response.data['agents'][0]['email_status'], 'Sent')
        self.assertEqual(response.data['agents'][1]['email_status'], 'Failed')


class PublicRfqResponseAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        customer = Customer.objects.create(
            customer_code='CUST-2026-003',
            name='Global Trade',
            customer_type='Shipper',
            contact_person='Alice',
            email='alice@global.example',
            phone='+1 555 0101',
            country='United States',
        )
        self.agent = Agent.objects.create(
            agent_code='AGT-2026-002',
            name='Maersk Line',
            agent_type='Origin Agent',
            contact_person='Bob',
            email='bob@maersk.example',
            phone='+1 555 0202',
            country='Denmark',
        )
        enquiry = Enquiry.objects.create(
            enquiry_no='ENQ-2026-003',
            customer=customer,
            enquiry_date=timezone.localdate(),
            shipment_mode='Air',
            pol='Mumbai',
            pod='Singapore',
            commodity='Textiles',
        )
        self.rfq = RateRequest.objects.create(
            rfq_no='RFQ-2026-010',
            enquiry=enquiry,
            request_date=timezone.localdate(),
            response_deadline=timezone.localdate() + timedelta(days=2),
            agents=[{'agent_id': self.agent.id, 'email': self.agent.email}],
            status='Sent',
        )
        from hashlib import sha256
        self.raw_token = 'test_token_123'
        self.invitation = RFQInvitation.objects.create(
            rate_request=self.rfq,
            agent=self.agent,
            token_hash=sha256(self.raw_token.encode()).hexdigest(),
            status='Sent',
        )

    def test_public_rfq_response_get_and_put(self):
        get_res = self.client.get(f'/api/public/rfq-response/{self.raw_token}/')
        self.assertEqual(get_res.status_code, status.HTTP_200_OK)
        self.assertEqual(get_res.data['rfq']['rfq_no'], 'RFQ-2026-010')
        self.assertNotIn('agents', get_res.data['rfq'])
        self.assertEqual(get_res.data['agent']['name'], 'Maersk Line')

        put_res = self.client.put(
            f'/api/public/rfq-response/{self.raw_token}/',
            {
                'currency': 'USD',
                'validity_date': str(timezone.localdate() + timedelta(days=10)),
                'freight_charges': [{'description': 'Air Freight', 'amount': '500'}],
                'origin_charges': [],
                'destination_charges': [],
                'other_charges': [],
                'remarks': 'Valid 10 days',
            },
            format='json',
        )
        self.assertEqual(put_res.status_code, status.HTTP_200_OK)
        self.assertEqual(put_res.data['quotation']['total_buying_rate'], '500.00')
        self.invitation.refresh_from_db()
        self.assertEqual(self.invitation.status, 'Submitted')

    def test_invalid_token_returns_404(self):
        res = self.client.get('/api/public/rfq-response/nonexistent-token/')
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
