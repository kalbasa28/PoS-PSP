from rest_framework import serializers
from .models import Receipt, Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            'id',
            'order',
            'payment_intent_id',
            'charge_id',
            'refund_id',
            'amount',
            'payment_method',
            'status',
            'created_at',
            'last_updated_at',
            'currency',
        ]


class ReceiptSerializer(serializers.ModelSerializer):
    tips = serializers.ListField(
        child=serializers.FloatField(),
        required=False,
        allow_empty=True,
        default=[]
    )

    orders = serializers.SerializerMethodField()
    payments = serializers.SerializerMethodField()

    class Meta:
        model = Receipt
        fields = [
            'id',
            'business',
            'tips',
            'orders',
            'reservation',
            'payments',
            'issued_at',
        ]

    def get_orders(self, receipt):
        from apps.orders.serializers import OrderSerializer
        return OrderSerializer(receipt.orders.all(), many=True).data

    def get_payments(self, receipt):
        payments = Payment.objects.filter(order__in=receipt.orders.all())
        return PaymentSerializer(payments, many=True).data

    def validate(self, attrs):
        receipt = self.instance
        if receipt is None:
            return attrs

        orders = receipt.orders.all()
        payments = Payment.objects.filter(order__in=orders)

        if payments.count() < 1:
            raise serializers.ValidationError("Receipt must contain at least one payment.")

        return attrs
