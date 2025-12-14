from rest_framework import serializers
from .models import Discount

class DiscountSerializer(serializers.ModelSerializer):
    discountCode = serializers.CharField(source='discount_code')
    businessId = serializers.UUIDField(source='business_id')
    applicableProductIds = serializers.ListField(
        source='applicable_product_ids',
        child=serializers.UUIDField(),
        required=False,
        allow_empty=True,
        default=list
    )

    class Meta:
        model = Discount
        fields = [
            'businessId',
            'name',
            'percentage',
            'discountCode',
            'expiration',
            'scope',
            'applicableProductIds',
        ]


    def create(self, validated_data):
        if "applicable_product_ids" in validated_data:
            validated_data["applicable_product_ids"] = [
                str(x) for x in validated_data["applicable_product_ids"]
            ]
        return super().create(validated_data)

    def validate(self, data):
        discount_code = data.get('discount_code')
        business_id = data.get('business_id')

        # not self.instance because only validating this during creation (POST)
        # It was not explicitly specified whether different businesses
        # should be able to have the same discount code
        if not self.instance and discount_code and business_id:
            if Discount.objects.filter(business_id=business_id,
                                       discount_code=discount_code).exists():
                raise serializers.ValidationError(
                    {"discountCode": "Discount code already exists"},
                    code='discountCode conflict'
                )

        return data

    def validate_percentage(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError(
                "Percentage must be between 0 and 100"
            )
        return value

class UpdateDiscountSerializer(serializers.ModelSerializer):
    applicableProductIds = serializers.ListField(
        source='applicable_product_ids',
        child=serializers.UUIDField(),
        required=False,
        allow_empty=True,
        default=[]
    )

    class Meta:
        model = Discount
        fields = [
            'name',
            'percentage',
            'expiration',
            'scope',
            'applicableProductIds',
        ]

    def validate_percentage(self, value):
        if value is not None and (value < 0 or value > 100):
            raise serializers.ValidationError(
                "Percentage must be between 0 and 100"
            )
        return value

    def update(self, instance, validated_data):
        if "applicable_product_ids" in validated_data:
            validated_data["applicable_product_ids"] = [
                str(x) for x in validated_data["applicable_product_ids"]
            ]
        return super().update(instance, validated_data)
