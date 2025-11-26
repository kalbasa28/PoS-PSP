from rest_framework import serializers
from apps.taxes.models import Tax

class TaxSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tax
        fields = [
            'business_id',
            'name',
            'rate',
            'effective_from',
            'effective_to',
            'jurisdiction',
        ]
