from decimal import Decimal
from rest_framework import serializers
from .models import Order, OrderItem
from apps.payments.serializers import PaymentSerializer
from apps.taxes.serializers import TaxSerializer
from apps.discounts.models import Discount
from apps.taxes.models import ServiceChargeConfig
from apps.inventory.models import ItemInventory, ItemVariation


class OrderItemSerializer(serializers.ModelSerializer):
    applied_taxes = TaxSerializer(many=True, read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            'id',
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
            'id',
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


class CreateOrderSerializer(serializers.Serializer):
    business_id = serializers.UUIDField()
    table = serializers.IntegerField(required=False, allow_null=True)
    location = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    discountCode = serializers.CharField(required=False, allow_null=True, allow_blank=True)


class UpdateOrderSerializer(serializers.Serializer):
    table = serializers.IntegerField(required=False, allow_null=True)
    location = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    discountCode = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    tips = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    serviceChargeId = serializers.UUIDField(required=False, allow_null=True)


class AddOrderItemSerializer(serializers.Serializer):
    inventoryId = serializers.UUIDField(required=False, allow_null=True)
    productName = serializers.CharField()
    unitPrice = serializers.DecimalField(max_digits=10, decimal_places=2)
    quantity = serializers.IntegerField(min_value=1)
    variationId = serializers.UUIDField(required=False, allow_null=True)
    discountCode = serializers.CharField(required=False, allow_null=True, allow_blank=True)


class UpdateOrderItemSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1, required=False)
    discountCode = serializers.CharField(required=False, allow_null=True, allow_blank=True)


class CreatePaymentSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal('0.01'))
    paymentMethod = serializers.ChoiceField(choices=['Cash', 'GiftCard', 'PaymentCard'])
    currency = serializers.CharField()
    paymentToken = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    giftCardCode = serializers.CharField(required=False, allow_null=True, allow_blank=True)


class RefundRequestSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    paymentId = serializers.UUIDField(required=False, allow_null=True)
    reason = serializers.CharField(required=False, allow_blank=True)
