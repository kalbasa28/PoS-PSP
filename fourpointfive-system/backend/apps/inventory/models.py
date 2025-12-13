import uuid
from django.db import models

class ItemInventory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    product_name = models.CharField(max_length=255)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    quantity_reserved = models.IntegerField()
    quantity_usable = models.IntegerField()

    incoming_refill = models.DateTimeField(null=True, blank=True)

    unit = models.CharField(max_length=255)

    max_storable_quantity = models.IntegerField(null=True, blank=True)

class ItemVariation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    variation = models.CharField(max_length=255)
    priceDelta = models.DecimalField(max_digits=10, decimal_places=2)
