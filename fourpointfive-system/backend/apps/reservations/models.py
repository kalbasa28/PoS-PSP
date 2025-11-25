import uuid
from django.db import models
from apps.employees.models import Employee
from apps.discounts.models import Discount

class Customer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    first_name = models.CharField(max_length=255, null=True)
    last_name = models.CharField(max_length=255, null=True)
    phone = models.CharField(max_length=255, null=True)
    email = models.EmailField(max_length=255, null=True)

class Reservation(models.Model):
    # Perhaps it would be better to move the inner types outside the class (to their own file)
    # Although they are exclusively used inside this class
    class ReservationStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"
        COMPLETED = "completed", "Completed"
        NO_SHOW = "no_show", "No Show"

    class VerificationStatus(models.TextChoices):
        VERIFIED = "verified", "Verified"
        VERIFICATION_PENDING = "verification_pending", "Verification Pending"
        UNVERIFIED = "unverified", "Unverified"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business_id = models.UUIDField(default=uuid.uuid4)

    status = models.CharField(
        max_length=9,
        choices=ReservationStatus.choices,
        default=ReservationStatus.PENDING # Because it happens before all other choices
    )

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, null=True)
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT)

    booked_for = models.DateTimeField()

    sms_verified = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.VERIFICATION_PENDING # Because it happens before all other choices
    )

    notes = models.TextField(blank=True, null=True)

    booked_at = models.DateTimeField(auto_now_add=True)

    service = models.CharField(max_length=255)
    serviceId = models.UUIDField(null=True, blank=True)

    customer_name = models.CharField(max_length=255)
    customer_email = models.EmailField(max_length=255)
    customer_phone_num = models.CharField(max_length=255)

    discount = models.ForeignKey(Discount, on_delete=models.PROTECT, null=True)

    service_price = models.DecimalField(max_digits=10, decimal_places=2, null=True)
