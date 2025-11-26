from rest_framework import serializers
from .models import Order, OrderItem
from apps.payments.serializers import PaymentSerializer
from apps.taxes.serializers import TaxSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    applied_taxes = TaxSerializer(many=True, read_only=False)

    class Meta:
        model = OrderItem
        fields = [
            'inventory',
            'product_name',
            'unit_price',
            'quantity',
            'discount',
            'applied_taxes',
            'tax_total',
            'line_total',
            'item_var',
            'version',
        ]

class OrderSerializer(serializers.ModelSerializer):
    order_items = OrderItemSerializer(many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'business_id',
            'status',
            'discount',
            'table',
            'location',
            'order_items',
            'payments',
            'tips',
            'service_charge',
            'service_charge_config',
            'subtotal',
            'total_due',
            'total_paid',
            'created_at',
            'closed_at',
            'order_closed',
        ]
