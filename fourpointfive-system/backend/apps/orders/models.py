import uuid
from django.core.validators import MinValueValidator
from apps.discounts.models import Discount
from apps.taxes.models import Tax, ServiceChargeConfig
from apps.inventory.models import ItemInventory, ItemVariation
from django.db import models

class OrderItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Might need to set null=True and blank=True when making migrations
    # If there is already data in the DB then just pick "ignore for now"
    order = models.ForeignKey('Order', on_delete=models.CASCADE, related_name='order_items')

    inventory = models.ForeignKey(ItemInventory, on_delete=models.PROTECT)

    product_name = models.CharField(max_length=255)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])

    discount = models.ForeignKey(Discount, on_delete=models.PROTECT, null=True, blank=True)

    # Not sure if one order item can have multiple taxes applied to it
    applied_taxes = models.ManyToManyField(Tax, related_name="taxed_order_items", blank=True)

    tax_total = models.DecimalField(max_digits=10, decimal_places=2)
    line_total = models.DecimalField(max_digits=10, decimal_places=2)

    item_var = models.ForeignKey(ItemVariation, on_delete=models.PROTECT, null=True, blank=True)

    version = models.IntegerField()

class Order(models.Model):
    class OrderStatus(models.TextChoices):
        UNPAID = 'unpaid', 'Unpaid'
        AWAITING_REFUND = 'awaiting_refund', 'Awaiting Refund'
        PAID = 'paid', 'Paid'
        CANCELLED = 'cancelled', 'Cancelled'
        REFUNDED = 'refunded', 'Refunded'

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
