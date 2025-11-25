import uuid

from apps.businesses.models import BusinessInfo
from apps.reservations.models import Reservation
from django.db import models

class Payment(models.Model):
    class PaymentMethod(models.TextChoices):
        CASH = 'cash', 'Cash'
        GIFT_CARD = 'gift_card', 'Gift Card'
        PAYMENT_CARD = 'payment_card', 'Payment Card'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    order_id = models.UUIDField()

    payment_intent_id = models.CharField(max_length=255)
    charge_id = models.CharField(max_length=255, null=True, blank=True)
    refund_id = models.CharField(max_length=255, null=True, blank=True)

    amount = models.DecimalField(decimal_places=2, max_digits=10)

    payment_method = models.CharField(
        max_length=12,
        choices=PaymentMethod.choices
    )

    # Why not an enum?
    status = models.CharField(max_length=8)

    created_at = models.DateTimeField(auto_now_add=True)
    last_updated_at = models.DateTimeField(auto_now=True)

    currency = models.CharField(max_length=3)

class Receipt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    business = models.ForeignKey(BusinessInfo, on_delete=models.SET_NULL, null=True, blank=True)

    tips = models.JSONField(default=list, blank=True)

    # TODO: orders (Order)

    reservation = models.ForeignKey(Reservation, on_delete=models.SET_NULL, null=True, blank=True)

    # payments in serializer

    issued_at = models.DateTimeField(auto_now_add=True)
