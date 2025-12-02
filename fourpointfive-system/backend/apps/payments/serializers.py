from rest_framework import serializers
from apps.orders.serializers import OrderSerializer
from .models import Receipt, Payment

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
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

    orders = OrderSerializer(many=True, read_only=True)
    #payments = PaymentSerializer(many=True, read_only=True)
    payments = serializers.SerializerMethodField()

    class Meta:
        model = Receipt
        fields = [
            'business',
            'tips',
            'orders',
            'reservation',
            'payments',
            'issued_at',
        ]

    def get_payments(self, receipt):
        payments = Payment.objects.filter(order__in=receipt.orders.all())
        return PaymentSerializer(payments, many=True).data

    # To enforce YAML: minItems: 1
    def validate(self, attrs):
        receipt = self.instance
        if receipt is None:
            return attrs

        orders = receipt.orders.all()
        payments = Payment.objects.filter(order__in=orders)

        if payments.count() < 1:
            raise serializers.ValidationError("Receipt must contain at least one payment.")

        return attrs
