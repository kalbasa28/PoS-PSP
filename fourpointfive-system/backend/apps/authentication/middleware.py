from django.utils.deprecation import MiddlewareMixin
from .jwt_utils import get_employee_from_token

class JWTAuthenticationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if auth_header.startswith('Bearer '):
            token = auth_header[7:]
            employee = get_employee_from_token(token)
            request.employee = employee
        else:
            request.employee = None
        
        return None
