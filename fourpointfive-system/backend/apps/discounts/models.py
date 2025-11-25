import uuid
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

class Discount(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business_id = models.UUIDField()

    name = models.CharField(max_length=255)

    percentage = models.IntegerField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    discount_code = models.CharField(max_length=255)

    expiration = models.DateTimeField(null=True, blank=True)

    scope = models.CharField(
        max_length=5,
        choices=[
            ('order', 'Order'),
            ('item', 'Item'),
        ]
    )

    # Maybe there's a better approach for uuid array?
    applicable_product_ids = models.JSONField(default=list, blank=True)
