import structlog
from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .models import Employee
from .serializers import EmployeeSerializer, EmployeeCreateSerializer
from helpers import has_unique_error
from apps.authentication.decorators import require_auth, require_roles

log = structlog.get_logger(__name__)

@api_view(['POST', 'GET'])
def employees(request):
    if request.method == 'POST':
        @require_roles('owner', 'superadmin')
        def handle_post(req):
            serializer = EmployeeCreateSerializer(data=req.data)
            if serializer.is_valid():
                try:
                    employee = serializer.save()

                    log.info(
                        "employee_created",
                        employee_id=str(employee.id),
                        business_id=str(employee.business_id) if employee.business_id else None,
                        role=employee.role,
                        created_by_role=getattr(getattr(req, "employee", None), "role", None),
                    )
                except IntegrityError:
                    log.warning(
                        "employee_create_username_conflict",
                        username=req.data.get("username"),
                        business_id=req.data.get("business_id"),
                    )

                    return Response({"conflict": "employee with this username already exists."}, status=status.HTTP_409_CONFLICT)
                
                if has_unique_error(serializer.errors):
                    log.warning(
                        "employee_create_unique_error",
                        errors=serializer.errors,
                        username=req.data.get("username"),
                    )

                    return Response({"conflict": "employee with this username already exists."}, status=status.HTTP_409_CONFLICT)
                
                return Response(serializer.data, status=status.HTTP_201_CREATED)

            log.warning(
                "employee_create_validation_failed",
                errors=serializer.errors,
            )

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        return handle_post(request)
    
    elif request.method == 'GET':
        @require_auth
        def handle_get(req):
            employees = Employee.objects.all()

            business_id = req.query_params.get('business_id')
            if business_id:
                employees = employees.filter(business_id=business_id)

            first_name = req.query_params.get('firstName')
            if first_name:
                employees = employees.filter(first_name__iexact=first_name)

            last_name = req.query_params.get('lastName')
            if last_name:
                employees = employees.filter(last_name__iexact=last_name)

            employed_from = req.query_params.get('employedFrom')
            if employed_from:
                employees = employees = employees.filter(employed_from__gte=employed_from)

            is_active = req.query_params.get('isActive')
            if is_active is not None:
                if is_active.lower() == "true":
                    employees = employees.filter(employed_to__isnull=True)
                elif is_active.lower() == "false":
                    employees = employees.filter(employed_to__isnull=False)

            role = req.query_params.get('role')
            if role:
                employees = employees.filter(role=role)

            sort_by = req.query_params.get('sortBy', 'first_name')
            sort_order = req.query_params.get('sortOrder', 'asc')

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

            limit = req.query_params.get('limit', 20)
            offset = req.query_params.get('offset', 0)

            try:
                offset = int(offset)
            except ValueError:
                log.warning("employees_invalid_offset", offset=req.query_params.get("offset"))

                offset = 0

            try:
                limit = int(limit)
            except ValueError:
                log.warning("employees_invalid_limit", limit=req.query_params.get("limit"))

                limit = 20

            if limit < 1 or limit > 100:
                log.warning("employees_limit_out_of_range", limit=limit)

                return Response({"detail": "limit must be between 1 and 100"}, status=status.HTTP_400_BAD_REQUEST)
            if offset < 0:
                log.warning("employees_list_negative_offset", offset=offset)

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

            log.info(
                "employees_listed",
                requester_id=str(getattr(getattr(req, "employee", None), "id", "")) or None,
                requester_role=getattr(getattr(req, "employee", None), "role", None),
                business_id_filter=business_id,
                role_filter=req.query_params.get("role"),
                is_active=is_active,
                total=total,
                returned=len(items),
                limit=limit,
                offset=offset,
                sort_by=sort_by,
                sort_order=sort_order,
            )

            return Response({"meta": meta, "items": items}, status=status.HTTP_200_OK)
        
        return handle_get(request)

@api_view(['GET', 'PATCH', 'DELETE'])
def employee(request, id):
    try:
        employee = Employee.objects.get(id=id)
    except Employee.DoesNotExist:
        log.warning("employee_not_found", employee_id=str(id))

        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        @require_auth
        def handle_get(req):
            log.info(
                "employee_retrieved",
                employee_id=str(employee.id),
                requester_id=str(getattr(getattr(req, "employee", None), "id", "")) or None,
            )

            serializer = EmployeeSerializer(employee)
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return handle_get(request)

    elif request.method == 'PATCH':
        @require_roles('owner', 'superadmin')
        def handle_patch(req):
            serializer = EmployeeSerializer(employee, data=req.data, partial=True)
            try:
                serializer.is_valid(raise_exception=True)
            except Exception as e:
                log.warning(
                    "employee_update_validation_failed",
                    employee_id=str(employee.id),
                    errors=getattr(e, "detail", str(e)),
                )
                raise

            serializer.save()

            log.info(
                "employee_updated",
                employee_id=str(employee.id),
                updated_fields=list(serializer.validated_data.keys()),
                updated_by_id=str(getattr(getattr(req, "employee", None), "id", "")) or None,
            )

            return Response(serializer.data)
        
        return handle_patch(request)

    elif request.method == 'DELETE':
        @require_roles('owner', 'superadmin')
        def handle_delete(req):
            employee_id = str(employee.id)
            business_id = str(employee.business_id) if employee.business_id else None

            employee.delete()

            log.info(
                "employee_deleted",
                employee_id=employee_id,
                business_id=business_id,
                deleted_by_id=str(getattr(getattr(req, "employee", None), "id", "")) or None,
            )
            return Response(status=status.HTTP_204_NO_CONTENT)
        
        return handle_delete(request)

