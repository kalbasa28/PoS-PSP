from decimal import Decimal
from datetime import datetime
from django.db import transaction
from django.shortcuts import redirect
from django.urls import reverse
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
from dotenv import load_dotenv
import stripe
import os

load_dotenv()
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

@api_view(['POST', 'GET'])
@require_auth
def orders(request):
    if request.method == 'POST':
        serializer = CreateOrderSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        employee = request.employee
        
        if employee.role != 'superadmin' and str(employee.business_id) != str(data['business_id']):
            return Response(
                {'detail': 'Cannot create order for another business'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        discount = None
        if data.get('discountCode'):
            try:
                discount = Discount.objects.get(
                    discount_code=data['discountCode'],
                    business_id=data['business_id'],
                    scope='order'
                )
                if discount.expiration and discount.expiration < timezone.now():
                    return Response(
                        {'detail': 'Discount code has expired'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            except Discount.DoesNotExist:
                return Response(
                    {'detail': 'Invalid discount code'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        order = Order.objects.create(
            business_id=data['business_id'],
            status='Unpaid',
            discount=discount,
            table=data.get('table'),
            location=data.get('location'),
            subtotal=Decimal('0.00'),
            total_due=Decimal('0.00'),
            total_paid=Decimal('0.00'),
            order_closed=False
        )
        
        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    elif request.method == 'GET':
        employee = request.employee
        queryset = Order.objects.all()
        
        if employee.role != 'superadmin':
            queryset = queryset.filter(business_id=employee.business_id)
        
        business_id = request.query_params.get('business_id')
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
        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if request.method == 'GET':
        serializer = OrderSerializer(order)
        return Response(serializer.data)
    
    elif request.method == 'PATCH':
        if order.status != 'Unpaid':
            return Response(
                {'detail': 'Order is closed, cannot modify'},
                status=status.HTTP_409_CONFLICT
            )
        
        serializer = UpdateOrderSerializer(data=request.data)
        if not serializer.is_valid():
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
                        return Response(
                            {'detail': 'Discount code has expired'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
                    order.discount = discount
                except Discount.DoesNotExist:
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
                    return Response(
                        {'detail': 'Invalid service charge configuration'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            else:
                order.service_charge_config = None
        
        _recalculate_order_totals(order)
        order.save()
        
        serializer = OrderSerializer(order)
        return Response(serializer.data)
    
    elif request.method == 'DELETE':
        if order.status != 'Unpaid':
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
        
        serializer = OrderSerializer(order)
        return Response(serializer.data)


@api_view(['POST'])
@require_auth
def add_order_item(request, order_id):
    employee = request.employee
    
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if order.status != 'Unpaid':
        return Response(
            {'detail': 'Order is closed, cannot add items'},
            status=status.HTTP_409_CONFLICT
        )
    
    serializer = AddOrderItemSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    
    inventory = None
    if data.get('inventoryId'):
        try:
            inventory = ItemInventory.objects.get(id=data['inventoryId'])
            if inventory.quantity_usable < data['quantity']:
                return Response(
                    {'detail': 'Insufficient inventory'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except ItemInventory.DoesNotExist:
            return Response(
                {'detail': 'Inventory not found'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    variation = None
    if data.get('variationId'):
        try:
            variation = ItemVariation.objects.get(id=data['variationId'])
        except ItemVariation.DoesNotExist:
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
                return Response(
                    {'detail': 'Discount code has expired'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except Discount.DoesNotExist:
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
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['PATCH', 'DELETE'])
@require_auth
def order_item_detail(request, order_id, item_id):
    employee = request.employee
    
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if order.status != 'Unpaid':
        return Response(
            {'detail': 'Order is closed, cannot modify items'},
            status=status.HTTP_409_CONFLICT
        )
    
    try:
        order_item = OrderItem.objects.get(id=item_id, order=order)
    except OrderItem.DoesNotExist:
        return Response(
            {'detail': 'Order item not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if request.method == 'PATCH':
        serializer = UpdateOrderItemSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
        with transaction.atomic():
            if 'quantity' in data:
                old_quantity = order_item.quantity
                new_quantity = data['quantity']
                
                if order_item.inventory:
                    quantity_diff = new_quantity - old_quantity
                    if quantity_diff > 0 and order_item.inventory.quantity_usable < quantity_diff:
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
                            return Response(
                                {'detail': 'Discount code has expired'},
                                status=status.HTTP_400_BAD_REQUEST
                            )
                        order_item.discount = discount
                    except Discount.DoesNotExist:
                        return Response(
                            {'detail': 'Invalid discount code'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
                else:
                    order_item.discount = None
            
            _recalculate_item_totals(order_item)
            order_item.save()
            
            _recalculate_order_totals(order)
            order.save()
        
        from .serializers import OrderItemSerializer
        serializer = OrderItemSerializer(order_item)
        return Response(serializer.data)
    
    elif request.method == 'DELETE':
        with transaction.atomic():
            if order_item.inventory:
                order_item.inventory.quantity_reserved -= order_item.quantity
                order_item.inventory.save()
            
            order_item.delete()
            
            _recalculate_order_totals(order)
            order.save()
        
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
@require_auth
def create_payment(request, order_id):
    employee = request.employee
    
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if order.status != 'Unpaid':
        return Response(
            {'detail': 'Order is already closed'},
            status=status.HTTP_409_CONFLICT
        )
    
    serializer = CreatePaymentSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    
    if data['amount'] <= 0:
        return Response(
            {'detail': 'Payment amount must be greater than 0'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if order.total_paid + data['amount'] > order.total_due:
        return Response(
            {'detail': 'Payment exceeds remaining balance'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if data['paymentMethod'] == 'card':
        try:
            session = stripe.checkout.Session.create(
                mode='payment',
                line_items=[
                    {
                        'price_data':{
                            'currency': data['currency'],
                            'product_data': {'name': f'Order #{order.id}'},
                            'unit_amount': int(data['amount'] * 100)
                        },
                        'quantity': 1,
                    }
                ],
                success_url=request.build_absolute_uri(reverse('checkout_success')) + '?session_id={CHECKOUT_SESSION_ID}',
                cancel_url=request.build_absolute_uri(reverse('checkout_cancel')),
                metadata={
                    'order_id': order.id,
                    'amount': data['amount'],
                }
            )
        except Exception as e:
            return Response(
                {'detail': 'Failed to create Stripe checkout session: ' + str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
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
        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if order.status != 'Paid':
        return Response(
            {'detail': 'Only paid orders can be refunded'},
            status=status.HTTP_409_CONFLICT
        )
    
    serializer = RefundRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    
    if data['amount'] > order.total_paid:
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
    
    return Response({
        'refundedAmount': float(data['amount']),
        'refundID': payment.refund_id if payment_id else f"re_{order.id}_{timezone.now().timestamp()}"
    })

@api_view(['POST'])
def create_stripe_checkout_session(request, order_id):
    employee = request.employee
    
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if order.status != 'Unpaid':
        return Response(
            {'detail': 'Order is already closed'},
            status=status.HTTP_409_CONFLICT
        )
    
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'eur',
                    'product_data': {
                        'name': f'Order {order.id}',
                    },
                    'unit_amount': int(order.total_due * 100),
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri(f'/orders/{order.id}/payment-success'),
            cancel_url=request.build_absolute_uri(f'/orders/{order.id}/payment-cancel'),
        )
        
        return redirect(checkout_session.url, status=303)
    
    except Exception as e:
        return Response(
            {'detail': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@require_auth
def get_receipt(request, order_id):
    employee = request.employee
    
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return Response(
            {'detail': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if employee.role != 'superadmin' and str(employee.business_id) != str(order.business_id):
        return Response(
            {'detail': 'Cannot access order from another business'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if order.status not in ['Paid', 'Refunded', 'AwaitingRefund']:
        return Response(
            {'detail': 'Receipt only available for closed orders'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        business = BusinessInfo.objects.get(id=order.business_id)
    except BusinessInfo.DoesNotExist:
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
