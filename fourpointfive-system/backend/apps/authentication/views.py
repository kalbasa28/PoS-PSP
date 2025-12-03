from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from apps.employees.models import Employee
from .serializers import LoginSerializer, LoginResponseSerializer, EmployeeResponseSerializer
from .jwt_utils import generate_jwt_token
from .decorators import require_auth

@api_view(['POST'])
def login(request):
    serializer = LoginSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {'detail': 'Invalid request data.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    username = serializer.validated_data['username']
    password = serializer.validated_data['password']
    
    try:
        employee = Employee.objects.get(username=username)
    except Employee.DoesNotExist:
        return Response(
            {'detail': 'Invalid credentials.'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    if not employee.check_password(password):
        return Response(
            {'detail': 'Invalid credentials.'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    token = generate_jwt_token(employee)
    response_data = {
        'token': token,
        'employee': EmployeeResponseSerializer(employee).data
    }
    
    return Response(response_data, status=status.HTTP_200_OK)

@api_view(['POST'])
@require_auth
def logout(request):
    employee = request.employee
    employee.token_version += 1
    employee.save(update_fields=['token_version'])
    return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(['GET'])
@require_auth
def get_current_employee(request):
    employee = request.employee
    serializer = EmployeeResponseSerializer(employee)
    return Response(serializer.data, status=status.HTTP_200_OK)
