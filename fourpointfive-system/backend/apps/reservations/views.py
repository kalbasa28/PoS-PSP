import json
import structlog
import hashlib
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

log = structlog.get_logger(__name__)

@api_view(['POST', 'GET'])
@require_auth
def reservations(request):
    if request.method == 'POST':
        serializer = CreateReservationSerializer(data=request.data)
        if not serializer.is_valid():
            log.warning(
                "reservation_create_validation_failed",
                errors=serializer.errors,
            )

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        employee = request.employee
        
        if employee.role != 'superadmin' and str(employee.business_id) != str(data['business_id']):
            log.warning(
                "reservation_create_forbidden_cross_business",
                employee_id=str(employee.id),
                employee_business_id=str(employee.business_id),
                requested_business_id=str(data["business_id"]),
                role=employee.role,
            )

            return Response(
                {'detail': 'Cannot create reservation for another business'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            assigned_employee = Employee.objects.get(id=data['employeeId'])
        except Employee.DoesNotExist:
            log.warning(
                "reservation_create_assigned_employee_not_found",
                employee_id=str(request.employee.id),
                business_id=str(data["business_id"]),
                assigned_employee_id=str(data.get("employeeId")),
            )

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
                log.warning(
                    "reservation_create_invalid_discount_code",
                    business_id=str(data["business_id"]),
                    discount_code_provided=True,
                )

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

        log.info(
            "reservation_created",
            reservation_id=str(reservation.id),
            business_id=str(reservation.business_id),
            assigned_employee_id=str(assigned_employee.id),
            created_by_employee_id=str(employee.id),
            status=reservation.status,
            booked_for=reservation.booked_for.isoformat(),
            service=reservation.service,
            has_discount=bool(discount),
            send_sms=bool(data.get("sendSms", True)),
            customer_email_provided=bool(data.get("customerEmail")),
            customer_phone_last_4_digits=str(data["customerPhoneNum"])[-4:],
        )
        
        if data.get('sendSms', True):
            message = f"Reservation confirmed for {data['service']} on {data['bookedFor'].strftime('%Y-%m-%d %H:%M')}"
            # This would be useful if we had actually implemented send_sms()
            try:
                send_sms(data['customerPhoneNum'], message)

                log.info(
                    "reservation_sms_sent",
                    reservation_id=str(reservation.id),
                    business_id=str(reservation.business_id),
                    phone_last_4_digits=str(data["customerPhoneNum"])[-4:],
                    sms_type="create_confirmation",
                )
            except Exception:
                log.exception(
                    "reservation_sms_send_failed",
                    reservation_id=str(reservation.id),
                    business_id=str(reservation.business_id),
                    phone_last_4_digits=str(data["customerPhoneNum"])[-4:],
                    sms_type="create_confirmation",
                )
        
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
            'booketAt': 'booked_at', # hmm
            'service': 'service',
            'servicePrice': 'service_price'
        }
        
        db_field = field_mapping.get(sort_by, 'booked_for')
        if sort_order == 'desc':
            db_field = f'-{db_field}'
        
        queryset = queryset.order_by(db_field)

        raw_limit = request.query_params.get('limit', 20)
        raw_offset = request.query_params.get('offset', 0)
        try:
            limit = int(raw_limit)
        except (ValueError, TypeError):
            log.warning("reservations_list_invalid_limit", limit=raw_limit)
            limit = 20
        try:
            offset = int(raw_offset)
        except (ValueError, TypeError):
            log.warning("reservations_list_invalid_offset", offset=raw_offset)
            offset = 0
        if limit < 1 or limit > 100:
            log.warning("reservations_list_limit_out_of_range", limit=limit)
            return Response({"detail": "limit must be between 1 and 100"}, status=status.HTTP_400_BAD_REQUEST)
        if offset < 0:
            log.warning("reservations_list_negative_offset", offset=offset)
            return Response({"detail": "offset must be non-negative"}, status=status.HTTP_400_BAD_REQUEST)
        
        total = queryset.count()
        items = queryset[offset:offset + limit]
        
        serializer = ReservationSerializer(items, many=True)

        log.info(
            "reservations_listed",
            employee_id=str(employee.id),
            business_id=str(employee.business_id),
            role=employee.role,
            total=total,
            returned=len(items),
            limit=limit,
            offset=offset,
            filters={
                "business_id": business_id,
                "employee_id": request.query_params.get("employee_id"),
                "status": request.query_params.get("status"),
                "from_date": request.query_params.get("from_date"),
                "to_date": request.query_params.get("to_date"),
                "customer_name_provided": bool(request.query_params.get("customerName")),
                "customer_phone_provided": bool(request.query_params.get("customerPhone")),
                "service_id": request.query_params.get("serviceId"),
                "sms_verified": request.query_params.get("smsVerified"),
            },
            sort_by=sort_by,
            sort_order=sort_order,
        )
        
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
        log.warning(
            "reservation_not_found",
            reservation_id=str(reservation_id),
            employee_id=str(employee.id),
            business_id=str(employee.business_id),
        )

        return Response(
            {'detail': 'Reservation not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(reservation.business_id):
        log.warning(
            "reservation_access_forbidden_cross_business",
            reservation_id=str(reservation.id),
            employee_id=str(employee.id),
            employee_business_id=str(employee.business_id),
            reservation_business_id=str(reservation.business_id),
        )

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
            log.warning(
                "reservation_update_validation_failed",
                reservation_id=str(reservation.id),
                errors=serializer.errors,
            )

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
                log.warning(
                    "reservation_update_employee_not_found",
                    reservation_id=str(reservation.id),
                    new_employee_id=str(data.get("employeeId")),
                )

                return Response(
                    {'detail': 'Employee not found'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        if 'servicePrice' in data:
            reservation.service_price = data['servicePrice']
        if 'notes' in data:
            reservation.notes = data['notes']
        
        reservation.save()

        log.info(
            "reservation_updated",
            reservation_id=str(reservation.id),
            business_id=str(reservation.business_id),
            updated_fields=list(data.keys()),
            old_booked_for=old_booked_for.isoformat() if old_booked_for else None,
            new_booked_for=reservation.booked_for.isoformat() if reservation.booked_for else None,
            send_sms=bool(data.get("sendSms", False)),
        )
        
        if data.get('sendSms', False) and 'bookedFor' in data and old_booked_for != reservation.booked_for:
            message = f"Reservation updated. New time: {reservation.booked_for.strftime('%Y-%m-%d %H:%M')}"
            # No send_sms() implementation yet
            try:
                send_sms(reservation.customer_phone_num, message)
                log.info(
                    "reservation_sms_sent",
                    reservation_id=str(reservation.id),
                    business_id=str(reservation.business_id),
                    phone_last_4_digits=str(reservation.customer_phone_num)[-4:],
                    sms_type="update_time",
                )
            except Exception:
                log.exception(
                    "reservation_sms_send_failed",
                    reservation_id=str(reservation.id),
                    business_id=str(reservation.business_id),
                    phone_last_4_digits=str(reservation.customer_phone_num)[-4:],
                    sms_type="update_time",
                )
        
        serializer = ReservationSerializer(reservation)
        return Response(serializer.data)
    
    elif request.method == 'DELETE':
        reservation.status = 'Cancelled'
        reservation.save()

        log.info(
            "reservation_cancelled",
            reservation_id=str(reservation.id),
            business_id=str(reservation.business_id),
            cancelled_by_employee_id=str(employee.id),
        )
        
        message = f"Your reservation for {reservation.service} has been cancelled"
        try:
            send_sms(reservation.customer_phone_num, message)
            log.info(
                "reservation_sms_sent",
                reservation_id=str(reservation.id),
                business_id=str(reservation.business_id),
                phone_last_4_digits=str(reservation.customer_phone_num)[-4:],
                sms_type="cancel",
            )
        except Exception:
            log.exception(
                "reservation_sms_send_failed",
                reservation_id=str(reservation.id),
                business_id=str(reservation.business_id),
                phone_last_4_digits=str(reservation.customer_phone_num)[-4:],
                sms_type="cancel",
            )
        
        serializer = ReservationSerializer(reservation)
        return Response(serializer.data)


@api_view(['POST'])
@require_auth
def complete_reservation(request, reservation_id):
    employee = request.employee
    
    try:
        reservation = Reservation.objects.get(id=reservation_id)
    except Reservation.DoesNotExist:
        log.warning(
            "reservation_not_found",
            reservation_id=str(reservation_id),
            employee_id=str(employee.id),
            business_id=str(employee.business_id),
            action="complete",
        )

        return Response(
            {'detail': 'Reservation not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(reservation.business_id):
        log.warning(
            "reservation_access_forbidden_cross_business",
            reservation_id=str(reservation.id),
            employee_id=str(employee.id),
            employee_business_id=str(employee.business_id),
            reservation_business_id=str(reservation.business_id),
            action="complete",
        )

        return Response(
            {'detail': 'Cannot access reservation from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    reservation.status = 'Completed'
    reservation.save()

    log.info(
        "reservation_completed",
        reservation_id=str(reservation.id),
        business_id=str(reservation.business_id),
        completed_by_employee_id=str(employee.id),
    )
    
    serializer = ReservationSerializer(reservation)
    return Response(serializer.data)


@api_view(['POST'])
@require_auth
def mark_no_show(request, reservation_id):
    employee = request.employee
    
    try:
        reservation = Reservation.objects.get(id=reservation_id)
    except Reservation.DoesNotExist:
        log.warning(
            "reservation_not_found",
            reservation_id=str(reservation_id),
            employee_id=str(employee.id),
            business_id=str(employee.business_id),
            action="mark_no_show",
        )

        return Response(
            {'detail': 'Reservation not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(reservation.business_id):
        log.warning(
            "reservation_access_forbidden_cross_business",
            reservation_id=str(reservation.id),
            employee_id=str(employee.id),
            employee_business_id=str(employee.business_id),
            reservation_business_id=str(reservation.business_id),
            action="mark_no_show",
        )

        return Response(
            {'detail': 'Cannot access reservation from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    reservation.status = 'NoShow'
    reservation.save()

    log.info(
        "reservation_marked_no_show",
        reservation_id=str(reservation.id),
        business_id=str(reservation.business_id),
        marked_by_employee_id=str(employee.id),
    )
    
    serializer = ReservationSerializer(reservation)
    return Response(serializer.data)