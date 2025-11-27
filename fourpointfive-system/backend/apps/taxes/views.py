from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Tax
from .serializers import TaxSerializer
from django.db import models
from datetime import date

@api_view(['POST', 'GET'])
def taxes(request):
    # TODO: Still needs authorization for manager+
    if request.method == 'POST':
        serializer = TaxSerializer(data=request.data)
        if serializer.is_valid():
            tax = serializer.save()
            return Response(TaxSerializer(tax).data, status=status.HTTP_201_CREATED)
        # Missing in YAML specification
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # TODO: Still needs authorization for employee+
    elif request.method == 'GET':
        business_id = request.query_params.get('business_id')
        if not business_id:
            return Response({"detail": "business_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        taxes = Tax.objects.filter(business_id=business_id)

        # Only return non-expired discounts
        active_only = request.query_params.get('active_only', 'true').lower() == 'true'
        if active_only:
            today = date.today()
            taxes = taxes.filter(
                effective_from__lte=today
            ).filter(
                models.Q(effective_to__isnull=True) | models.Q(effective_to__gte=today)
            )

        jurisdiction = request.query_params.get('jurisdiction')
        if jurisdiction:
            taxes = taxes.filter(jurisdiction=jurisdiction)

        sort_by = request.query_params.get('sortBy', 'name')
        if sort_by == "effectiveFrom":
            sort_by = "effective_from"

        sort_order = request.query_params.get('sortOrder', 'asc')
        ordering = sort_by if sort_order == 'asc' else f'-{sort_by}'
        taxes = taxes.order_by(ordering)

        limit = int(request.query_params.get('limit', 20))
        offset = int(request.query_params.get('offset', 0))
        if limit < 1 or limit > 100:
            return Response({"detail": "limit must be between 1 and 100"}, status=status.HTTP_400_BAD_REQUEST)
        if offset < 0:
            return Response({"detail": "offset must be non-negative"}, status=status.HTTP_400_BAD_REQUEST)

        total = taxes.count()
        paginated = taxes[offset : offset + limit]
        items = TaxSerializer(paginated, many=True).data
        meta = {
            "limit": limit,
            "offset": offset,
            "total": total,
            "returned": len(items),
        }

        return Response({"meta": meta, "items": items}, status=status.HTTP_200_OK)
