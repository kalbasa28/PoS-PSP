from rest_framework import serializers
from .models import Order, OrderItem
from apps.payments.serializers import PaymentSerializer
from apps.taxes.serializers import TaxSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    applied_taxes = TaxSerializer(many=True)

    class Meta:
        model = OrderItem
        fields = "__all__"
        read_only_fields = ("id",)

class OrderSerializer(serializers.ModelSerializer):
    order_items = OrderItemSerializer(many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = "__all__"
