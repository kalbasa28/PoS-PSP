import uuid
import json
from decimal import Decimal
from datetime import datetime, timedelta
from django.test import TestCase, Client
from django.utils import timezone
from apps.employees.models import Employee
from apps.businesses.models import BusinessInfo
from apps.discounts.models import Discount
from apps.taxes.models import Tax, ServiceChargeConfig
from apps.inventory.models import ItemInventory, ItemVariation
from .models import Order, OrderItem
from apps.payments.models import Payment
from apps.authentication.jwt_utils import generate_jwt_token


class OrderTests(TestCase):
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
        
        self.order_discount = Discount.objects.create(
            id=uuid.uuid4(),
            business_id=self.business.id,
            name='Order Discount',
            percentage=10,
            discount_code='ORDER10',
            scope='order'
        )
        
        self.item_discount = Discount.objects.create(
            id=uuid.uuid4(),
            business_id=self.business.id,
            name='Item Discount',
            percentage=15,
            discount_code='ITEM15',
            scope='item'
        )
        
        self.tax = Tax.objects.create(
            id=uuid.uuid4(),
            business_id=self.business.id,
            name='VAT',
            rate=Decimal('21.00'),
            effective_from='2024-01-01'
        )
        
        self.service_charge = ServiceChargeConfig.objects.create(
            id=uuid.uuid4(),
            business_id=self.business.id,
            name='Service Charge',
            percentage=Decimal('10.00'),
            effective_from='2024-01-01',
            is_active=True
        )
        
        self.inventory = ItemInventory.objects.create(
            id=uuid.uuid4(),
            product_name='Test Product',
            unit_price=Decimal('10.00'),
            quantity_reserved=0,
            quantity_usable=100,
            unit='pcs'
        )
        
        self.variation = ItemVariation.objects.create(
            id=uuid.uuid4(),
            variation='Large',
            priceDelta=Decimal('5.00')
        )
        
        self.employee_token = generate_jwt_token(self.employee)
        self.manager_token = generate_jwt_token(self.manager)
        self.superadmin_token = generate_jwt_token(self.superadmin)
    
    def test_create_order_success(self):
        response = self.client.post('/orders/', 
            data=json.dumps({
                'business_id': str(self.business.id),
                'table': 5,
                'location': 'Main Hall'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data['status'], 'Unpaid')
        self.assertEqual(data['table'], 5)
        self.assertEqual(data['location'], 'Main Hall')
        self.assertFalse(data['order_closed'])
    
    def test_create_order_with_discount(self):
        response = self.client.post('/orders/', 
            data=json.dumps({
                'business_id': str(self.business.id),
                'discountCode': 'ORDER10'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIsNotNone(data['discount'])
    
    def test_create_order_invalid_discount(self):
        response = self.client.post('/orders/', 
            data=json.dumps({
                'business_id': str(self.business.id),
                'discountCode': 'INVALID'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 400)
    
    def test_create_order_unauthorized(self):
        response = self.client.post('/orders/', 
            data=json.dumps({
                'business_id': str(self.business.id)
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 401)
    
    def test_list_orders(self):
        Order.objects.create(
            business_id=self.business.id,
            status='Unpaid',
            subtotal=Decimal('100.00'),
            total_due=Decimal('100.00'),
            order_closed=False
        )
        
        response = self.client.get('/orders/', 
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('meta', data)
        self.assertIn('items', data)
        self.assertGreater(len(data['items']), 0)
    
    def test_list_orders_with_filters(self):
        Order.objects.create(
            business_id=self.business.id,
            status='Unpaid',
            table=5,
            subtotal=Decimal('100.00'),
            total_due=Decimal('100.00'),
            order_closed=False
        )
        
        response = self.client.get('/orders/?status=Unpaid&table=5', 
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data['items']), 1)
    
    def test_get_order(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Unpaid',
            subtotal=Decimal('100.00'),
            total_due=Decimal('100.00'),
            order_closed=False
        )
        
        response = self.client.get(f'/orders/{order.id}/', 
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(str(data['id']), str(order.id))
    
    def test_update_order(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Unpaid',
            subtotal=Decimal('100.00'),
            total_due=Decimal('100.00'),
            order_closed=False
        )
        
        response = self.client.patch(f'/orders/{order.id}/', 
            data=json.dumps({
                'table': 10,
                'tips': '5.00'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['table'], 10)
    
    def test_update_closed_order_fails(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Paid',
            subtotal=Decimal('100.00'),
            total_due=Decimal('100.00'),
            order_closed=True
        )
        
        response = self.client.patch(f'/orders/{order.id}/', 
            data=json.dumps({
                'table': 10
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 409)
    
    def test_cancel_order(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Unpaid',
            subtotal=Decimal('100.00'),
            total_due=Decimal('100.00'),
            order_closed=False
        )
        
        response = self.client.delete(f'/orders/{order.id}/', 
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['status'], 'Cancelled')
        self.assertTrue(data['order_closed'])
    
    def test_add_order_item(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Unpaid',
            subtotal=Decimal('0.00'),
            total_due=Decimal('0.00'),
            order_closed=False
        )
        
        response = self.client.post(f'/orders/{order.id}/items/', 
            data=json.dumps({
                'inventoryId': str(self.inventory.id),
                'productName': 'Test Product',
                'unitPrice': '25.00',
                'quantity': 2
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data['product_name'], 'Test Product')
        self.assertEqual(data['quantity'], 2)
    
    def test_add_order_item_with_discount(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Unpaid',
            subtotal=Decimal('0.00'),
            total_due=Decimal('0.00'),
            order_closed=False
        )
        
        response = self.client.post(f'/orders/{order.id}/items/', 
            data=json.dumps({
                'productName': 'Test Product',
                'unitPrice': '25.00',
                'quantity': 2,
                'discountCode': 'ITEM15'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIsNotNone(data['discount'])
    
    def test_update_order_item(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Unpaid',
            subtotal=Decimal('0.00'),
            total_due=Decimal('0.00'),
            order_closed=False
        )
        
        item = OrderItem.objects.create(
            order=order,
            inventory=self.inventory,
            product_name='Test Product',
            unit_price=Decimal('25.00'),
            quantity=2,
            tax_total=Decimal('0.00'),
            line_total=Decimal('50.00'),
            version=1
        )
        
        response = self.client.patch(f'/orders/{order.id}/items/{item.id}/', 
            data=json.dumps({
                'quantity': 5
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['quantity'], 5)
    
    def test_delete_order_item(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Unpaid',
            subtotal=Decimal('0.00'),
            total_due=Decimal('0.00'),
            order_closed=False
        )
        
        item = OrderItem.objects.create(
            order=order,
            inventory=self.inventory,
            product_name='Test Product',
            unit_price=Decimal('25.00'),
            quantity=2,
            tax_total=Decimal('0.00'),
            line_total=Decimal('50.00'),
            version=1
        )
        
        response = self.client.delete(f'/orders/{order.id}/items/{item.id}/', 
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 204)
    
    def test_create_payment(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Unpaid',
            subtotal=Decimal('100.00'),
            total_due=Decimal('100.00'),
            total_paid=Decimal('0.00'),
            order_closed=False
        )
        
        response = self.client.post(f'/orders/{order.id}/payments/', 
            data=json.dumps({
                'amount': '100.00',
                'paymentMethod': 'Cash',
                'currency': 'EUR'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['amount'], '100.00')
        self.assertEqual(data['status'], 'captured')
        
        order.refresh_from_db()
        self.assertEqual(order.status, 'Paid')
        self.assertTrue(order.order_closed)
    
    def test_create_partial_payment(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Unpaid',
            subtotal=Decimal('100.00'),
            total_due=Decimal('100.00'),
            total_paid=Decimal('0.00'),
            order_closed=False
        )
        
        response = self.client.post(f'/orders/{order.id}/payments/', 
            data=json.dumps({
                'amount': '50.00',
                'paymentMethod': 'Cash',
                'currency': 'EUR'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        
        order.refresh_from_db()
        self.assertEqual(order.status, 'Unpaid')
        self.assertFalse(order.order_closed)
        self.assertEqual(order.total_paid, Decimal('50.00'))
    
    def test_refund_payment(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Paid',
            subtotal=Decimal('100.00'),
            total_due=Decimal('100.00'),
            total_paid=Decimal('100.00'),
            order_closed=True
        )
        
        payment = Payment.objects.create(
            order=order,
            amount=Decimal('100.00'),
            payment_method='Cash',
            currency='EUR',
            status='captured',
            payment_intent_id='test_intent'
        )
        
        response = self.client.post(f'/orders/{order.id}/refund/', 
            data=json.dumps({
                'amount': '100.00',
                'paymentId': str(payment.id),
                'reason': 'Customer request'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.manager_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['refundedAmount'], 100.0)
    
    def test_refund_requires_manager(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Paid',
            subtotal=Decimal('100.00'),
            total_due=Decimal('100.00'),
            total_paid=Decimal('100.00'),
            order_closed=True
        )
        
        response = self.client.post(f'/orders/{order.id}/refund/', 
            data=json.dumps({
                'amount': '100.00'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 403)
    
    def test_get_receipt(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Paid',
            subtotal=Decimal('100.00'),
            total_due=Decimal('100.00'),
            total_paid=Decimal('100.00'),
            order_closed=True
        )
        
        response = self.client.get(f'/orders/{order.id}/receipt/', 
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('orders', data)
        self.assertIn('payments', data)
    
    def test_get_receipt_unpaid_order_fails(self):
        order = Order.objects.create(
            business_id=self.business.id,
            status='Unpaid',
            subtotal=Decimal('100.00'),
            total_due=Decimal('100.00'),
            order_closed=False
        )
        
        response = self.client.get(f'/orders/{order.id}/receipt/', 
            HTTP_AUTHORIZATION=f'Bearer {self.employee_token}'
        )
        
        self.assertEqual(response.status_code, 400)

