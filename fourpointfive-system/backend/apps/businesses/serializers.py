from rest_framework import serializers
from .models import BusinessInfo
from apps.employees.models import Employee

class BusinessInfoSerializer(serializers.ModelSerializer):
    companyCode = serializers.CharField(source='company_code')
    phoneNumber = serializers.CharField(source='phone_number')
    vatCode = serializers.CharField(source='vat_code', required=False, allow_null=True, allow_blank=True)
    postalCode = serializers.CharField(source='postal_code', required=False, allow_null=True, allow_blank=True)
    ownerId = serializers.UUIDField(source='owner_id', read_only=True)

    class Meta:
        model = BusinessInfo
        fields = [
            'id',
            'name',
            'address',
            'email',
            'companyCode',
            'website',
            'phoneNumber',
            'vatCode',
            'postalCode',
            'country',
            'ownerId'
        ]
        read_only_fields = ('id', 'ownerId')

class BusinessInfoCreateSerializer(serializers.ModelSerializer):
    companyCode = serializers.CharField(source='company_code')
    phoneNumber = serializers.CharField(source='phone_number')
    vatCode = serializers.CharField(source='vat_code', required=False, allow_null=True, allow_blank=True)
    postalCode = serializers.CharField(source='postal_code', required=False, allow_null=True, allow_blank=True)
    ownerId = serializers.UUIDField(source='owner_id')

    class Meta:
        model = BusinessInfo
        fields = [
            'name',
            'address',
            'email',
            'companyCode',
            'website',
            'phoneNumber',
            'vatCode',
            'postalCode',
            'country',
            'ownerId'
        ]

        def validate_owner_id(self, owner_id):
            employee = Employee.objects.filter(id=owner_id).first()

            if not employee:
                raise serializers.ValidationError("Owner does not exist")
            if employee.role != 'owner':
                raise serializers.ValidationError("Employee must have role 'owner'")

            return owner_id
