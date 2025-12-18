import structlog
from apps.employees.models import Employee
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .models import BusinessInfo
from .serializers import BusinessInfoSerializer, BusinessInfoCreateSerializer
from apps.authentication.decorators import require_auth, require_roles

log = structlog.get_logger(__name__)

@api_view(['POST', 'GET'])
def businesses(request):
    if request.method == 'POST':
        @require_roles('superadmin')
        def handle_post(req):
            serializer = BusinessInfoCreateSerializer(data=req.data)
            if serializer.is_valid():
                serializer.save()

                business_instance = serializer.instance
                Employee.objects.filter(id=business_instance.owner_id).update(business_id=business_instance.id)
                log.info(
                    "business_created",
                    business_id=str(business_instance.id),
                    owner_id=str(business_instance.owner_id),
                    country=business_instance.country,
                )

                return Response(serializer.data, status=status.HTTP_201_CREATED)

            log.warning(
                "business_create_validation_failed",
                errors=serializer.errors,
            )

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        return handle_post(request)
    
    elif request.method == 'GET':
        @require_auth
        def handle_get(req):
            businesses = BusinessInfo.objects.all()

            country = req.query_params.get('country')
            if country:
                businesses = businesses.filter(country__icontains=country)

            name = req.query_params.get('name')
            if name:
                businesses = businesses.filter(name__icontains=name)

            sort_by = req.query_params.get('sortBy', 'name')
            sort_order = req.query_params.get('sortOrder', 'asc')
            if sort_order not in ("asc", "desc"):
                log.warning(
                    "businesses_invalid_sort_order",
                    sort_order=sort_order,
                )

                sort_order = "asc"

            valid_sort_fields = {
                "name": "name",
                "country": "country",
            }

            if sort_by in valid_sort_fields:
                field = valid_sort_fields[sort_by]
                if sort_order == "desc":
                    field = "-" + field
                businesses = businesses.order_by(field)
            else:
                log.warning(
                    "businesses_invalid_sort_by",
                    sort_by=sort_by,
                )

            limit = req.query_params.get('limit', 20)
            offset = req.query_params.get('offset', 0)

            try:
                offset = int(offset)
            except (ValueError, TypeError):
                log.warning(
                    "businesses_invalid_offset",
                    offset=req.query_params.get("offset"),
                )

                offset = 0

            try:
                limit = int(limit)
            except (ValueError, TypeError):
                log.warning(
                    "businesses_invalid_limit",
                    limit=req.query_params.get("limit"),
                )

                limit = 20

            if limit < 1 or limit > 100:
                log.warning(
                    "businesses_limit_out_of_range",
                    limit=limit,
                )

                return Response({"detail": "limit must be between 1 and 100"}, status=status.HTTP_400_BAD_REQUEST)
            if offset < 0:
                log.warning(
                    "businesses_negative_offset",
                    offset=offset,
                )

                return Response({"detail": "offset must be non-negative"}, status=status.HTTP_400_BAD_REQUEST)

            total = businesses.count()
            paginated = businesses[offset : offset + limit]
            items = BusinessInfoSerializer(paginated, many=True).data
            meta = {
                "limit": limit,
                "offset": offset,
                "total": total,
                "returned": len(items),
            }

            log.info(
                "businesses_listed",
                total=total,
                returned=len(items),
                limit=limit,
                offset=offset,
                country_filter=country,
                name_filter_provided=bool(name),
                sort_by=sort_by,
                sort_order=sort_order,
            )

            return Response({"meta": meta, "items": items}, status=status.HTTP_200_OK)
        
        return handle_get(request)

@api_view(['GET', 'PATCH'])
def business(request, id):
    try:
        business = BusinessInfo.objects.get(id=id)
    except BusinessInfo.DoesNotExist:
        log.warning(
            "business_not_found",
            business_id=str(id),
        )
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        @require_auth
        def handle_get(req):
            serializer = BusinessInfoSerializer(business)
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return handle_get(request)

    elif request.method == 'PATCH':
        @require_roles('owner', 'superadmin')
        def handle_patch(req):
            serializer = BusinessInfoSerializer(business, data=req.data, partial=True)
            try:
                serializer.is_valid(raise_exception=True)
            except Exception as e:
                log.warning(
                    "business_update_validation_failed",
                    business_id=str(business.id),
                    errors=getattr(e, "detail", str(e)),
                )

                raise

            serializer.save()

            log.info(
                "business_updated",
                business_id=str(business.id),
                updated_fields=list(serializer.validated_data.keys()),
            )

            return Response(serializer.data)
        
        return handle_patch(request)
