from rest_framework import serializers
from .models import Employee

class EmployeeSerializer(serializers.ModelSerializer):
    businessId = serializers.UUIDField(source='business_id', required=False, allow_null=True)
    passwordHash = serializers.CharField(source='password_hash')
    firstName = serializers.CharField(source='first_name')
    lastName = serializers.CharField(source='last_name')
    phoneNumber = serializers.CharField(source='phone_number')
    employedFrom = serializers.DateField(source='employed_from')
    employedTo = serializers.DateField(source='employed_to', required=False, allow_null=True)

    class Meta:
        model = Employee
        fields = [
            'id',
            'businessId',
            'username',
            'passwordHash',
            'firstName',
            'lastName',
            'email',
            'phoneNumber',
            'employedFrom',
            'employedTo',
            'role'
        ]  
        read_only_fields = ('id', 'businessId', 'employedFrom')

class EmployeeCreateSerializer(serializers.ModelSerializer):
    # business_id should not be required (unlike it is specified in the YAML) because a superadmin needs to be able to
    # create a business that requires an employee with an owner role to be assigned to it.
    # But how can a superadmin create an owner, if one must always belong to a business (before the business exists)?
    # This solves that bootstrap problem.
    businessId = serializers.UUIDField(source='business_id', required=False, allow_null=True)

    password = serializers.CharField(write_only=True)
    firstName = serializers.CharField(source='first_name')
    lastName = serializers.CharField(source='last_name')
    phoneNumber = serializers.CharField(source='phone_number')
    employedFrom = serializers.DateField(source='employed_from')
    employedTo = serializers.DateField(source='employed_to', required=False, allow_null=True)

    class Meta:
        model = Employee
        fields = ('businessId', 'username', 'password', 'firstName', 'lastName', 'email', 'phoneNumber', 'employedFrom', 'employedTo', 'role')

    def create(self, validated_data):
        password = validated_data.pop('password')
        employee = Employee(**validated_data)
        employee.set_password(password)
        employee.save()
        return employee