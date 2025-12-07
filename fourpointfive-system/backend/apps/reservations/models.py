import uuid
from django.db import models
from apps.employees.models import Employee
from apps.discounts.models import Discount

class Customer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    first_name = models.CharField(max_length=255, null=True, blank=True)
    last_name = models.CharField(max_length=255, null=True, blank=True)
    phone = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField(max_length=255, null=True, blank=True)

class Reservation(models.Model):
    class ReservationStatus(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        CONFIRMED = 'Confirmed', 'Confirmed'
        CANCELLED = 'Cancelled', 'Cancelled'
        COMPLETED = 'Completed', 'Completed'
        NO_SHOW = 'NoShow', 'No Show'

    class VerificationStatus(models.TextChoices):
        VERIFIED = 'Verified', 'Verified'
        VERIFICATION_PENDING = 'VerificationPending', 'Verification Pending'
        UNVERIFIED = 'Unverified', 'Unverified'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business_id = models.UUIDField(default=uuid.uuid4)

    status = models.CharField(
        max_length=9,
        choices=ReservationStatus.choices,
        default=ReservationStatus.PENDING # Because it happens before all other choices
    )

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, null=True, blank=True)
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT)

    booked_for = models.DateTimeField()

    sms_verified = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.VERIFICATION_PENDING # Because it happens before all other choices
    )

    notes = models.TextField(null=True, blank=True)

    booked_at = models.DateTimeField(auto_now_add=True)

    service = models.CharField(max_length=255)
    serviceId = models.UUIDField(null=True, blank=True)

    customer_name = models.CharField(max_length=255)
    customer_email = models.EmailField(max_length=255)
    customer_phone_num = models.CharField(max_length=255)

    discount = models.ForeignKey(Discount, on_delete=models.PROTECT, null=True, blank=True)

    service_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
