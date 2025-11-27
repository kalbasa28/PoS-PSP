import uuid
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

class Tax(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    business_id = models.UUIDField()

    name = models.CharField(max_length=255)

    rate = models.DecimalField(decimal_places=2, max_digits=10)

    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)

    jurisdiction = models.CharField(max_length=255, null=True, blank=True)

# Not sure which app this should exist in
class ServiceChargeConfig(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    business_id = models.UUIDField()

    name = models.CharField(max_length=255)

    percentage = models.DecimalField(
        decimal_places=2,
        max_digits=10,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ]
    )

    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)

    is_active = models.BooleanField(default=True)
