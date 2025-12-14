"""
Django management command to create test Order data

Usage: python manage.py create_test_order_data
"""

from decimal import Decimal
import random

from django.core.management.base import BaseCommand

from apps.orders.models import Order, OrderItem
from apps.businesses.models import BusinessInfo
from apps.discounts.models import Discount
from apps.taxes.models import Tax, ServiceChargeConfig
from apps.inventory.models import ItemInventory, ItemVariation


class Command(BaseCommand):
    help = 'Create test orders and order items'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== Creating Test Order Data ===\n'))

        # --- Fetch required related data safely ---
        business = BusinessInfo.objects.first()
        discounts = list(Discount.objects.all())
        taxes = list(Tax.objects.all())
        inventories = list(ItemInventory.objects.all())
        variations = list(ItemVariation.objects.all())
        service_configs = list(ServiceChargeConfig.objects.all())

        if not business:
            self.stdout.write(self.style.ERROR('✗ No BusinessInfo found. Create one first.'))
            return

        # --- Create Order ---
        order = Order.objects.create(
            business_id=business.id,
            status=Order.OrderStatus.UNPAID,
            discount=random.choice(discounts) if discounts else None,
            table=5,
            location="Test Location",
            tips=Decimal("5.00"),
            service_charge=Decimal("2.50"),
            service_charge_config=random.choice(service_configs) if service_configs else None,
            subtotal=Decimal("0.00"),
            total_due=Decimal("0.00"),
            total_paid=Decimal("0.00"),
            order_closed=False,
        )

        self.stdout.write(self.style.SUCCESS(f'✓ Created Order: {order.id}'))

        # --- Create Order Items ---
        subtotal = Decimal("0.00")

        for i in range(3):
            unit_price = Decimal(random.randint(10, 30))
            quantity = random.randint(1, 3)
            line_total = unit_price * quantity

            order_item = OrderItem.objects.create(
                order=order,
                inventory=random.choice(inventories) if inventories else None,
                product_name=f"Test Product {i + 1}",
                unit_price=unit_price,
                quantity=quantity,
                discount=random.choice(discounts) if discounts else None,
                tax_total=Decimal("0.00"),
                line_total=line_total,
                item_var=random.choice(variations) if variations else None,
                version=1,
            )

            if taxes:
                applied_taxes = random.sample(taxes, k=min(2, len(taxes)))
                order_item.applied_taxes.add(*applied_taxes)

            subtotal += line_total

            self.stdout.write(
                self.style.SUCCESS(
                    f'  ✓ OrderItem created: {order_item.product_name} '
                    f'({quantity} × {unit_price})'
                )
            )

        # --- Update totals ---
        order.subtotal = subtotal
        order.total_due = subtotal + order.service_charge + order.tips
        order.save()

        self.stdout.write(self.style.SUCCESS('\n=== Order Summary ==='))
        self.stdout.write(f'Order ID: {order.id}')
        self.stdout.write(f'Status: {order.status}')
        self.stdout.write(f'Subtotal: {order.subtotal}')
        self.stdout.write(f'Service Charge: {order.service_charge}')
        self.stdout.write(f'Tips: {order.tips}')
        self.stdout.write(f'Total Due: {order.total_due}')
        self.stdout.write(f'Items Count: {order.order_items.count()}')

        self.stdout.write(self.style.SUCCESS('\n✓ Test order data created successfully!\n'))