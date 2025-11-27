from rest_framework import serializers
from apps.taxes.models import Tax

class TaxSerializer(serializers.ModelSerializer):
    effectiveFrom = serializers.DateField(source='effective_from')
    effectiveTo = serializers.DateField(source='effective_to', required=False, allow_null=True)

    class Meta:
        model = Tax
        fields = [
            'business_id',
            'name',
            'rate',
            'effectiveFrom',
            'effectiveTo',
            'jurisdiction',
        ]
