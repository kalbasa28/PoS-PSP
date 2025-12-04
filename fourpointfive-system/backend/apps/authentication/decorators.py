from functools import wraps
from rest_framework import status
from rest_framework.response import Response

def require_auth(func):
    @wraps(func)
    def wrapper(request, *args, **kwargs):
        if not hasattr(request, 'employee') or request.employee is None:
            return Response(
                {'detail': 'Unauthorized!'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return func(request, *args, **kwargs)
    return wrapper

def require_roles(*allowed_roles):
    def decorator(func):
        @wraps(func)
        def wrapper(request, *args, **kwargs):
            if not hasattr(request, 'employee') or request.employee is None:
                return Response(
                    {'detail': 'Unauthorized!'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            if request.employee.role not in allowed_roles:
                return Response(
                    {'detail': 'You do not have permission to perform this action.'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            return func(request, *args, **kwargs)
        return wrapper
    return decorator

def require_min_role(min_role):
    role_hierarchy = {
        'employee': 1,
        'manager': 2,
        'owner': 3,
        'superadmin': 4,
    }
    
    def decorator(func):
        @wraps(func)
        def wrapper(request, *args, **kwargs):
            if not hasattr(request, 'employee') or request.employee is None:
                return Response(
                    {'detail': 'Unauthorized!'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            employee_level = role_hierarchy.get(request.employee.role, 0)
            required_level = role_hierarchy.get(min_role, 999)
            
            if employee_level < required_level:
                return Response(
                    {'detail': 'You do not have permission to perform this action.'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            return func(request, *args, **kwargs)
        return wrapper
    return decorator
