from rest_framework import serializers
from .models import ItemInventory
from apps.orders.models import OrderItem

class ItemInventoryListSerializer(serializers.ModelSerializer):
    productName = serializers.CharField(source='product_name')
    unitPrice = serializers.DecimalField(
        source='unit_price',
        max_digits=10,
        decimal_places=2
    )
    quantityReserved = serializers.IntegerField(source='quantity_reserved')
    quantityUsable = serializers.IntegerField(source='quantity_usable')
    # incomingRefill = serializers.DateTimeField(
    incomingRefill = serializers.DateField(
        source='incoming_refill', allow_null=True
    )
    maxStorableQuantity = serializers.IntegerField(
        source='max_storable_quantity', allow_null=True
    )

    class Meta:
        model = ItemInventory
        fields = [
            'id',
            'productName',
            'unitPrice',
            'quantityReserved',
            'quantityUsable',
            'incomingRefill',
            'unit',
            'maxStorableQuantity',
        ]
