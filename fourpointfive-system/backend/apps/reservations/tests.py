import uuid
import json
from datetime import datetime, timedelta
from django.test import TestCase, Client
from django.utils import timezone
from apps.employees.models import Employee
from apps.businesses.models import BusinessInfo
from apps.discounts.models import Discount
from .models import Reservation
from apps.authentication.jwt_utils import generate_jwt_token


class ReservationTests(TestCase):
    def setUp(self):
        self.client = Client()
        
        self.owner_id = uuid.uuid4()
        self.business = BusinessInfo.objects.create(
            id=uuid.uuid4(),
            name='Test Business',
            address='123 Test St',
            email='test@business.com',
            company_code='ABC123',
            phone_number='1234567890',
            postal_code='12345',
            country='Test Country',
            owner_id=self.owner_id
        )
        
        self.employee = Employee.objects.create(
            id=uuid.uuid4(),
            business_id=self.business.id,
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
        
        self.manager = Employee.objects.create(
            id=uuid.uuid4(),
            business_id=self.business.id,
            username='testmanager',
            first_name='Test',
            last_name='Manager',
            email='manager@test.com',
            phone_number='1234567891',
            employed_from='2024-01-01',
            role='manager'
        )
        self.manager.set_password('testpass123')
        self.manager.save()
        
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
        
        self.discount = Discount.objects.create(
            id=uuid.uuid4(),
            business_id=self.business.id,
            name='Test Discount',
            percentage=10,
            discount_code='TEST10',
            scope='order'
        )
        
        self.employee_token = generate_jwt_token(self.employee)
        self.manager_token = generate_jwt_token(self.manager)
        self.superadmin_token = generate_jwt_token(self.superadmin)
    
    def test_create_reservation_success(self):
        booked_for = (timezone.now() + timedelta(days=1)).isoformat()
        
        response = self.client.post('/reservations/', 
            data=json.dumps({
                'business_id': str(self.business.id),
                'service': 'Haircut',
                'customerName': 'John Doe',
                'customerEmail': 'john@example.com',
                'customerPhoneNum': '5551234567',
                'bookedFor': booked_for,
                'employeeId': str(self.employee.id),
                'servicePrice': '50.00',
                'sendSms': False
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data['service'], 'Haircut')
        self.assertEqual(data['customerName'], 'John Doe')
        self.assertEqual(data['status'], 'Pending')
        self.assertEqual(data['smsVerified'], 'VerificationPending')
    
    def test_create_reservation_with_discount(self):
        booked_for = (timezone.now() + timedelta(days=1)).isoformat()
        
        response = self.client.post('/reservations/', 
            data=json.dumps({
                'business_id': str(self.business.id),
                'service': 'Haircut',
                'customerName': 'John Doe',
                'customerPhoneNum': '5551234567',
                'bookedFor': booked_for,
                'employeeId': str(self.employee.id),
                'discountCode': 'TEST10',
                'sendSms': False
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIsNotNone(data['discount'])
        self.assertEqual(data['discount']['discountCode'], 'TEST10')
    
    def test_create_reservation_unauthorized(self):
        booked_for = (timezone.now() + timedelta(days=1)).isoformat()
        
        response = self.client.post('/reservations/', 
            data=json.dumps({
                'business_id': str(self.business.id),
                'service': 'Haircut',
                'customerName': 'John Doe',
                'customerPhoneNum': '5551234567',
                'bookedFor': booked_for,
                'employeeId': str(self.employee.id),
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 401)
    
    def test_create_reservation_invalid_employee(self):
        booked_for = (timezone.now() + timedelta(days=1)).isoformat()
        
        response = self.client.post('/reservations/', 
            data=json.dumps({
                'business_id': str(self.business.id),
                'service': 'Haircut',
                'customerName': 'John Doe',
                'customerPhoneNum': '5551234567',
                'bookedFor': booked_for,
                'employeeId': str(uuid.uuid4()),
                'sendSms': False
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('Employee not found', str(response.json()))
    
    def test_create_reservation_wrong_business(self):
        other_business_id = uuid.uuid4()
        booked_for = (timezone.now() + timedelta(days=1)).isoformat()
        
        response = self.client.post('/reservations/', 
            data=json.dumps({
                'business_id': str(other_business_id),
                'service': 'Haircut',
                'customerName': 'John Doe',
                'customerPhoneNum': '5551234567',
                'bookedFor': booked_for,
                'employeeId': str(self.employee.id),
                'sendSms': False
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 403)
    
    def test_list_reservations(self):
        reservation = Reservation.objects.create(
            business_id=self.business.id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Haircut',
            customer_name='John Doe',
            customer_email='john@example.com',
            customer_phone_num='5551234567',
            service_price=50.00
        )
        
        response = self.client.get('/reservations/',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('meta', data)
        self.assertIn('items', data)
        self.assertEqual(data['meta']['total'], 1)
        self.assertEqual(len(data['items']), 1)
        self.assertEqual(data['items'][0]['service'], 'Haircut')
    
    def test_list_reservations_filtered_by_business(self):
        reservation1 = Reservation.objects.create(
            business_id=self.business.id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Haircut',
            customer_name='John Doe',
            customer_email='john@example.com',
            customer_phone_num='5551234567',
        )
        
        other_business_id = uuid.uuid4()
        reservation2 = Reservation.objects.create(
            business_id=other_business_id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Massage',
            customer_name='Jane Doe',
            customer_email='jane@example.com',
            customer_phone_num='5551234568',
        )
        
        response = self.client.get('/reservations/',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['meta']['total'], 1)
        self.assertEqual(data['items'][0]['service'], 'Haircut')
    
    def test_list_reservations_superadmin_sees_all(self):
        reservation1 = Reservation.objects.create(
            business_id=self.business.id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Haircut',
            customer_name='John Doe',
            customer_email='john@example.com',
            customer_phone_num='5551234567',
        )
        
        other_business_id = uuid.uuid4()
        reservation2 = Reservation.objects.create(
            business_id=other_business_id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Massage',
            customer_name='Jane Doe',
            customer_email='jane@example.com',
            customer_phone_num='5551234568',
        )
        
        response = self.client.get('/reservations/',
            HTTP_AUTHORIZATION=f'Bearer {self.superadmin_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['meta']['total'], 2)
    
    def test_list_reservations_with_filters(self):
        reservation1 = Reservation.objects.create(
            business_id=self.business.id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Haircut',
            customer_name='John Doe',
            customer_email='john@example.com',
            customer_phone_num='5551234567',
            status='Pending'
        )
        
        reservation2 = Reservation.objects.create(
            business_id=self.business.id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=2),
            service='Massage',
            customer_name='Jane Doe',
            customer_email='jane@example.com',
            customer_phone_num='5551234568',
            status='Confirmed'
        )
        
        response = self.client.get('/reservations/?status=Pending',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['meta']['total'], 1)
        self.assertEqual(data['items'][0]['status'], 'Pending')
    
    def test_list_reservations_pagination(self):
        for i in range(25):
            Reservation.objects.create(
                business_id=self.business.id,
                employee=self.employee,
                booked_for=timezone.now() + timedelta(days=i+1),
                service=f'Service {i}',
                customer_name=f'Customer {i}',
                customer_email=f'customer{i}@example.com',
                customer_phone_num=f'555123456{i}',
            )
        
        response = self.client.get('/reservations/?limit=10&offset=0',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['meta']['total'], 25)
        self.assertEqual(data['meta']['returned'], 10)
        self.assertEqual(len(data['items']), 10)
    
    def test_get_reservation_detail(self):
        reservation = Reservation.objects.create(
            business_id=self.business.id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Haircut',
            customer_name='John Doe',
            customer_email='john@example.com',
            customer_phone_num='5551234567',
            service_price=50.00
        )
        
        response = self.client.get(f'/reservations/{reservation.id}/',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['service'], 'Haircut')
        self.assertEqual(data['customerName'], 'John Doe')
    
    def test_get_reservation_not_found(self):
        response = self.client.get(f'/reservations/{uuid.uuid4()}/',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 404)
    
    def test_update_reservation(self):
        reservation = Reservation.objects.create(
            business_id=self.business.id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Haircut',
            customer_name='John Doe',
            customer_email='john@example.com',
            customer_phone_num='5551234567',
            service_price=50.00
        )
        
        new_booked_for = (timezone.now() + timedelta(days=2)).isoformat()
        
        response = self.client.patch(f'/reservations/{reservation.id}/',
            data=json.dumps({
                'service': 'Haircut and Styling',
                'servicePrice': '75.00',
                'bookedFor': new_booked_for,
                'sendSms': False
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['service'], 'Haircut and Styling')
        self.assertEqual(data['servicePrice'], '75.00')
    
    def test_update_reservation_change_employee(self):
        reservation = Reservation.objects.create(
            business_id=self.business.id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Haircut',
            customer_name='John Doe',
            customer_email='john@example.com',
            customer_phone_num='5551234567',
        )
        
        response = self.client.patch(f'/reservations/{reservation.id}/',
            data=json.dumps({
                'employeeId': str(self.manager.id),
                'sendSms': False
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['employee']['id'], str(self.manager.id))
    
    def test_delete_reservation(self):
        reservation = Reservation.objects.create(
            business_id=self.business.id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Haircut',
            customer_name='John Doe',
            customer_email='john@example.com',
            customer_phone_num='5551234567',
        )
        
        response = self.client.delete(f'/reservations/{reservation.id}/',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['status'], 'Cancelled')
        
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, 'Cancelled')
    
    def test_complete_reservation(self):
        reservation = Reservation.objects.create(
            business_id=self.business.id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Haircut',
            customer_name='John Doe',
            customer_email='john@example.com',
            customer_phone_num='5551234567',
        )
        
        response = self.client.post(f'/reservations/{reservation.id}/complete/',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['status'], 'Completed')
        
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, 'Completed')
    
    def test_mark_no_show(self):
        reservation = Reservation.objects.create(
            business_id=self.business.id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Haircut',
            customer_name='John Doe',
            customer_email='john@example.com',
            customer_phone_num='5551234567',
        )
        
        response = self.client.post(f'/reservations/{reservation.id}/no-show/',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['status'], 'NoShow')
        
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, 'NoShow')
    
    def test_cannot_access_other_business_reservation(self):
        other_business_id = uuid.uuid4()
        reservation = Reservation.objects.create(
            business_id=other_business_id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Haircut',
            customer_name='John Doe',
            customer_email='john@example.com',
            customer_phone_num='5551234567',
        )
        
        response = self.client.get(f'/reservations/{reservation.id}/',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 403)
    
    def test_superadmin_can_access_any_reservation(self):
        reservation = Reservation.objects.create(
            business_id=self.business.id,
            employee=self.employee,
            booked_for=timezone.now() + timedelta(days=1),
            service='Haircut',
            customer_name='John Doe',
            customer_email='john@example.com',
            customer_phone_num='5551234567',
        )
        
        response = self.client.get(f'/reservations/{reservation.id}/',
            HTTP_AUTHORIZATION=f'Bearer {self.superadmin_token}'
        )
        
        self.assertEqual(response.status_code, 200)
