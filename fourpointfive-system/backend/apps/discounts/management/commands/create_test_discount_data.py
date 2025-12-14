"""
Django management command to create test Discount data

Usage: python manage.py create_test_discount_data
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import uuid

from apps.discounts.models import Discount
from apps.businesses.models import BusinessInfo


class Command(BaseCommand):
    help = 'Create test discounts for development and testing'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== Creating Test Discount Data ===\n'))

        # --- Fetch business ---
        business = BusinessInfo.objects.first()

        if not business:
            self.stdout.write(
                self.style.ERROR('✗ No BusinessInfo found. Create a business first.')
            )
            return

        # --- Discount definitions ---
        discount_definitions = [
            {
                "name": "10% Order Discount",
                "percentage": 10,
                "discount_code": "ORDER10",
                "scope": "order",
                "expiration": timezone.now() + timedelta(days=30),
                "applicable_product_ids": [],
            },
            {
                "name": "20% Item Discount",
                "percentage": 20,
                "discount_code": "ITEM20",
                "scope": "item",
                "expiration": timezone.now() + timedelta(days=15),
                "applicable_product_ids": [],
            },
            {
                "name": "Employee Special",
                "percentage": 30,
                "discount_code": "STAFF30",
                "scope": "order",
                "expiration": None,
                "applicable_product_ids": [],
            },
        ]

        for data in discount_definitions:
            discount, created = Discount.objects.get_or_create(
                business_id=business.id,
                discount_code=data["discount_code"],
                defaults={
                    "name": data["name"],
                    "percentage": data["percentage"],
                    "expiration": data["expiration"],
                    "scope": data["scope"],
                    "applicable_product_ids": data["applicable_product_ids"],
                }
            )

            if created:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ Created discount: {discount.name} ({discount.discount_code})'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'✓ Using existing discount: {discount.name} ({discount.discount_code})'
                    )
                )

        self.stdout.write(self.style.SUCCESS('\n=== Test Discounts Summary ==='))

        discounts = Discount.objects.filter(business_id=business.id)
        for discount in discounts:
            self.stdout.write(
                f'- {discount.name} | {discount.percentage}% | '
                f'Scope: {discount.scope} | Code: {discount.discount_code}'
            )

        self.stdout.write(self.style.SUCCESS('\n✓ Test discount data created successfully!\n'))
