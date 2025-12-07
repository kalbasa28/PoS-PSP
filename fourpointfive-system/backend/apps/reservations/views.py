import json
from datetime import datetime
from django.db.models import Q
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from apps.authentication.decorators import require_auth
from .models import Reservation, Customer
from apps.employees.models import Employee
from apps.discounts.models import Discount
from .serializers import (
    ReservationSerializer,
    CreateReservationSerializer,
    UpdateReservationSerializer
)
from .sms_service import send_sms


@api_view(['POST', 'GET'])
@require_auth
def reservations(request):
    if request.method == 'POST':
        serializer = CreateReservationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        employee = request.employee
        
        if employee.role != 'superadmin' and str(employee.business_id) != str(data['business_id']):
            return Response(
                {'detail': 'Cannot create reservation for another business'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            assigned_employee = Employee.objects.get(id=data['employeeId'])
        except Employee.DoesNotExist:
            return Response(
                {'detail': 'Employee not found'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        discount = None
        if data.get('discountCode'):
            try:
                discount = Discount.objects.get(
                    discount_code=data['discountCode'],
                    business_id=data['business_id']
                )
            except Discount.DoesNotExist:
                return Response(
                    {'detail': 'Invalid discount code'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        reservation = Reservation.objects.create(
            business_id=data['business_id'],
            employee=assigned_employee,
            booked_for=data['bookedFor'],
            service=data['service'],
            serviceId=data.get('serviceId'),
            customer_name=data['customerName'],
            customer_email=data.get('customerEmail', ''),
            customer_phone_num=data['customerPhoneNum'],
            service_price=data.get('servicePrice'),
            discount=discount,
            notes=data.get('notes', ''),
            status='Pending',
            sms_verified='VerificationPending'
        )
        
        if data.get('sendSms', True):
            message = f"Reservation confirmed for {data['service']} on {data['bookedFor'].strftime('%Y-%m-%d %H:%M')}"
            send_sms(data['customerPhoneNum'], message)
        
        serializer = ReservationSerializer(reservation)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    elif request.method == 'GET':
        employee = request.employee
        queryset = Reservation.objects.all()
        
        if employee.role != 'superadmin':
            queryset = queryset.filter(business_id=employee.business_id)
        
        business_id = request.query_params.get('business_id')
        if business_id:
            queryset = queryset.filter(business_id=business_id)
        
        employee_id = request.query_params.get('employee_id')
        if employee_id:
            queryset = queryset.filter(employee_id=employee_id)
        
        res_status = request.query_params.get('status')
        if res_status:
            queryset = queryset.filter(status=res_status)
        
        from_date = request.query_params.get('from_date')
        if from_date:
            queryset = queryset.filter(booked_for__gte=from_date)
        
        to_date = request.query_params.get('to_date')
        if to_date:
            queryset = queryset.filter(booked_for__lte=to_date)
        
        customer_name = request.query_params.get('customerName')
        if customer_name:
            queryset = queryset.filter(customer_name__icontains=customer_name)
        
        customer_phone = request.query_params.get('customerPhone')
        if customer_phone:
            queryset = queryset.filter(customer_phone_num__icontains=customer_phone)
        
        service_id = request.query_params.get('serviceId')
        if service_id:
            queryset = queryset.filter(serviceId=service_id)
        
        sms_verified = request.query_params.get('smsVerified')
        if sms_verified:
            queryset = queryset.filter(sms_verified=sms_verified)
        
        sort_by = request.query_params.get('sortBy', 'bookedFor')
        sort_order = request.query_params.get('sortOrder', 'asc')
        
        field_mapping = {
            'bookedFor': 'booked_for',
            'booketAt': 'booked_at',
            'service': 'service',
            'servicePrice': 'service_price'
        }
        
        db_field = field_mapping.get(sort_by, 'booked_for')
        if sort_order == 'desc':
            db_field = f'-{db_field}'
        
        queryset = queryset.order_by(db_field)
        
        limit = int(request.query_params.get('limit', 20))
        offset = int(request.query_params.get('offset', 0))
        
        total = queryset.count()
        items = queryset[offset:offset + limit]
        
        serializer = ReservationSerializer(items, many=True)
        
        return Response({
            'meta': {
                'limit': limit,
                'offset': offset,
                'total': total,
                'returned': len(items)
            },
            'items': serializer.data
        })


@api_view(['GET', 'PATCH', 'DELETE'])
@require_auth
def reservation_detail(request, reservation_id):
    employee = request.employee
    
    try:
        reservation = Reservation.objects.get(id=reservation_id)
    except Reservation.DoesNotExist:
        return Response(
            {'detail': 'Reservation not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(reservation.business_id):
        return Response(
            {'detail': 'Cannot access reservation from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if request.method == 'GET':
        serializer = ReservationSerializer(reservation)
        return Response(serializer.data)
    
    elif request.method == 'PATCH':
        serializer = UpdateReservationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        old_booked_for = reservation.booked_for
        
        if 'service' in data:
            reservation.service = data['service']
        if 'serviceId' in data:
            reservation.serviceId = data['serviceId']
        if 'customerName' in data:
            reservation.customer_name = data['customerName']
        if 'customerEmail' in data:
            reservation.customer_email = data['customerEmail']
        if 'customerPhoneNum' in data:
            reservation.customer_phone_num = data['customerPhoneNum']
        if 'bookedFor' in data:
            reservation.booked_for = data['bookedFor']
        if 'employeeId' in data:
            try:
                new_employee = Employee.objects.get(id=data['employeeId'])
                reservation.employee = new_employee
            except Employee.DoesNotExist:
                return Response(
                    {'detail': 'Employee not found'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        if 'servicePrice' in data:
            reservation.service_price = data['servicePrice']
        if 'notes' in data:
            reservation.notes = data['notes']
        
        reservation.save()
        
        if data.get('sendSms', False) and 'bookedFor' in data and old_booked_for != reservation.booked_for:
            message = f"Reservation updated. New time: {reservation.booked_for.strftime('%Y-%m-%d %H:%M')}"
            send_sms(reservation.customer_phone_num, message)
        
        serializer = ReservationSerializer(reservation)
        return Response(serializer.data)
    
    elif request.method == 'DELETE':
        reservation.status = 'Cancelled'
        reservation.save()
        
        message = f"Your reservation for {reservation.service} has been cancelled"
        send_sms(reservation.customer_phone_num, message)
        
        serializer = ReservationSerializer(reservation)
        return Response(serializer.data)


@api_view(['POST'])
@require_auth
def complete_reservation(request, reservation_id):
    employee = request.employee
    
    try:
        reservation = Reservation.objects.get(id=reservation_id)
    except Reservation.DoesNotExist:
        return Response(
            {'detail': 'Reservation not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(reservation.business_id):
        return Response(
            {'detail': 'Cannot access reservation from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    reservation.status = 'Completed'
    reservation.save()
    
    serializer = ReservationSerializer(reservation)
    return Response(serializer.data)


@api_view(['POST'])
@require_auth
def mark_no_show(request, reservation_id):
    employee = request.employee
    
    try:
        reservation = Reservation.objects.get(id=reservation_id)
    except Reservation.DoesNotExist:
        return Response(
            {'detail': 'Reservation not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(reservation.business_id):
        return Response(
            {'detail': 'Cannot access reservation from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    reservation.status = 'NoShow'
    reservation.save()
    
    serializer = ReservationSerializer(reservation)
    return Response(serializer.data)