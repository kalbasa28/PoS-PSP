from rest_framework import serializers
from .models import Reservation, Customer
from apps.employees.models import Employee
from apps.discounts.models import Discount


class CustomerSerializer(serializers.ModelSerializer):
    firstName = serializers.CharField(source='first_name', required=False, allow_null=True)
    lastName = serializers.CharField(source='last_name', required=False, allow_null=True)
    
    class Meta:
        model = Customer
        fields = ['id', 'firstName', 'lastName', 'phone', 'email']


class EmployeeBasicSerializer(serializers.ModelSerializer):
    businessId = serializers.UUIDField(source='business_id')
    passwordHash = serializers.CharField(source='password_hash')
    firstName = serializers.CharField(source='first_name')
    lastName = serializers.CharField(source='last_name')
    phoneNumber = serializers.CharField(source='phone_number')
    employedFrom = serializers.DateField(source='employed_from')
    employedTo = serializers.DateField(source='employed_to', required=False, allow_null=True)
    
    class Meta:
        model = Employee
        fields = ['id', 'businessId', 'username', 'passwordHash', 'firstName', 
                  'lastName', 'email', 'phoneNumber', 'employedFrom', 'employedTo', 'role']


class DiscountBasicSerializer(serializers.ModelSerializer):
    businessId = serializers.UUIDField(source='business_id', required=False, allow_null=True)
    discountCode = serializers.CharField(source='discount_code')
    applicableProductIds = serializers.ListField(
        child=serializers.UUIDField(),
        source='applicable_product_ids',
        required=False,
        allow_null=True
    )
    
    class Meta:
        model = Discount
        fields = ['id', 'businessId', 'name', 'percentage', 'discountCode', 
                  'expiration', 'scope', 'applicableProductIds']


class ReservationSerializer(serializers.ModelSerializer):
    businessId = serializers.UUIDField(source='business_id')
    bookedFor = serializers.DateTimeField(source='booked_for')
    smsVerified = serializers.CharField(source='sms_verified')
    bookedAt = serializers.DateTimeField(source='booked_at', read_only=True)
    customerName = serializers.CharField(source='customer_name')
    customerEmail = serializers.EmailField(source='customer_email')
    customerPhoneNum = serializers.CharField(source='customer_phone_num')
    servicePrice = serializers.DecimalField(
        source='service_price', 
        max_digits=10, 
        decimal_places=2, 
        required=False, 
        allow_null=True
    )
    
    customer = CustomerSerializer(read_only=True)
    employee = EmployeeBasicSerializer(read_only=True)
    discount = DiscountBasicSerializer(read_only=True)
    
    class Meta:
        model = Reservation
        fields = [
            'id', 'businessId', 'status', 'customer', 'employee', 'bookedFor',
            'smsVerified', 'notes', 'bookedAt', 'service', 'serviceId',
            'customerName', 'customerEmail', 'customerPhoneNum', 'discount',
            'servicePrice'
        ]
        read_only_fields = ['id', 'bookedAt', 'status', 'smsVerified']


class CreateReservationSerializer(serializers.Serializer):
    business_id = serializers.UUIDField()
    service = serializers.CharField()
    serviceId = serializers.UUIDField(required=False, allow_null=True)
    customerName = serializers.CharField()
    customerEmail = serializers.EmailField(required=False, allow_blank=True)
    customerPhoneNum = serializers.CharField()
    bookedFor = serializers.DateTimeField()
    employeeId = serializers.UUIDField()
    servicePrice = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)
    discountCode = serializers.CharField(required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    sendSms = serializers.BooleanField(default=True)


class UpdateReservationSerializer(serializers.Serializer):
    service = serializers.CharField(required=False)
    serviceId = serializers.UUIDField(required=False, allow_null=True)
    customerName = serializers.CharField(required=False)
    customerEmail = serializers.EmailField(required=False, allow_blank=True)
    customerPhoneNum = serializers.CharField(required=False)
    bookedFor = serializers.DateTimeField(required=False)
    employeeId = serializers.UUIDField(required=False)
    servicePrice = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    sendSms = serializers.BooleanField(default=False)
