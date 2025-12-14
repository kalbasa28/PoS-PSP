from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .models import BusinessInfo
from .serializers import BusinessInfoSerializer, BusinessInfoCreateSerializer
from apps.authentication.decorators import require_auth, require_roles

@api_view(['POST', 'GET'])
def businesses(request):
    if request.method == 'POST':
       # @require_roles('superadmin')
        def handle_post(req):
            serializer = BusinessInfoCreateSerializer(data=req.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        return handle_post(request)
    
    elif request.method == 'GET':
       # @require_auth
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

            valid_sort_fields = {
                "name": "name",
                "country": "country",
            }

            if sort_by in valid_sort_fields:
                field = valid_sort_fields[sort_by]
                if sort_order == "desc":
                    field = "-" + field
                businesses = businesses.order_by(field)

            limit = req.query_params.get('limit', 20)
            offset = req.query_params.get('offset', 0)

            try:
                offset = int(offset)
            except ValueError:
                offset = 0

            try:
                limit = int(limit)
            except ValueError:
                limit = 20

            if limit < 1 or limit > 100:
                return Response({"detail": "limit must be between 1 and 100"}, status=status.HTTP_400_BAD_REQUEST)
            if offset < 0:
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

            return Response({"meta": meta, "items": items}, status=status.HTTP_200_OK)
        
        return handle_get(request)

@api_view(['GET', 'PATCH'])
def business(request, id):
    business = get_object_or_404(BusinessInfo, id=id)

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
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        
        return handle_patch(request)
