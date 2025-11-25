from rest_framework import serializers
from .models import Receipt, Payment

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'last_updated_at')

class ReceiptSerializer(serializers.ModelSerializer):
    tips = serializers.ListField(
        child=serializers.FloatField(),
        required=False,
    )

    receipt_payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = Receipt
        fields = '__all__'
        read_only_fields = ('id', 'issued_at')

    # To enforce YAML: minItems: 1
    def validate_payments(self, value):
        if len(value) < 1:
            raise serializers.ValidationError('At least one payment is required.')
        return value
