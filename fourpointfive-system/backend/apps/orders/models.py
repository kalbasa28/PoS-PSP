import uuid
from django.core.validators import MinValueValidator
from apps.discounts.models import Discount
from apps.taxes.models import Tax, ServiceChargeConfig
from django.db import models

class ItemVariation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    variation = models.CharField(max_length=255)
    priceDelta = models.DecimalField(max_digits=10, decimal_places=2)

class ItemInventory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    quantity_reserved = models.IntegerField()
    quantity_usable = models.IntegerField()

    incoming_refill = models.DateTimeField(null=True, blank=True)

    unit = models.CharField(max_length=255)

    max_storable_quantity = models.IntegerField(null=True, blank=True)

class OrderItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    order = models.ForeignKey(
        "Order",
        related_name="order_items",
        on_delete=models.CASCADE
    )

    inventory = models.ForeignKey(ItemInventory, on_delete=models.PROTECT)

    product_name = models.CharField(max_length=255)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])

    discount = models.ForeignKey(Discount, on_delete=models.PROTECT, null=True, blank=True)

    applied_taxes = models.ManyToManyField(Tax)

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

    tips = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    service_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    service_charge_config = models.ForeignKey(ServiceChargeConfig, on_delete=models.PROTECT, null=True, blank=True)

    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    total_due = models.DecimalField(max_digits=10, decimal_places=2)
    total_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    order_closed = models.BooleanField()

