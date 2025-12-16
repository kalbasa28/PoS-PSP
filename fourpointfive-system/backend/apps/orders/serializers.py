from decimal import Decimal
from rest_framework import serializers
from .models import Order, OrderItem
from apps.payments.serializers import PaymentSerializer
from apps.taxes.serializers import TaxSerializer
from apps.discounts.models import Discount
from apps.taxes.models import ServiceChargeConfig
from apps.inventory.models import ItemInventory, ItemVariation
from apps.discounts.serializers import DiscountSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    appliedTaxes = TaxSerializer(many=True, read_only=True, source='applied_taxes')
    productName = serializers.CharField(source='product_name')
    unitPrice = serializers.DecimalField(source='unit_price', max_digits=10, decimal_places=2)
    taxTotal = serializers.DecimalField(source='tax_total', max_digits=10, decimal_places=2)
    lineTotal = serializers.DecimalField(source='line_total', max_digits=10, decimal_places=2)
    itemVar = serializers.PrimaryKeyRelatedField(source='item_var', queryset=ItemVariation.objects.all(), allow_null=True, required=False)
    discount = DiscountSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'inventory',
            'productName',
            'unitPrice',
            'quantity',
            'discount',
            'appliedTaxes',
            'taxTotal',
            'lineTotal',
            'itemVar',
            'version',
        ]

class OrderSerializer(serializers.ModelSerializer):
    orderItems = OrderItemSerializer(source='order_items', many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)
    businessId = serializers.UUIDField(source='business_id')
    serviceCharge = serializers.DecimalField(source='service_charge', max_digits=10, decimal_places=2)
    serviceChargeConfig = serializers.PrimaryKeyRelatedField(source='service_charge_config', queryset=ServiceChargeConfig.objects.all(), allow_null=True, required=False)
    totalDue = serializers.DecimalField(source='total_due', max_digits=10, decimal_places=2)
    totalPaid = serializers.DecimalField(source='total_paid', max_digits=10, decimal_places=2)
    createdAt = serializers.DateTimeField(source='created_at')
    closedAt = serializers.DateTimeField(source='closed_at', allow_null=True, required=False)
    orderClosed = serializers.BooleanField(source='order_closed')
    discount = DiscountSerializer(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'businessId',
            'status',
            'discount',
            'table',
            'location',
            'orderItems',
            'payments',
            'tips',
            'serviceCharge',
            'serviceChargeConfig',
            'subtotal',
            'totalDue',
            'totalPaid',
            'createdAt',
            'closedAt',
            'orderClosed',
        ]

class CreateOrderSerializer(serializers.Serializer):
    businessId = serializers.UUIDField()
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
    appliedTaxes = serializers.ListField(
        child=serializers.DictField(), 
        required=False
    )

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
