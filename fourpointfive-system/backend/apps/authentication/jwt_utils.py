import jwt
from datetime import datetime, timedelta
from django.conf import settings
from apps.employees.models import Employee

JWT_SECRET = getattr(settings, 'JWT_SECRET', settings.SECRET_KEY)
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_HOURS = 24

def generate_jwt_token(employee):
    payload = {
        'employee_id': str(employee.id),
        'business_id': str(employee.business_id),
        'username': employee.username,
        'role': employee.role,
        'token_version': employee.token_version,
        'exp': datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS),
        'iat': datetime.utcnow(),
    }
    
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token

def decode_jwt_token(token):
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def get_employee_from_token(token):
    payload = decode_jwt_token(token)
    if not payload:
        return None
    
    try:
        employee = Employee.objects.get(id=payload['employee_id'])
        if employee.token_version != payload.get('token_version', 0):
            return None
        return employee
    except Employee.DoesNotExist:
        return None
