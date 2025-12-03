from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .models import Employee
from .serializers import EmployeeSerializer, EmployeeCreateSerializer
from helpers import has_unique_error

@api_view(['POST', 'GET'])
def employees(request):
    # TODO: Still needs to check authorization for owner and superadmin
    if request.method == 'POST':
        serializer = EmployeeCreateSerializer(data=request.data)
        if serializer.is_valid():
            try:
                serializer.save()
            except IntegrityError:
                return Response({"conflict": "employee with this username already exists."}, status=status.HTTP_409_CONFLICT)
            
            if has_unique_error(serializer.errors):
                return Response({"conflict": "employee with this username already exists."}, status=status.HTTP_409_CONFLICT)
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    
    elif request.method == 'GET':
        employees = Employee.objects.all()

        business_id = request.query_params.get('business_id')
        if business_id:
            employees = employees.filter(business_id=business_id)

        first_name = request.query_params.get('firstName')
        if first_name:
            employees = employees.filter(first_name__iexact=first_name)

        last_name = request.query_params.get('lastName')
        if last_name:
            employees = employees.filter(last_name__iexact=last_name)

        employed_from = request.query_params.get('employedFrom')
        if employed_from:
            employees = employees = employees.filter(employed_from__gte=employed_from)

        is_active = request.query_params.get('isActive')
        if is_active is not None:
            if is_active.lower() == "true":
                employees = employees.filter(employed_to__isnull=True)
            elif is_active.lower() == "false":
                employees = employees.filter(employed_to__isnull=False)

        role = request.query_params.get('role')
        if role:
            employees = employees.filter(role=role)

        sort_by = request.query_params.get('sortBy', 'first_name')
        sort_order = request.query_params.get('sortOrder', 'asc')

        valid_sort_fields = {
            "firstName": "first_name",
            "lastName": "last_name",
            "email": "email",
            "employedFrom": "employed_from",
            "role": "role",
        }

        if sort_by in valid_sort_fields:
            field = valid_sort_fields[sort_by]
            if sort_order == "desc":
                field = "-" + field
            employees = employees.order_by(field)

        limit = request.query_params.get('limit', 20)
        offset = request.query_params.get('offset', 0)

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
        

        total = employees.count()
        paginated = employees[offset : offset + limit]
        items = EmployeeSerializer(paginated, many=True).data
        meta = {
            "limit": limit,
            "offset": offset,
            "total": total,
            "returned": len(items),
        }

        return Response({"meta": meta, "items": items}, status=status.HTTP_200_OK)

@api_view(['GET', 'PATCH', 'DELETE'])
def employee(request, id):
    employee = get_object_or_404(Employee, id=id)

    if request.method == 'GET':
        serializer = EmployeeSerializer(employee)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # TODO: Still needs to check authorization for owner and superadmin
    elif request.method == 'PATCH':
        serializer = EmployeeSerializer(employee, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    # TODO: Still needs to check authorization for owner and superadmin
    elif request.method == 'DELETE':
        employee.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
