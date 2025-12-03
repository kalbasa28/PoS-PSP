import uuid
from rest_framework.decorators import api_view
from apps.discounts.serializers import DiscountSerializer
from rest_framework import status, exceptions
from rest_framework.response import Response
from .models import Discount
from django.db import models
from datetime import datetime

@api_view(['POST', 'GET'])
def discounts(request):
    # TODO: Still needs authorization for managers+
    if request.method == 'POST':
        serializer = DiscountSerializer(data=request.data)

        try:
            serializer.is_valid(raise_exception=True)

        except exceptions.ValidationError as e:
            error_codes = e.get_codes()

            if (isinstance(error_codes, dict) and
                "discount_code" in error_codes and
                "discount_code conflict" in error_codes["discount_code"]
            ):
                return Response(e.detail, status=status.HTTP_409_CONFLICT)

            # Missing in YAML specification
            return Response(e.detail, status=status.HTTP_400_BAD_REQUEST)

        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    # TODO: Still needs authorization for employee+
    elif request.method == 'GET':
        business_id = request.query_params.get('business_id')
        if not business_id:
            return Response({"detail": "business_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            uuid.UUID(business_id)
        except ValueError:
            return Response(
                {"business_id": "Must be a valid UUID"},
                status=status.HTTP_400_BAD_REQUEST
            )

        discounts = Discount.objects.filter(business_id=business_id)

        # Only return non-expired discounts
        active_only = request.query_params.get('active_only', 'true').lower() == 'true'
        if active_only:
            now = datetime.now()
            discounts = discounts.filter(
                models.Q(expiration__isnull=True) | models.Q(expiration__gt=now)
            )

        scope = request.query_params.get('scope')
        if scope:
            if scope not in ['order', 'item']:
                return Response(
                    {"scope": "Must be either 'order' or 'item'"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            discounts = discounts.filter(scope=scope)

        # There's probably a nicer way of doing this
        min_raw_percentage = request.query_params.get('min_percentage')
        max_raw_percentage = request.query_params.get('max_percentage')
        min_percentage, error = _parse_percentage(min_raw_percentage , "min_percentage")
        if error:
            return error
        max_percentage, error = _parse_percentage(max_raw_percentage, "max_percentage")
        if error:
            return error
        if min_percentage is not None and max_percentage is not None:
            if min_percentage > max_percentage:
                return Response({"detail": "min_percentage cannot be greater than max_percentage"},
                                status=status.HTTP_400_BAD_REQUEST
                )
        if min_percentage is not None:
            discounts = discounts.filter(percentage__gte=min_percentage)
        if max_percentage is not None:
            discounts = discounts.filter(percentage__lte=max_percentage)

        sort_by = request.query_params.get('sortBy', 'name')
        sort_field_map = {
            'name': 'name',
            'percentage': 'percentage',
            'expiration': 'expiration'
        }
        field_name = sort_field_map.get(sort_by, 'name')

        sort_order = request.query_params.get('sortOrder', 'asc')
        ordering = field_name if sort_order == 'asc' else f'-{field_name}'
        discounts = discounts.order_by(ordering)

        try:
            limit = int(request.query_params.get('limit', 20))
        except (ValueError, TypeError):
            return Response({"detail": "limit must be an integer"},
                            status=status.HTTP_400_BAD_REQUEST
            )
        try:
            offset = int(request.query_params.get('offset', 0))
        except (ValueError, TypeError):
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

        return Response({"meta": meta, "items": items}, status=status.HTTP_200_OK)

def _parse_percentage(value, field_name):
    if value is None:
        return None, None

    try:
        v = int(value)
    except ValueError:
        return None, Response({field_name: "Must be an integer"},
                              status=status.HTTP_400_BAD_REQUEST)

    if not (0 <= v <= 100):
        return None, Response({field_name: "Must be between 0 and 100"},
                              status=status.HTTP_400_BAD_REQUEST)

    return v, None
