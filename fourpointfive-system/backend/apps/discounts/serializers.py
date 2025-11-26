from rest_framework import serializers
from .models import Discount

class DiscountSerializer(serializers.ModelSerializer):
    applicable_product_ids = serializers.ListField(
        child=serializers.UUIDField(),
        required=False,
        allow_empty=True,
        default=[]
    )

    class Meta:
        model = Discount
        fields = [
            'business_id',
            'name',
            'percentage',
            'discount_code',
            'expiration',
            'scope',
            'applicable_product_ids',
        ]
