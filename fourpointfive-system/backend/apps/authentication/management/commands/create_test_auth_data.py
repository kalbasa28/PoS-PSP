"""
Django management command to create test authentication data

Usage: python manage.py create_test_auth_data
"""

from django.core.management.base import BaseCommand
from apps.employees.models import Employee
from apps.businesses.models import BusinessInfo
from apps.authentication.jwt_utils import generate_jwt_token
from datetime import date
import uuid

class Command(BaseCommand):
    help = 'Create test business and employee for authentication testing'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== Creating Test Authentication Data ===\n'))
        
        business, business_created = BusinessInfo.objects.get_or_create(
            name="Test Business",
            defaults={
                'address': '123 Test Street',
                'phone_number': '+1234567890',
                'email': 'test@business.com',
                'company_code': 'TEST123',
                'postal_code': '12345',
                'country': 'Test Country',
                'owner_id': uuid.uuid4(),
            }
        )
        
        if business_created:
            self.stdout.write(self.style.SUCCESS(f'✓ Created test business: {business.name}'))
        else:
            self.stdout.write(self.style.WARNING(f'✓ Using existing test business: {business.name}'))
        
        employee, employee_created = Employee.objects.get_or_create(
            username="testuser",
            defaults={
                'business_id': business.id,
                'first_name': 'Test',
                'last_name': 'User',
                'email': 'testuser@test.com',
                'phone_number': '+1234567890',
                'employed_from': date.today(),
                'role': 'manager',
            }
        )
        
        if employee_created:
            employee.set_password('testpass123')
            employee.save()
            self.stdout.write(self.style.SUCCESS(f'✓ Created test employee: {employee.username}'))
            self.stdout.write(self.style.SUCCESS(f'  Password: testpass123'))
        else:
            self.stdout.write(self.style.WARNING(f'✓ Using existing employee: {employee.username}'))
            # Reset password for existing employee
            employee.set_password('testpass123')
            employee.save()
            self.stdout.write(self.style.SUCCESS(f'  Password reset to: testpass123'))
        
        # Generate a test token
        token = generate_jwt_token(employee)
        
        self.stdout.write(self.style.SUCCESS(f'\n=== Test Credentials ==='))
        self.stdout.write(f'Username: testuser')
        self.stdout.write(f'Password: testpass123')
        self.stdout.write(f'Role: {employee.role}')
        self.stdout.write(f'Business: {business.name}')
        
        self.stdout.write(self.style.SUCCESS(f'\n=== Sample Token ==='))
        self.stdout.write(f'{token[:80]}...')
        
        self.stdout.write(self.style.SUCCESS(f'\n=== Test with curl ==='))
        self.stdout.write('\n1. Login:')
        self.stdout.write('curl -X POST http://127.0.0.1:8000/auth/login \\')
        self.stdout.write('  -H "Content-Type: application/json" \\')
        self.stdout.write('  -d \'{"username": "testuser", "password": "testpass123"}\'')
        
        self.stdout.write('\n2. Get current employee:')
        self.stdout.write('curl http://127.0.0.1:8000/auth/me \\')
        self.stdout.write(f'  -H "Authorization: Bearer YOUR_TOKEN_HERE"')
        
        self.stdout.write('\n3. Logout:')
        self.stdout.write('curl -X POST http://127.0.0.1:8000/auth/logout \\')
        self.stdout.write(f'  -H "Authorization: Bearer YOUR_TOKEN_HERE"')
        
        self.stdout.write(self.style.SUCCESS('\n✓ Test data created successfully!\n'))
