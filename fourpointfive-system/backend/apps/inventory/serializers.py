from rest_framework import serializers
from .models import ItemInventory
from apps.orders.models import OrderItem

class ItemInventoryListSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemInventory
        fields = [
            'id',
            'product_name',
            'unit_price',
            'quantity_usable',
            'quantity_reserved',
            'unit',
            'max_storable_quantity',
        ]
