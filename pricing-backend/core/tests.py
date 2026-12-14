from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from .models import Agent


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
