import uuid
import structlog

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Tax
from .serializers import TaxSerializer, UpdateTaxSerializer
from django.db import models
from datetime import date
from apps.authentication.decorators import require_auth, require_min_role

log = structlog.get_logger(__name__)

@api_view(['POST', 'GET'])
def taxes(request):
    if request.method == 'POST':
        @require_min_role('manager')
        def handle_post(req):
            serializer = TaxSerializer(data=req.data)
            if serializer.is_valid():
                tax = serializer.save()

                log.info(
                    "tax_created",
                    tax_id=str(tax.id),
                    business_id=str(tax.business_id),
                    rate=str(tax.rate),
                    jurisdiction=tax.jurisdiction,
                )

                return Response(TaxSerializer(tax).data, status=status.HTTP_201_CREATED)

            log.warning(
                "tax_create_validation_failed",
                errors=serializer.errors,
            )

            # Missing in YAML specification
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return handle_post(request)

    elif request.method == 'GET':
        @require_auth
        def handle_get(req):
            business_id = req.query_params.get('businessId')
            if not business_id:
                log.warning(
                    "tax_list_missing_business_id",
                )

                return Response({"detail": "businessId is required"}, status=status.HTTP_400_BAD_REQUEST)
            try:
                uuid.UUID(business_id)
            except ValueError:
                log.warning(
                    "tax_list_invalid_business_id",
                    business_id=business_id,
                )

                return Response(
                    {"business_id": "Must be a valid UUID"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            taxes = Tax.objects.filter(business_id=business_id)

            # Only return taxes effective at the current date
            active_only = req.query_params.get('active_only', 'true').lower() == 'true'
            if active_only:
                today = date.today()
                taxes = taxes.filter(
                    effective_from__lte=today
                ).filter(
                    models.Q(effective_to__isnull=True) | models.Q(effective_to__gte=today)
                )

            jurisdiction = req.query_params.get('jurisdiction')
            if jurisdiction:
                taxes = taxes.filter(jurisdiction=jurisdiction)

            sort_by = req.query_params.get('sortBy', 'name')
            if sort_by == "effectiveFrom":
                sort_by = "effective_from"

            sort_order = req.query_params.get('sortOrder', 'asc')
            ordering = sort_by if sort_order == 'asc' else f'-{sort_by}'
            taxes = taxes.order_by(ordering)

            try:
                limit = int(req.query_params.get('limit', 20))
            except (ValueError, TypeError):
                return Response({"detail": "limit must be an integer"},
                                status=status.HTTP_400_BAD_REQUEST
                )
            try:
                offset = int(req.query_params.get('offset', 0))
            except (ValueError, TypeError):
                return Response({"detail": "offset must be an integer"},
                                status=status.HTTP_400_BAD_REQUEST
                )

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

            log.info(
                "taxes_listed",
                business_id=business_id,
                total=total,
                returned=len(items),
                active_only=active_only,
                jurisdiction=jurisdiction,
            )

            return Response({"meta": meta, "items": items}, status=status.HTTP_200_OK)

        return handle_get(request)

@api_view(['GET', 'PATCH', 'DELETE'])
def tax(request, taxId):
    try:
        tax = Tax.objects.get(id=taxId)
    except Tax.DoesNotExist:
        log.warning(
            "tax_not_found",
            tax_id=str(taxId),
        )

        # Missing in YAML specification
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        @require_auth
        def handle_get(req):
            serializer = TaxSerializer(tax)
            return Response(serializer.data, status=status.HTTP_200_OK)

        return handle_get(request)

    elif request.method == 'PATCH':
        @require_min_role('manager')
        def handle_patch(req):
            serializer = UpdateTaxSerializer(tax, data=req.data, partial=True)
            if not serializer.is_valid():
                log.warning(
                    "tax_update_validation_failed",
                    tax_id=str(tax.id),
                    errors=serializer.errors,
                )

                # Missing in YAML specification
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            data = serializer.validated_data
            rate_changed = 'rate' in data and data['rate'] != tax.rate

            if rate_changed:
                # Preserve old tax rates in historical records
                today = date.today()
                if tax.effective_to is None or tax.effective_to > today:
                    tax.effective_to = today
                    tax.save()

                # Changing rate creates new tax version
                new_tax = Tax.objects.create(
                    business_id=tax.business_id,
                    name=data.get('name', tax.name),
                    rate=data['rate'],
                    jurisdiction=data.get('jurisdiction', tax.jurisdiction),
                    effective_from=today,
                    effective_to=data.get('effective_to', None),
                )

                log.info(
                    "tax_rate_changed",
                    old_tax_id=str(tax.id),
                    new_tax_id=str(new_tax.id),
                    business_id=str(tax.business_id),
                    old_rate=str(tax.rate),
                    new_rate=str(new_tax.rate),
                )

                return Response(TaxSerializer(new_tax).data, status=status.HTTP_200_OK)
            else:
                serializer.save()

                log.info(
                    "tax_updated",
                    tax_id=str(tax.id),
                    business_id=str(tax.business_id),
                    updated_fields=list(data.keys()),
                )

                return Response(TaxSerializer(tax).data, status=status.HTTP_200_OK)

        return handle_patch(request)

    elif request.method == 'DELETE':
        @require_min_role('manager')
        def handle_delete(req):
            # Soft delete for historical preservation
            tax.effective_to = date.today()
            tax.save()

            log.info(
                "tax_soft_deleted",
                tax_id=str(tax.id),
                business_id=str(tax.business_id),
                effective_to=str(tax.effective_to),
            )

            return Response(status=status.HTTP_204_NO_CONTENT)

        return handle_delete(request)

