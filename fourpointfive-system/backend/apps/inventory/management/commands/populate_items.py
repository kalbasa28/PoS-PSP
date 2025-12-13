from django.core.management.base import BaseCommand
from apps.inventory.models import ItemInventory


class Command(BaseCommand):
    help = 'Populate the database with sample inventory items.'

    def handle(self, *args, **options):
        sample_items = [
            {'product_name': f'Coffee Beans {i+1}', 'unit_price': 10.99 + i, 'quantity_usable': 100 + i*10, 'unit': 'kg'} for i in range(10)
        ] + [
            {'product_name': f'Milk {i+1}', 'unit_price': 1.99 + i, 'quantity_usable': 200 + i*5, 'unit': 'liter'} for i in range(10)
        ] + [
            {'product_name': f'Sugar {i+1}', 'unit_price': 0.99 + i, 'quantity_usable': 300 + i*7, 'unit': 'kg'} for i in range(10)
        ] + [
            {'product_name': f'Tea Bags {i+1}', 'unit_price': 5.49 + i, 'quantity_usable': 150 + i*3, 'unit': 'box'} for i in range(10)
        ] + [
            {'product_name': f'Chocolate Syrup {i+1}', 'unit_price': 3.99 + i, 'quantity_usable': 80 + i*2, 'unit': 'bottle'} for i in range(10)
        ]

        for item in sample_items:
            obj, created = ItemInventory.objects.get_or_create(
                product_name=item['product_name'],
                unit=item['unit'],
                defaults={
                    'unit_price': item['unit_price'],
                    'quantity_usable': item['quantity_usable'],
                    'quantity_reserved': 0,
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created: {obj.product_name}"))
            else:
                self.stdout.write(self.style.WARNING(f"Already exists: {obj.product_name}"))

        self.stdout.write(self.style.SUCCESS('Sample items population complete.'))
