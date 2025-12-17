import uuid
import structlog
from rest_framework.decorators import api_view
from apps.discounts.serializers import DiscountSerializer, UpdateDiscountSerializer
from rest_framework import status, exceptions, serializers
from rest_framework.response import Response
from .models import Discount
from django.db import models
from django.utils import timezone
from apps.authentication.decorators import require_auth, require_min_role

log = structlog.get_logger(__name__)

@api_view(['POST', 'GET'])
def discounts(request):
    if request.method == 'POST':
        @require_min_role('manager')
        def handle_post(req):
            serializer = DiscountSerializer(data=req.data)

            try:
                serializer.is_valid(raise_exception=True)

            except exceptions.ValidationError as e:
                error_codes = e.get_codes()

                if (isinstance(error_codes, dict) and
                    "discountCode" in error_codes and
                    "discountCode conflict" in error_codes["discountCode"]
                ):
                    log.warning(
                        "discount_code_conflict",
                        business_id=req.data.get("businessId"),
                        discount_code=req.data.get("discountCode"),
                    )

                    return Response(e.detail, status=status.HTTP_409_CONFLICT)

                log.warning(
                    "discount_create_validation_failed",
                    errors=e.detail,
                )

                # Missing in YAML specification
                return Response(e.detail, status=status.HTTP_400_BAD_REQUEST)

            serializer.save()

            discount_serializer = serializer.instance
            log.info(
                "discount_created",
                discount_id=str(discount_serializer.id),
                business_id=str(discount_serializer.business_id),
                percentage=discount_serializer.percentage,
                scope=discount_serializer.scope,
                expiration=str(discount_serializer.expiration),
            )

            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return handle_post(request)

    elif request.method == 'GET':
        @require_auth
        def handle_get(req):
            business_id = req.query_params.get('businessId')
            if not business_id:
                log.warning("discounts_missing_business_id")

                return Response({"detail": "businessId is required"}, status=status.HTTP_400_BAD_REQUEST)
            try:
                uuid.UUID(business_id)
            except ValueError:
                log.warning(
                    "discounts_invalid_business_id",
                    business_id=business_id,
                )

                return Response(
                    {"businessId": "Must be a valid UUID"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            discounts = Discount.objects.filter(business_id=business_id)

            # Only return non-expired discounts
            active_only = req.query_params.get('active_only', 'true').lower() == 'true'
            if active_only:
                now = timezone.now()
                discounts = discounts.filter(
                    models.Q(expiration__isnull=True) | models.Q(expiration__gt=now)
                )

            scope = req.query_params.get('scope')
            if scope:
                if scope not in ['order', 'item']:
                    log.warning(
                        "discounts_invalid_scope",
                        scope=scope,
                    )

                    return Response(
                        {"scope": "Must be either 'order' or 'item'"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                discounts = discounts.filter(scope=scope)

            min_raw_percentage = req.query_params.get('min_percentage')
            max_raw_percentage = req.query_params.get('max_percentage')
            try:
                min_percentage = None
                if min_raw_percentage is not None:
                    field = serializers.IntegerField(min_value=0, max_value=100)
                    min_percentage = field.to_internal_value(min_raw_percentage)
                max_percentage = None
                if max_raw_percentage is not None:
                    field = serializers.IntegerField(min_value=0, max_value=100)
                    max_percentage = field.to_internal_value(max_raw_percentage)
            except serializers.ValidationError as e:
                log.warning(
                    "discounts_invalid_percentage_filter",
                    min_percentage=min_raw_percentage,
                    max_percentage=max_raw_percentage,
                    errors=e.detail,
                )

                return Response(e.detail, status=status.HTTP_400_BAD_REQUEST)
            if min_percentage is not None and max_percentage is not None:
                if min_percentage > max_percentage:
                    log.warning(
                        "discounts_invalid_percentage_range",
                        min_percentage=min_percentage,
                        max_percentage=max_percentage,
                    )

                    return Response({"detail": "min_percentage cannot be greater than max_percentage"},
                                    status=status.HTTP_400_BAD_REQUEST
                    )
            if min_percentage is not None:
                discounts = discounts.filter(percentage__gte=min_percentage)
            if max_percentage is not None:
                discounts = discounts.filter(percentage__lte=max_percentage)

            sort_by = req.query_params.get('sortBy', 'name')
            sort_field_map = {
                'name': 'name',
                'percentage': 'percentage',
                'expiration': 'expiration'
            }
            field_name = sort_field_map.get(sort_by, 'name')

            sort_order = req.query_params.get('sortOrder', 'asc')
            ordering = field_name if sort_order == 'asc' else f'-{field_name}'
            discounts = discounts.order_by(ordering)

            try:
                limit = int(req.query_params.get('limit', 20))
            except (ValueError, TypeError):
                log.warning(
                    "discounts_invalid_limit",
                    limit=req.query_params.get("limit"),
                )

                return Response({"detail": "limit must be an integer"},
                                status=status.HTTP_400_BAD_REQUEST
                )
            try:
                offset = int(req.query_params.get('offset', 0))
            except (ValueError, TypeError):
                log.warning(
                    "discounts_invalid_offset",
                    offset=req.query_params.get("offset"),
                )

                return Response({"detail": "offset must be an integer"},
                                status=status.HTTP_400_BAD_REQUEST
                )
            if limit < 1 or limit > 100:
                return Response({"detail": "limit must be between 1 and 100"}, status=status.HTTP_400_BAD_REQUEST)
            if offset < 0:
                return Response({"detail": "offset must be non-negative"}, status=status.HTTP_400_BAD_REQUEST)

            total = discounts.count()
            paginated = discounts[offset : offset + limit]
            items = DiscountSerializer(paginated, many=True).data
            meta = {
                "limit": limit,
                "offset": offset,
                "total": total,
                "returned": len(items),
            }

            log.info(
                "discounts_listed",
                business_id=business_id,
                total=total,
                returned=len(items),
                active_only=active_only,
                scope=scope,
            )

            return Response({"meta": meta, "items": items}, status=status.HTTP_200_OK)
        
        return handle_get(request)

@api_view(['GET', 'PATCH', 'DELETE'])
def discount(request, discountId):
    try:
        discount = Discount.objects.get(id=discountId)
    except Discount.DoesNotExist:
        log.warning(
            "discount_not_found",
            discount_id=str(discountId),
        )

        # Missing in YAML specification
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        @require_auth
        def handle_get(req):
            serializer = DiscountSerializer(discount)
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return handle_get(request)

    elif request.method == 'PATCH':
        @require_min_role('manager')
        def handle_patch(req):
            serializer = UpdateDiscountSerializer(
                discount,
                data=req.data,
                partial=True
            )

            try:
                serializer.is_valid(raise_exception=True)
            except exceptions.ValidationError as e:
                log.warning(
                    "discount_update_validation_failed",
                    discount_id=str(discount.id),
                    errors=e.detail,
                )

                return Response(e.detail, status=status.HTTP_400_BAD_REQUEST)

            serializer.save()

            log.info(
                "discount_updated",
                discount_id=str(discount.id),
                business_id=str(discount.business_id),
                updated_fields=list(serializer.validated_data.keys()),
            )

            return Response(DiscountSerializer(discount).data, status=status.HTTP_200_OK)
        
        return handle_patch(request)

    elif request.method == 'DELETE':
        @require_min_role('manager')
        def handle_delete(req):
            discount_id = str(discount.id)
            business_id = str(discount.business_id)

            discount.delete()

            log.info(
                "discount_deleted",
                discount_id=discount_id,
                business_id=business_id,
            )

            return Response(status=status.HTTP_204_NO_CONTENT)

        return handle_delete(request)


@api_view(['GET'])
def discounts_validate(request, discountCode):
    @require_auth
    def handle_validate(req, code):
        # Although not in YAML specification, it makes sense that uniqueness
        # of each code would be tied to a business, rather than globally
        business_id = req.query_params.get('businessId')
        if not business_id:
            log.warning(
                "discounts_validate_missing_business_id",
                discount_code=code,
            )

            return Response(
                {"detail": "businessId query parameter is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            uuid.UUID(business_id)
        except ValueError:
            log.warning(
                "discount_business_id_validation_failed",
                business_id=business_id,
            )

            return Response(
                {"businessId": "Must be a valid UUID"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            discount = Discount.objects.get(
                business_id=business_id,
                discount_code=code
            )
        except Discount.DoesNotExist:
            log.warning(
                "discount_code_validation_failed",
                business_id=business_id,
                discount_code=code,
            )

            return Response(
                {"detail": "Invalid or expired discount code"},
                status=status.HTTP_404_NOT_FOUND
            )

        now = timezone.now()
        if discount.expiration and discount.expiration < now:
            log.warning(
                "discount_code_validation_failed",
                business_id=business_id,
                discount_code=code,
            )

            return Response(
                {"detail": "Invalid or expired discount code"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = DiscountSerializer(discount)

        log.info(
            "discount_validated",
            discount_id=str(discount.id),
            business_id=str(discount.business_id),
            scope=discount.scope,
            percentage=discount.percentage,
        )

        return Response(serializer.data, status=status.HTTP_200_OK)
    
    return handle_validate(request, discountCode)
