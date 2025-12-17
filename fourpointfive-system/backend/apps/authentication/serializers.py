from rest_framework import serializers
from apps.employees.models import Employee

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True, style={'input_type': 'password'})

class EmployeeResponseSerializer(serializers.ModelSerializer):
    business_id = serializers.UUIDField()
    employedFrom = serializers.DateField(source='employed_from')
    employedTo = serializers.DateField(source='employed_to', required=False, allow_null=True)
    # Might be a bad idea to expose the password hash (even if it's just the hash)
    passwordHash = serializers.CharField(source='password_hash', read_only=True)
    firstName = serializers.CharField(source='first_name')
    lastName = serializers.CharField(source='last_name')
    phoneNumber = serializers.CharField(source='phone_number')

    class Meta:
        model = Employee
        fields = [
            'id',
            'business_id',
            'username',
            'passwordHash',
            'firstName',
            'lastName',
            'email',
            'phoneNumber',
            'employedFrom',
            'employedTo',
            'role',
        ]
        read_only_fields = fields

class LoginResponseSerializer(serializers.Serializer):
    token = serializers.CharField(read_only=True)
    employee = EmployeeResponseSerializer(read_only=True)
