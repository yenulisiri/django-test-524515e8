from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate the client

    def test_get_endpoint(self):
        Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_post_endpoint_valid_data(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.get().result, 15.0)

    def test_post_endpoint_invalid_data(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_get_detail_endpoint_exists(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation-detail', args=[calculation.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.0)

    def test_get_detail_endpoint_not_exists(self):
        url = reverse('calculation-detail', args=[999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_endpoint_valid_data(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation-detail', args=[calculation.pk])
        data = {'num1': 20.0, 'num2': 5.0, 'operation': 'multiply'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        calculation.refresh_from_db()
        self.assertEqual(calculation.result, 100.0)
        self.assertEqual(calculation.num1, 20.0)
        self.assertEqual(calculation.num2, 5.0)
        self.assertEqual(calculation.operation, 'multiply')

    def test_put_endpoint_invalid_data(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation-detail', args=[calculation.pk])
        data = {'num1': 20.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        calculation.refresh_from_db()
        self.assertEqual(calculation.result, 15.0)

    def test_delete_endpoint(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation-detail', args=[calculation.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)