"""
Django management command to create test Tax and Service Charge data

Usage: python manage.py create_test_tax_data
"""

from django.core.management.base import BaseCommand
from datetime import date, timedelta

from apps.taxes.models import Tax, ServiceChargeConfig
from apps.businesses.models import BusinessInfo


class Command(BaseCommand):
    help = 'Create test taxes and service charges for development and testing'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== Creating Test Tax Data ===\n'))

        # --- Fetch business ---
        business = BusinessInfo.objects.first()

        if not business:
            self.stdout.write(
                self.style.ERROR('✗ No BusinessInfo found. Create a business first.')
            )
            return

        today = date.today()

        # --- Tax definitions ---
        tax_definitions = [
            {
                "name": "Standard VAT",
                "rate": 15.00,
                "jurisdiction": "National",
                "effective_from": today - timedelta(days=365),
                "effective_to": None,
            },
            {
                "name": "Reduced VAT",
                "rate": 5.00,
                "jurisdiction": "National",
                "effective_from": today - timedelta(days=180),
                "effective_to": None,
            },
            {
                "name": "City Sales Tax",
                "rate": 2.50,
                "jurisdiction": "City",
                "effective_from": today - timedelta(days=90),
                "effective_to": None,
            },
        ]

        for data in tax_definitions:
            tax, created = Tax.objects.get_or_create(
                business_id=business.id,
                name=data["name"],
                effective_from=data["effective_from"],
                defaults={
                    "rate": data["rate"],
                    "effective_to": data["effective_to"],
                    "jurisdiction": data["jurisdiction"],
                }
            )

            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Created tax: {tax.name} ({tax.rate}%)')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'✓ Using existing tax: {tax.name}')
                )

        # --- Service charge definitions ---
        self.stdout.write(self.style.SUCCESS('\n=== Creating Test Service Charge Data ===\n'))

        service_charge_definitions = [
            {
                "name": "Standard Service Charge",
                "percentage": 10.00,
                "effective_from": today - timedelta(days=365),
                "effective_to": None,
                "is_active": True,
            },
            {
                "name": "Premium Service Charge",
                "percentage": 15.00,
                "effective_from": today - timedelta(days=30),
                "effective_to": None,
                "is_active": True,
            },
        ]

        for data in service_charge_definitions:
            charge, created = ServiceChargeConfig.objects.get_or_create(
                business_id=business.id,
                name=data["name"],
                effective_from=data["effective_from"],
                defaults={
                    "percentage": data["percentage"],
                    "effective_to": data["effective_to"],
                    "is_active": data["is_active"],
                }
            )

            if created:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ Created service charge: {charge.name} ({charge.percentage}%)'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'✓ Using existing service charge: {charge.name}'
                    )
                )

        # --- Summary ---
        self.stdout.write(self.style.SUCCESS('\n=== Test Tax Summary ==='))
        taxes = Tax.objects.filter(business_id=business.id)
        for tax in taxes:
            self.stdout.write(
                f'- {tax.name} | {tax.rate}% | Jurisdiction: {tax.jurisdiction}'
            )

        self.stdout.write(self.style.SUCCESS('\n=== Test Service Charge Summary ==='))
        charges = ServiceChargeConfig.objects.filter(business_id=business.id)
        for charge in charges:
            self.stdout.write(
                f'- {charge.name} | {charge.percentage}% | Active: {charge.is_active}'
            )

        self.stdout.write(
            self.style.SUCCESS('\n✓ Test tax and service charge data created successfully!\n')
        )
