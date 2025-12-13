
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from apps.authentication.decorators import require_auth
from .models import ItemInventory
from .serializers import ItemInventoryListSerializer
from django.db.models import Q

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
	limit = int(request.query_params.get('limit', 20))
	offset = int(request.query_params.get('offset', 0))
	total = queryset.count()
	items = queryset[offset:offset + limit]

	serializer = ItemInventoryListSerializer(items, many=True)
	return Response({
		'meta': {
			'limit': limit,
			'offset': offset,
			'total': total,
			'returned': len(items)
		},
		'items': serializer.data
	})
