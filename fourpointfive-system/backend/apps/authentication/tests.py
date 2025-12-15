from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from apps.employees.models import Employee
from apps.businesses.models import BusinessInfo
from apps.authentication.jwt_utils import generate_jwt_token, decode_jwt_token
from datetime import date
import uuid

class AuthenticationTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        
        self.business = BusinessInfo.objects.create(
            name="Test Business",
            address="123 Test Street",
            phone_number="+1234567890",
            email="test@business.com",
            company_code="TEST123",
            postal_code="12345",
            country="Test Country",
            owner_id=uuid.uuid4()
        )
        
        self.employee = Employee.objects.create(
            business_id=self.business.id,
            username="testuser",
            first_name="Test",
            last_name="User",
            email="testuser@test.com",
            phone_number="+1234567890",
            employed_from=date.today(),
            role="manager"
        )
        self.employee.set_password("testpass123")
        self.employee.save()
        
        self.login_url = '/auth/login/'
        self.logout_url = '/auth/logout/'
        self.me_url = '/auth/me/'
    
    def test_login_success(self):
        """Test successful login"""
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post(self.login_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)
        self.assertIn('employee', response.data)
        self.assertEqual(response.data['employee']['username'], 'testuser')
        self.assertEqual(response.data['employee']['role'], 'manager')
    
    def test_login_invalid_username(self):
        """Test login with invalid username"""
        data = {
            'username': 'wronguser',
            'password': 'testpass123'
        }
        response = self.client.post(self.login_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('detail', response.data)
    
    def test_login_invalid_password(self):
        """Test login with invalid password"""
        data = {
            'username': 'testuser',
            'password': 'wrongpassword'
        }
        response = self.client.post(self.login_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('detail', response.data)
    
    def test_login_missing_fields(self):
        """Test login with missing fields"""
        # Missing password
        data = {'username': 'testuser'}
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        # Missing username
        data = {'password': 'testpass123'}
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_get_current_employee_success(self):
        """Test getting current employee with valid token"""
        token = generate_jwt_token(self.employee)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get(self.me_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'testuser')
        self.assertEqual(response.data['role'], 'manager')
    
    def test_get_current_employee_no_token(self):
        """Test getting current employee without token"""
        response = self.client.get(self.me_url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_get_current_employee_invalid_token(self):
        """Test getting current employee with invalid token"""
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid.token.here')
        
        response = self.client.get(self.me_url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_logout_success(self):
        token = generate_jwt_token(self.employee)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.post(self.logout_url)
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
    
    def test_logout_invalidates_token(self):
        token = generate_jwt_token(self.employee)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        response = self.client.post(self.logout_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_logout_invalidates_all_tokens(self):
        token1 = generate_jwt_token(self.employee)
        token2 = generate_jwt_token(self.employee)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token1}')
        response = self.client.post(self.logout_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token2}')
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_logout_no_token(self):
        response = self.client.post(self.logout_url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_jwt_token_generation_and_decoding(self):
        token = generate_jwt_token(self.employee)
        self.assertIsNotNone(token)
        
        payload = decode_jwt_token(token)
        self.assertIsNotNone(payload)
        self.assertEqual(payload['username'], 'testuser')
        self.assertEqual(payload['role'], 'manager')
        self.assertEqual(payload['employee_id'], str(self.employee.id))
        self.assertEqual(payload['business_id'], str(self.business.id))
        self.assertEqual(payload['token_version'], 0)
    
    def test_jwt_token_invalid(self):
        payload = decode_jwt_token('invalid.token.here')
        self.assertIsNone(payload)

