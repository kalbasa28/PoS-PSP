import structlog
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from apps.authentication.decorators import require_auth
from .models import ItemInventory
from .serializers import ItemInventoryListSerializer

log = structlog.get_logger(__name__)

@api_view(['GET'])
@require_auth
def list_items(request):
	employee = request.employee
	queryset = ItemInventory.objects.all()

	# Filtering by item name (now directly on ItemInventory)
	name = request.query_params.get('name')
	if name:
		queryset = queryset.filter(product_name__icontains=name)

	# Pagination
	raw_limit = request.query_params.get('limit', 20)
	raw_offset = request.query_params.get('offset', 0)

	try:
		limit = int(raw_limit)
	except (ValueError, TypeError):
		log.warning("inventory_items_invalid_limit", limit=raw_limit)

		limit = 20

	try:
		offset = int(raw_offset)
	except (ValueError, TypeError):
		log.warning("inventory_items_invalid_offset", offset=raw_offset)

		offset = 0

	if limit < 1 or limit > 100:
		log.warning("inventory_items_limit_out_of_range", limit=limit)

		return Response({"detail": "limit must be between 1 and 100"}, status=status.HTTP_400_BAD_REQUEST)

	if offset < 0:
		log.warning("inventory_items_negative_offset", offset=offset)

		return Response({"detail": "offset must be non-negative"}, status=status.HTTP_400_BAD_REQUEST)

	total = queryset.count()
	items = queryset[offset:offset + limit]

	serializer = ItemInventoryListSerializer(items, many=True)

	log.info(
		"inventory_items_listed",
		employee_id=str(employee.id),
		business_id=str(employee.business_id),
		name_filter_provided=bool(name),
		limit=limit,
		offset=offset,
		total=total,
		returned=len(items),
	)

	return Response({
		'meta': {
			'limit': limit,
			'offset': offset,
			'total': total,
			'returned': len(items)
		},
		'items': serializer.data
	})
