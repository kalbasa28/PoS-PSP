import uuid
import json
from django.test import TestCase, Client
from apps.employees.models import Employee
from .models import BusinessInfo
from apps.authentication.jwt_utils import generate_jwt_token


class BusinessInfoTests(TestCase):
    def setUp(self):
        self.client = Client()
        
        self.owner_id = uuid.uuid4()
        self.business1 = BusinessInfo.objects.create(
            id=uuid.uuid4(),
            name='Test Business 1',
            address='123 Test St',
            email='test1@business.com',
            company_code='ABC123',
            phone_number='1234567890',
            postal_code='12345',
            country='Lithuania',
            owner_id=self.owner_id
        )
        
        self.business2 = BusinessInfo.objects.create(
            id=uuid.uuid4(),
            name='Test Business 2',
            address='456 Demo Ave',
            email='test2@business.com',
            company_code='DEF456',
            phone_number='0987654321',
            postal_code='54321',
            country='Latvia',
            owner_id=uuid.uuid4()
        )
        
        self.employee = Employee.objects.create(
            id=uuid.uuid4(),
            business_id=self.business1.id,
            username='testemployee',
            first_name='Test',
            last_name='Employee',
            email='employee@test.com',
            phone_number='1234567890',
            employed_from='2024-01-01',
            role='employee'
        )
        self.employee.set_password('testpass123')
        self.employee.save()
        
        self.owner = Employee.objects.create(
            id=self.owner_id,
            business_id=self.business1.id,
            username='testowner',
            first_name='Test',
            last_name='Owner',
            email='owner@test.com',
            phone_number='1234567891',
            employed_from='2024-01-01',
            role='owner'
        )
        self.owner.set_password('testpass123')
        self.owner.save()
        
        self.superadmin = Employee.objects.create(
            id=uuid.uuid4(),
            business_id=uuid.uuid4(),
            username='superadmin',
            first_name='Super',
            last_name='Admin',
            email='admin@test.com',
            phone_number='1234567892',
            employed_from='2024-01-01',
            role='superadmin'
        )
        self.superadmin.set_password('testpass123')
        self.superadmin.save()
        
        self.employee_token = generate_jwt_token(self.employee)
        self.owner_token = generate_jwt_token(self.owner)
        self.superadmin_token = generate_jwt_token(self.superadmin)
    
    def test_create_business_success(self):
        new_owner_id = uuid.uuid4()
        
        response = self.client.post('/businesses/', 
            data=json.dumps({
                'name': 'New Business',
                'address': '789 New St',
                'email': 'new@business.com',
                'companyCode': 'NEW789',
                'phoneNumber': '1112223333',
                'postalCode': '99999',
                'country': 'Estonia',
                'ownerId': str(new_owner_id)
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.superadmin_token}'
        )
        
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data['name'], 'New Business')
        self.assertEqual(data['companyCode'], 'NEW789')
        self.assertEqual(data['country'], 'Estonia')
        self.assertEqual(data['ownerId'], str(new_owner_id))
    
    def test_create_business_with_optional_fields(self):
        new_owner_id = uuid.uuid4()
        
        response = self.client.post('/businesses/', 
            data=json.dumps({
                'name': 'New Business',
                'address': '789 New St',
                'email': 'new@business.com',
                'companyCode': 'NEW789',
                'phoneNumber': '1112223333',
                'postalCode': '99999',
                'country': 'Estonia',
                'ownerId': str(new_owner_id),
                'website': 'https://newbusiness.com',
                'vatCode': 'VAT123'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.superadmin_token}'
        )
        
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data['website'], 'https://newbusiness.com')
        self.assertEqual(data['vatCode'], 'VAT123')
    
    def test_create_business_unauthorized_owner(self):
        new_owner_id = uuid.uuid4()
        
        response = self.client.post('/businesses/', 
            data=json.dumps({
                'name': 'New Business',
                'address': '789 New St',
                'email': 'new@business.com',
                'companyCode': 'NEW789',
                'phoneNumber': '1112223333',
                'postalCode': '99999',
                'country': 'Estonia',
                'ownerId': str(new_owner_id)
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.owner_token}'
        )
        
        self.assertEqual(response.status_code, 403)
    
    def test_create_business_unauthorized_employee(self):
        new_owner_id = uuid.uuid4()
        
        response = self.client.post('/businesses/', 
            data=json.dumps({
                'name': 'New Business',
                'address': '789 New St',
                'email': 'new@business.com',
                'companyCode': 'NEW789',
                'phoneNumber': '1112223333',
                'postalCode': '99999',
                'country': 'Estonia',
                'ownerId': str(new_owner_id)
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 403)
    
    def test_create_business_no_auth(self):
        new_owner_id = uuid.uuid4()
        
        response = self.client.post('/businesses/', 
            data=json.dumps({
                'name': 'New Business',
                'address': '789 New St',
                'email': 'new@business.com',
                'companyCode': 'NEW789',
                'phoneNumber': '1112223333',
                'postalCode': '99999',
                'country': 'Estonia',
                'ownerId': str(new_owner_id)
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 401)
    
    def test_create_business_missing_fields(self):
        response = self.client.post('/businesses/', 
            data=json.dumps({
                'name': 'New Business',
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.superadmin_token}'
        )
        
        self.assertEqual(response.status_code, 400)
    
    def test_list_businesses(self):
        response = self.client.get('/businesses/',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('meta', data)
        self.assertIn('items', data)
        self.assertEqual(data['meta']['total'], 2)
        self.assertEqual(len(data['items']), 2)
    
    def test_list_businesses_filter_by_country(self):
        response = self.client.get('/businesses/?country=Lithuania',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['meta']['total'], 1)
        self.assertEqual(data['items'][0]['country'], 'Lithuania')
    
    def test_list_businesses_filter_by_name(self):
        response = self.client.get('/businesses/?name=Business 1',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['meta']['total'], 1)
        self.assertIn('Business 1', data['items'][0]['name'])
    
    def test_list_businesses_sort_by_name_asc(self):
        response = self.client.get('/businesses/?sortBy=name&sortOrder=asc',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['items'][0]['name'], 'Test Business 1')
        self.assertEqual(data['items'][1]['name'], 'Test Business 2')
    
    def test_list_businesses_sort_by_name_desc(self):
        response = self.client.get('/businesses/?sortBy=name&sortOrder=desc',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['items'][0]['name'], 'Test Business 2')
        self.assertEqual(data['items'][1]['name'], 'Test Business 1')
    
    def test_list_businesses_sort_by_country(self):
        response = self.client.get('/businesses/?sortBy=country&sortOrder=asc',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['items'][0]['country'], 'Latvia')
        self.assertEqual(data['items'][1]['country'], 'Lithuania')
    
    def test_list_businesses_pagination(self):
        response = self.client.get('/businesses/?limit=1&offset=0',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['meta']['limit'], 1)
        self.assertEqual(data['meta']['offset'], 0)
        self.assertEqual(data['meta']['returned'], 1)
        self.assertEqual(data['meta']['total'], 2)
    
    def test_list_businesses_pagination_offset(self):
        response = self.client.get('/businesses/?limit=1&offset=1',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['meta']['returned'], 1)
        self.assertEqual(data['meta']['offset'], 1)
    
    def test_list_businesses_invalid_limit(self):
        response = self.client.get('/businesses/?limit=101',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 400)
    
    def test_list_businesses_invalid_offset(self):
        response = self.client.get('/businesses/?offset=-1',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 400)
    
    def test_list_businesses_no_auth(self):
        response = self.client.get('/businesses/')
        
        self.assertEqual(response.status_code, 401)
    
    def test_get_business(self):
        response = self.client.get(f'/businesses/{self.business1.id}/',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['name'], 'Test Business 1')
        self.assertEqual(data['companyCode'], 'ABC123')
    
    def test_get_business_not_found(self):
        response = self.client.get(f'/businesses/{uuid.uuid4()}/',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 404)
    
    def test_get_business_no_auth(self):
        response = self.client.get(f'/businesses/{self.business1.id}/')
        
        self.assertEqual(response.status_code, 401)
    
    def test_update_business_as_owner(self):
        response = self.client.patch(f'/businesses/{self.business1.id}/',
            data=json.dumps({
                'name': 'Updated Business Name',
                'website': 'https://updated.com'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.owner_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['name'], 'Updated Business Name')
        self.assertEqual(data['website'], 'https://updated.com')
    
    def test_update_business_as_superadmin(self):
        response = self.client.patch(f'/businesses/{self.business1.id}/',
            data=json.dumps({
                'vatCode': 'NEWVAT123'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.superadmin_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['vatCode'], 'NEWVAT123')
    
    def test_update_business_unauthorized_employee(self):
        response = self.client.patch(f'/businesses/{self.business1.id}/',
            data=json.dumps({
                'name': 'Unauthorized Update'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 403)
    
    def test_update_business_no_auth(self):
        response = self.client.patch(f'/businesses/{self.business1.id}/',
            data=json.dumps({
                'name': 'Unauthorized Update'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 401)
    
    def test_update_business_not_found(self):
        response = self.client.patch(f'/businesses/{uuid.uuid4()}/',
            data=json.dumps({
                'name': 'Updated Name'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.superadmin_token}'
        )
        
        self.assertEqual(response.status_code, 404)
    
    def test_update_business_partial_update(self):
        response = self.client.patch(f'/businesses/{self.business1.id}/',
            data=json.dumps({
                'email': 'newemail@business.com'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.owner_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['email'], 'newemail@business.com')
        self.assertEqual(data['name'], 'Test Business 1')

