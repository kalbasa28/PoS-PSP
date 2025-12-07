import uuid
from django.core.validators import MinValueValidator
from apps.discounts.models import Discount
from apps.taxes.models import Tax, ServiceChargeConfig
from apps.inventory.models import ItemInventory, ItemVariation
from django.db import models

class OrderItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    order = models.ForeignKey('Order', on_delete=models.CASCADE, related_name='order_items')

    inventory = models.ForeignKey(ItemInventory, on_delete=models.PROTECT, null=True, blank=True)

    product_name = models.CharField(max_length=255)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])

    discount = models.ForeignKey(Discount, on_delete=models.PROTECT, null=True, blank=True)

    applied_taxes = models.ManyToManyField(Tax, related_name="taxed_order_items", blank=True)

    tax_total = models.DecimalField(max_digits=10, decimal_places=2)
    line_total = models.DecimalField(max_digits=10, decimal_places=2)

    item_var = models.ForeignKey(ItemVariation, on_delete=models.PROTECT, null=True, blank=True)

    version = models.IntegerField()

class Order(models.Model):
    class OrderStatus(models.TextChoices):
        UNPAID = 'Unpaid', 'Unpaid'
        AWAITING_REFUND = 'AwaitingRefund', 'Awaiting Refund'
        PAID = 'Paid', 'Paid'
        CANCELLED = 'Cancelled', 'Cancelled'
        REFUNDED = 'Refunded', 'Refunded'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    business_id = models.UUIDField()

    status = models.CharField(
        max_length=15,
        choices=OrderStatus.choices,
    )

    discount = models.ForeignKey(Discount, on_delete=models.PROTECT, null=True, blank=True)

    table = models.IntegerField(null=True, blank=True)
    location = models.CharField(max_length=255, null=True, blank=True)

    # orderItems is handled via a reverse relation in OrderItem
    # payments is handled via a reverse relation in Payment

    tips = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    service_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    service_charge_config = models.ForeignKey(ServiceChargeConfig, on_delete=models.PROTECT, null=True, blank=True)

    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    total_due = models.DecimalField(max_digits=10, decimal_places=2)
    total_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    order_closed = models.BooleanField()
