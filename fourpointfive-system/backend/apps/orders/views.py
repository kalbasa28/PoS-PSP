import structlog
from decimal import Decimal
from datetime import datetime
from django.db import transaction
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from apps.authentication.decorators import require_auth, require_min_role
from .models import Order, OrderItem
from apps.discounts.models import Discount
from apps.taxes.models import Tax, ServiceChargeConfig
from apps.inventory.models import ItemInventory, ItemVariation
from apps.payments.models import Payment, Receipt
from apps.businesses.models import BusinessInfo
from .serializers import (
    OrderSerializer,
    CreateOrderSerializer,
    UpdateOrderSerializer,
    AddOrderItemSerializer,
    UpdateOrderItemSerializer,
    CreatePaymentSerializer,
    RefundRequestSerializer
)
from apps.payments.serializers import ReceiptSerializer

# Perhaps the location should be hashed in logs
log = structlog.get_logger(__name__)

@api_view(['POST', 'GET'])
@require_auth
def orders(request):
    if request.method == 'POST':
        serializer = CreateOrderSerializer(data=request.data)
        if not serializer.is_valid():
            log.warning(
                "order_create_validation_failed",
                errors=serializer.errors,
            )

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        employee = request.employee
        
        if employee.role != 'superadmin' and str(employee.business_id) != str(data['businessId']):
            log.warning(
                "order_create_forbidden_cross_business",
                employee_id=str(employee.id),
                employee_business_id=str(employee.business_id),
                requested_business_id=str(data["businessId"]),
                role=employee.role,
            )

            return Response(
                {'detail': 'Cannot create order for another business'},
                status=status.HTTP_403_FORBIDDEN
            )

        discount = None
        if data.get('discountCode'):
            try:
                discount = Discount.objects.get(
                    discount_code=data['discountCode'],
                    business_id=data['businessId'],
                    scope='order'
                )
                if discount.expiration and discount.expiration < timezone.now():
                    log.warning(
                        "order_create_discount_expired",
                        business_id=str(data["businessId"]),
                        discount_code=data["discountCode"],
                    )

                    return Response(
                        {'detail': 'Discount code has expired'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            except Discount.DoesNotExist:
                log.warning(
                    "order_create_invalid_discount_code",
                    business_id=str(data["businessId"]),
                    discount_code=data["discountCode"],
                )

                return Response(
                    {'detail': 'Invalid discount code'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        order = Order.objects.create(
            business_id=data['businessId'],
            status='Unpaid',
            discount=discount,
            table=data.get('table'),
            location=data.get('location'),
            subtotal=Decimal('0.00'),
            total_due=Decimal('0.00'),
            total_paid=Decimal('0.00'),
            order_closed=False
        )

        log.info(
            "order_created",
            order_id=str(order.id),
            business_id=str(order.business_id),
            created_by_employee_id=str(employee.id),
            role=employee.role,
            has_discount=bool(discount),
            table=order.table,
            location=order.location,
        )
        
        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    elif request.method == 'GET':
        employee = request.employee
        queryset = Order.objects.all()
        
        if employee.role != 'superadmin':
            queryset = queryset.filter(business_id=employee.business_id)
        
        business_id = request.query_params.get('businessId')
        if business_id:
            queryset = queryset.filter(business_id=business_id)
        
        order_status = request.query_params.get('status')
        if order_status:
            queryset = queryset.filter(status=order_status)
        
        location = request.query_params.get('location')
        if location:
            queryset = queryset.filter(location__icontains=location)
        
        table = request.query_params.get('table')
        if table:
            queryset = queryset.filter(table=table)
        
        from_date = request.query_params.get('from_date')
        if from_date:
            queryset = queryset.filter(created_at__gte=from_date)
        
        to_date = request.query_params.get('to_date')
        if to_date:
            queryset = queryset.filter(created_at__lte=to_date)
        
        min_total = request.query_params.get('min_total')
        if min_total:
            queryset = queryset.filter(total_due__gte=Decimal(min_total))
        
        max_total = request.query_params.get('max_total')
        if max_total:
            queryset = queryset.filter(total_due__lte=Decimal(max_total))
        
        sort_by = request.query_params.get('sortBy', 'createdAt')
        sort_order = request.query_params.get('sortOrder', 'desc')
        
        field_mapping = {
            'createdAt': 'created_at',
            'closedAt': 'closed_at',
            'totalDue': 'total_due',
            'status': 'status'
        }
        
        db_field = field_mapping.get(sort_by, 'created_at')
        if sort_order == 'desc':
            db_field = f'-{db_field}'
        
        queryset = queryset.order_by(db_field)
        
        limit = int(request.query_params.get('limit', 20))
        offset = int(request.query_params.get('offset', 0))
        
        total = queryset.count()
        items = queryset[offset:offset + limit]
        
        serializer = OrderSerializer(items, many=True)

        log.info(
            "orders_listed",
            employee_id=str(employee.id),
            business_id=str(employee.business_id),
            role=employee.role,
            total=total,
            returned=len(items),
            limit=limit,
            offset=offset,
            filters={
                "businessId": request.query_params.get("businessId"),
                "status": request.query_params.get("status"),
                "location": bool(request.query_params.get("location")),
                "table": request.query_params.get("table"),
                "from_date": request.query_params.get("from_date"),
                "to_date": request.query_params.get("to_date"),
                "min_total": request.query_params.get("min_total"),
                "max_total": request.query_params.get("max_total"),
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
def order_detail(request, order_id):
    employee = request.employee
    
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        log.warning(
            "order_not_found",
            order_id=str(order_id),
            employee_id=str(employee.id),
            action="order_detail",
        )

        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        log.warning(
            "order_access_forbidden_cross_business",
            order_id=str(order.id),
            employee_id=str(employee.id),
            employee_business_id=str(employee.business_id),
            order_business_id=str(order.business_id),
            action="order_detail",
        )

        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if request.method == 'GET':
        serializer = OrderSerializer(order)
        return Response(serializer.data)
    
    elif request.method == 'PATCH':
        if order.status != 'Unpaid':
            log.warning(
                "order_update_conflict_closed_cannot_modify",
                order_id=str(order.id),
                status=order.status,
            )

            return Response(
                {'detail': 'Order is closed, cannot modify'},
                status=status.HTTP_409_CONFLICT
            )
        
        serializer = UpdateOrderSerializer(data=request.data)
        if not serializer.is_valid():
            log.warning(
                "order_update_validation_failed",
                order_id=str(order.id),
                errors=serializer.errors,
            )

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
        if 'table' in data:
            order.table = data['table']
        
        if 'location' in data:
            order.location = data['location']
        
        if 'discountCode' in data:
            if data['discountCode']:
                try:
                    discount = Discount.objects.get(
                        discount_code=data['discountCode'],
                        business_id=order.business_id,
                        scope='order'
                    )
                    if discount.expiration and discount.expiration < timezone.now():
                        log.warning(
                            "order_update_discount_expired",
                            order_id=str(order.id),
                            business_id=str(order.business_id),
                            discount_code=data["discountCode"],
                        )

                        return Response(
                            {'detail': 'Discount code has expired'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
                    order.discount = discount
                except Discount.DoesNotExist:
                    log.warning(
                        "order_update_invalid_discount_code",
                        order_id=str(order.id),
                        business_id=str(order.business_id),
                        discount_code=data["discountCode"],
                    )

                    return Response(
                        {'detail': 'Invalid discount code'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            else:
                order.discount = None
        
        if 'tips' in data:
            order.tips = data['tips']
        
        if 'serviceChargeId' in data:
            if data['serviceChargeId']:
                try:
                    service_charge = ServiceChargeConfig.objects.get(
                        id=data['serviceChargeId'],
                        business_id=order.business_id,
                        is_active=True
                    )
                    order.service_charge_config = service_charge
                except ServiceChargeConfig.DoesNotExist:
                    log.warning(
                        "order_update_invalid_service_charge_config",
                        order_id=str(order.id),
                        business_id=str(order.business_id),
                        service_charge_id=str(data.get("serviceChargeId")),
                    )

                    return Response(
                        {'detail': 'Invalid service charge configuration'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            else:
                order.service_charge_config = None
        
        _recalculate_order_totals(order)
        order.save()

        log.info(
            "order_updated",
            order_id=str(order.id),
            business_id=str(order.business_id),
            updated_fields=list(data.keys()),
            updated_by_employee_id=str(employee.id),
        )
        
        serializer = OrderSerializer(order)
        return Response(serializer.data)
    
    elif request.method == 'DELETE':
        if order.status != 'Unpaid':
            log.warning(
                "order_cancel_conflict_not_unpaid_cannot_cancel_or_closed",
                order_id=str(order.id),
                status=order.status
            )

            return Response(
                {'detail': 'Cannot cancel paid or closed order'},
                status=status.HTTP_409_CONFLICT
            )
        
        for item in order.order_items.all():
            if item.inventory:
                item.inventory.quantity_reserved -= item.quantity
                item.inventory.save()
        
        order.status = 'Cancelled'
        order.order_closed = True
        order.closed_at = timezone.now()
        order.save()

        log.info(
            "order_cancelled",
            order_id=str(order.id),
            business_id=str(order.business_id),
            cancelled_by_employee_id=str(employee.id),
        )
        
        serializer = OrderSerializer(order)
        return Response(serializer.data)


@api_view(['POST'])
@require_auth
def add_order_item(request, order_id):
    employee = request.employee
    
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        log.warning(
            "order_not_found",
            order_id=str(order_id),
            employee_id=str(employee.id),
            action="add_item",
        )

        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        log.warning(
            "order_access_forbidden_cross_business",
            order_id=str(order.id),
            employee_id=str(employee.id),
            employee_business_id=str(employee.business_id),
            order_business_id=str(order.business_id),
            action="add_item",
        )

        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if order.status != 'Unpaid':
        log.warning(
            "order_item_add_conflict_closed_cannot_add_items",
            order_id=str(order.id),
            status=order.status
        )

        return Response(
            {'detail': 'Order is closed, cannot add items'},
            status=status.HTTP_409_CONFLICT
        )
    
    serializer = AddOrderItemSerializer(data=request.data)
    if not serializer.is_valid():
        log.warning(
            "order_item_add_validation_failed",
            order_id=str(order.id),
            errors=serializer.errors
        )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    
    inventory = None
    if data.get('inventoryId'):
        try:
            inventory = ItemInventory.objects.get(id=data['inventoryId'])
            if inventory.quantity_usable < data['quantity']:
                log.warning(
                    "order_item_add_insufficient_inventory",
                    order_id=str(order.id),
                    inventory_id=str(inventory.id),
                    requested_qty=int(data["quantity"]),
                    quantity_usable=int(inventory.quantity_usable),
                )

                return Response(
                    {'detail': 'Insufficient inventory'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except ItemInventory.DoesNotExist:
            log.warning(
                "order_item_add_inventory_not_found",
                order_id=str(order.id),
                inventory_id=str(data.get("inventoryId")),
            )

            return Response(
                {'detail': 'Inventory not found'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    variation = None
    if data.get('variationId'):
        try:
            variation = ItemVariation.objects.get(id=data['variationId'])
        except ItemVariation.DoesNotExist:
            log.warning(
                "order_item_add_variation_not_found",
                order_id=str(order.id),
                variation_id=str(data.get("variationId")),
            )

            return Response(
                {'detail': 'Variation not found'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    discount = None
    if data.get('discountCode'):
        try:
            discount = Discount.objects.get(
                discount_code=data['discountCode'],
                business_id=order.business_id,
                scope='item'
            )
            if discount.expiration and discount.expiration < timezone.now():
                log.warning(
                    "order_item_add_discount_expired",
                    order_id=str(order.id),
                    discount_code=data["discountCode"],
                )

                return Response(
                    {'detail': 'Discount code has expired'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except Discount.DoesNotExist:
            log.warning(
                "order_item_add_invalid_discount_code",
                order_id=str(order.id),
                business_id=str(order.business_id),
                discount_code=data["discountCode"],
            )

            return Response(
                {'detail': 'Invalid discount code'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    with transaction.atomic():
        order_item = OrderItem.objects.create(
            order=order,
            inventory=inventory,
            product_name=data['productName'],
            unit_price=data['unitPrice'],
            quantity=data['quantity'],
            discount=discount,
            item_var=variation,
            tax_total=Decimal('0.00'),
            line_total=Decimal('0.00'),
            version=1
        )
        
        if inventory:
            inventory.quantity_reserved += data['quantity']
            inventory.save()
        
        _recalculate_item_totals(order_item)
        order_item.save()
        
        _recalculate_order_totals(order)
        order.save()
    
    from .serializers import OrderItemSerializer
    serializer = OrderItemSerializer(order_item)

    log.info(
        "order_item_added",
        order_id=str(order.id),
        order_item_id=str(order_item.id),
        business_id=str(order.business_id),
        added_by_employee_id=str(employee.id),
        quantity=int(order_item.quantity),
        inventory_id=str(getattr(order_item.inventory, "id", "")) or None,
        has_discount=bool(order_item.discount),
        has_variation=bool(order_item.item_var),
    )

    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['PATCH', 'DELETE'])
@require_auth
def order_item_detail(request, order_id, item_id):
    employee = request.employee
    
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        log.warning(
            "order_not_found",
            order_id=str(order_id),
            employee_id=str(employee.id),
            action="order_item_detail",
        )

        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        log.warning(
            "order_access_forbidden_cross_business",
            order_id=str(order.id),
            employee_id=str(employee.id),
            employee_business_id=str(employee.business_id),
            order_business_id=str(order.business_id),
            action="order_item_detail",
        )

        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if order.status != 'Unpaid':
        log.warning(
            "order_item_modify_conflict_closed_cannot_modify",
            order_id=str(order.id),
            status=order.status,
            employee_id=str(employee.id),
        )

        return Response(
            {'detail': 'Order is closed, cannot modify items'},
            status=status.HTTP_409_CONFLICT
        )
    
    try:
        order_item = OrderItem.objects.get(id=item_id, order=order)
    except OrderItem.DoesNotExist:
        log.warning(
            "order_item_not_found",
            order_id=str(order.id),
            item_id=str(item_id),
            employee_id=str(employee.id),
        )

        return Response(
            {'detail': 'Order item not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if request.method == 'PATCH':
        serializer = UpdateOrderItemSerializer(data=request.data)
        if not serializer.is_valid():
            log.warning(
                "order_item_update_validation_failed",
                order_id=str(order.id),
                item_id=str(order_item.id),
                errors=serializer.errors,
            )

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data

        print("PATCH DATA: ", data) # is this really needed?
        
        with transaction.atomic():
            if 'quantity' in data:
                old_quantity = order_item.quantity
                new_quantity = data['quantity']
                
                if order_item.inventory:
                    quantity_diff = new_quantity - old_quantity
                    if quantity_diff > 0 and order_item.inventory.quantity_usable < quantity_diff:
                        log.warning(
                            "order_item_update_insufficient_inventory",
                            order_id=str(order.id),
                            item_id=str(order_item.id),
                            inventory_id=str(order_item.inventory.id),
                            quantity_diff=int(quantity_diff),
                            quantity_usable=int(order_item.inventory.quantity_usable),
                        )

                        return Response(
                            {'detail': 'Insufficient inventory'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
                    order_item.inventory.quantity_reserved += quantity_diff
                    order_item.inventory.save()
                
                order_item.quantity = new_quantity
            
            if 'discountCode' in data:
                if data['discountCode']:
                    try:
                        discount = Discount.objects.get(
                            discount_code=data['discountCode'],
                            business_id=order.business_id,
                            scope='item'
                        )
                        if discount.expiration and discount.expiration < timezone.now():
                            log.warning(
                                "order_item_update_discount_expired",
                                order_id=str(order.id),
                                item_id=str(order_item.id),
                                discount_code=data["discountCode"],
                            )

                            return Response(
                                {'detail': 'Discount code has expired'},
                                status=status.HTTP_400_BAD_REQUEST
                            )
                        order_item.discount = discount
                    except Discount.DoesNotExist:
                        log.warning(
                            "order_item_update_invalid_discount_code",
                            order_id=str(order.id),
                            item_id=str(order_item.id),
                            discount_code=data["discountCode"]
                        )

                        return Response(
                            {'detail': 'Invalid discount code'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
                else:
                    order_item.discount = None

            if 'appliedTaxes' in data:
                tax_ids = [t['id'] for t in data['appliedTaxes']]
                taxes = Tax.objects.filter(id__in=tax_ids, business_id=order.business_id)
                order_item.applied_taxes.set(taxes)
            
            _recalculate_item_totals(order_item)
            order_item.save()

            log.info(
                "order_item_updated",
                order_id=str(order.id),
                item_id=str(order_item.id),
                business_id=str(order.business_id),
                updated_by_employee_id=str(employee.id),
                updated_fields=list(data.keys()),
            )
            
            _recalculate_order_totals(order)
            order.save()
        
        from .serializers import OrderItemSerializer
        serializer = OrderItemSerializer(order_item)
        return Response(serializer.data)
    
    elif request.method == 'DELETE':
        deleted_item_id = str(order_item.id)
        deleted_inventory_id = str(order_item.inventory.id) if order_item.inventory else None
        deleted_quantity = int(order_item.quantity)

        with transaction.atomic():
            if order_item.inventory:
                order_item.inventory.quantity_reserved -= order_item.quantity
                order_item.inventory.save()
            
            order_item.delete()
            
            _recalculate_order_totals(order)
            order.save()

            log.info(
                "order_item_deleted",
                order_id=str(order.id),
                business_id=str(order.business_id),
                deleted_by_employee_id=str(employee.id),
                item_id=deleted_item_id,
                inventory_id=deleted_inventory_id,
                quantity=deleted_quantity,
            )
        
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
@require_auth
def create_payment(request, order_id):
    employee = request.employee
    
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        log.warning(
            "order_not_found",
            order_id=str(order_id),
            employee_id=str(employee.id),
            action="create_payment"
        )

        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        log.warning(
            "order_access_forbidden_cross_business",
            order_id=str(order.id),
            employee_id=str(employee.id),
            employee_business_id=str(employee.business_id),
            order_business_id=str(order.business_id),
            action="create_payment",
        )

        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if order.status != 'Unpaid':
        log.warning(
            "payment_create_conflict_order_already_closed",
            order_id=str(order.id),
            status=order.status,
        )

        return Response(
            {'detail': 'Order is already closed'},
            status=status.HTTP_409_CONFLICT
        )
    
    serializer = CreatePaymentSerializer(data=request.data)
    if not serializer.is_valid():
        log.warning(
            "payment_create_validation_failed",
            order_id=str(order.id),
            errors=serializer.errors,
        )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    
    if data['amount'] <= 0:
        log.warning(
            "payment_create_non_positive_amount",
            order_id=str(order.id),
            amount=str(data["amount"]),
        )

        return Response(
            {'detail': 'Payment amount must be greater than 0'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if order.total_paid + data['amount'] > order.total_due:
        log.warning(
            "payment_create_exceeds_remaining_balance",
            order_id=str(order.id),
            amount=str(data["amount"]),
            total_paid=str(order.total_paid),
            total_due=str(order.total_due),
        )

        return Response(
            {'detail': 'Payment exceeds remaining balance'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    with transaction.atomic():
        payment = Payment.objects.create(
            order=order,
            amount=data['amount'],
            payment_method=data['paymentMethod'],
            currency=data['currency'],
            status='captured',
            payment_intent_id=f"pi_{order.id}_{timezone.now().timestamp()}"
        )
        
        order.total_paid += data['amount']

        log.info(
            "payment_created",
            payment_id=str(payment.id),
            order_id=str(order.id),
            business_id=str(order.business_id),
            created_by_employee_id=str(employee.id),
            amount=str(payment.amount),
            payment_method=payment.payment_method,
            currency=payment.currency,
        )
        
        if order.total_paid >= order.total_due:
            order.status = 'Paid'
            order.order_closed = True
            order.closed_at = timezone.now()
            
            for item in order.order_items.all():
                if item.inventory:
                    item.inventory.quantity_reserved -= item.quantity
                    item.inventory.quantity_usable -= item.quantity
                    item.inventory.save()
        
        order.save()

        if order.status == "Paid":
            log.info(
                "order_paid_and_closed",
                order_id=str(order.id),
                business_id=str(order.business_id),
                closed_at=order.closed_at.isoformat() if order.closed_at else None,
                total_due=str(order.total_due),
                total_paid=str(order.total_paid),
            )
    
    from apps.payments.serializers import PaymentSerializer
    serializer = PaymentSerializer(payment)
    return Response(serializer.data)


@api_view(['POST'])
@require_min_role('manager')
def refund_payment(request, order_id):
    employee = request.employee
    
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        log.warning(
            "order_not_found",
            order_id=str(order_id),
            employee_id=str(employee.id),
            action="refund",
        )

        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        log.warning(
            "order_access_forbidden_cross_business",
            order_id=str(order.id),
            employee_id=str(employee.id),
            employee_business_id=str(employee.business_id),
            order_business_id=str(order.business_id),
            action="refund",
        )

        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if order.status != 'Paid':
        log.warning(
            "refund_conflict_not_paid",
            order_id=str(order.id),
            status=order.status
        )

        return Response(
            {'detail': 'Only paid orders can be refunded'},
            status=status.HTTP_409_CONFLICT
        )
    
    serializer = RefundRequestSerializer(data=request.data)
    if not serializer.is_valid():
        log.warning(
            "refund_validation_failed",
            order_id=str(order.id),
            errors=serializer.errors,
        )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    
    if data['amount'] > order.total_paid:
        log.warning(
            "refund_amount_exceeds_paid",
            order_id=str(order.id),
            amount=str(data["amount"]),
            total_paid=str(order.total_paid),
        )

        return Response(
            {'detail': 'Refund amount exceeds paid amount'},
            status=status.HTTP_409_CONFLICT
        )
    
    with transaction.atomic():
        payment_id = data.get('paymentId')
        if payment_id:
            try:
                payment = Payment.objects.get(id=payment_id, order=order)
                payment.refund_id = f"re_{payment.id}_{timezone.now().timestamp()}"
                payment.status = 'refunded'
                payment.save()
            except Payment.DoesNotExist:
                log.warning(
                    "refund_payment_not_found",
                    order_id=str(order.id),
                    payment_id=str(payment_id),
                )

                return Response(
                    {'detail': 'Payment not found'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        refunded_so_far = sum(
            p.amount for p in order.payments.filter(status='refunded')
        )
        
        if refunded_so_far >= order.total_paid:
            order.status = 'Refunded'
        else:
            order.status = 'AwaitingRefund'
        
        order.save()

        log.info(
            "refund_processed",
            order_id=str(order.id),
            business_id=str(order.business_id),
            processed_by_employee_id=str(employee.id),
            amount=str(data["amount"]),
            payment_id=str(payment_id) if payment_id else None,
            new_status=order.status,
            reason=data.get("reason") or None,
        )
    
    return Response({
        'refundedAmount': float(data['amount']),
        'refundID': payment.refund_id if payment_id else f"re_{order.id}_{timezone.now().timestamp()}"
    })


@api_view(['GET'])
@require_auth
def get_receipt(request, order_id):
    employee = request.employee
    
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        log.warning(
            "order_not_found",
            order_id=str(order_id),
            employee_id=str(employee.id),
            action="get_receipt",
        )

        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        log.warning(
            "order_access_forbidden_cross_business",
            order_id=str(order.id),
            employee_id=str(employee.id),
            employee_business_id=str(employee.business_id),
            order_business_id=str(order.business_id),
            action="get_receipt",
        )

        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if order.status not in ['Paid', 'Refunded', 'AwaitingRefund']:
        log.warning(
            "receipt_unavailable_closed_order",
            order_id=str(order.id),
            status=order.status,
        )

        return Response(
            {'detail': 'Receipt only available for closed orders'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        business = BusinessInfo.objects.get(id=order.business_id)
    except BusinessInfo.DoesNotExist:
        log.warning(
            "receipt_business_not_found",
            order_id=str(order.id),
            business_id=str(order.business_id)
        )

        business = None
    
    receipt, created = Receipt.objects.get_or_create(
        defaults={'business': business, 'issued_at': timezone.now()}
    )
    
    if created or order not in receipt.orders.all():
        receipt.orders.add(order)
        if order.tips > 0:
            tips_list = receipt.tips if isinstance(receipt.tips, list) else []
            tips_list.append(float(order.tips))
            receipt.tips = tips_list
        receipt.save()
    
    serializer = ReceiptSerializer(receipt)

    log.info(
        "receipt_returned",
        receipt_id=str(receipt.id),
        order_id=str(order.id),
        business_id=str(order.business_id),
        created=bool(created),
    )

    return Response(serializer.data)


def _recalculate_item_totals(order_item):
    base_price = order_item.unit_price
    
    if order_item.item_var:
        base_price += order_item.item_var.priceDelta
    
    item_subtotal = base_price * order_item.quantity
    
    discount_amount = Decimal('0.00')
    if order_item.discount:
        discount_amount = item_subtotal * (Decimal(order_item.discount.percentage) / Decimal('100'))
    
    after_discount = item_subtotal - discount_amount
    
    tax_total = Decimal('0.00')
    for tax in order_item.applied_taxes.all():
        tax_total += after_discount * (tax.rate / Decimal('100'))
    
    order_item.tax_total = tax_total
    order_item.line_total = after_discount + tax_total


def _recalculate_order_totals(order):
    subtotal = sum(item.line_total for item in order.order_items.all())
    order.subtotal = subtotal
    
    order_discount_amount = Decimal('0.00')
    if order.discount:
        order_discount_amount = subtotal * (Decimal(order.discount.percentage) / Decimal('100'))
    
    after_discount = subtotal - order_discount_amount
    
    service_charge_amount = Decimal('0.00')
    if order.service_charge_config:
        service_charge_amount = after_discount * (order.service_charge_config.percentage / Decimal('100'))
    
    order.service_charge = service_charge_amount
    
    order.total_due = after_discount + service_charge_amount + order.tips

@api_view(['GET'])
@require_auth
def list_available_items(request):
    employee = request.employee
    
    queryset = ItemInventory.objects.filter(quantity_usable__gt=0)

    business_id = request.query_params.get('businessId')
    if business_id:
        pass  # Add business filtering if needed

    name = request.query_params.get('name')
    if name:
        queryset = queryset.filter(product_name__icontains=name)

    limit = int(request.query_params.get('limit', 20))
    offset = int(request.query_params.get('offset', 0))

    total = queryset.count()
    items = queryset[offset:offset + limit]

    result_items = []
    for inventory in items:
        result_items.append({
            'id': str(inventory.id),
            'productName': inventory.product_name,
            'unitPrice': float(inventory.unit_price),
            'quantityUsable': inventory.quantity_usable,
            'quantityReserved': inventory.quantity_reserved,
            'unit': inventory.unit,
        })

    log.info(
        "available_items_listed",
        employee_id=str(employee.id),
        business_id=str(employee.business_id),
        total=total,
        returned=len(result_items),
        limit=limit,
        offset=offset,
        name_filter_provided=bool(name),
    )

    return Response({
        'meta': {
            'limit': limit,
            'offset': offset,
            'total': total,
            'returned': len(result_items)
        },
        'items': result_items
    })
