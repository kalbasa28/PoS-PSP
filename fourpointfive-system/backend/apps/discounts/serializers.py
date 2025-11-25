from rest_framework import serializers
from .models import Discount

class DiscountSerializer(serializers.ModelSerializer):
    applicableProductIds = serializers.ListField(
        child=serializers.UUIDField(),
        source="applicable_product_ids",
        required=False
    )

    class Meta:
        model = Discount
        fields = [
            "id",
            "business_id",
            "name",
            "percentage",
            "discount_code",
            "expiration",
            "scope",
            "applicableProductIds",
        ]