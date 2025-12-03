from django.db import IntegrityError
from rest_framework import get_object_or_404, status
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
