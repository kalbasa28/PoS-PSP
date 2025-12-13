from django.urls import re_path
from . import views

urlpatterns = [
    re_path(r'^/?$', views.orders, name='orders'),
    re_path(r'^items/?$', views.list_available_items, name='list_available_items'),
    re_path(r'^(?P<order_id>[0-9a-f-]+)/?$', views.order_detail, name='order_detail'),
    re_path(r'^(?P<order_id>[0-9a-f-]+)/items/?$', views.add_order_item, name='add_order_item'),
    re_path(r'^(?P<order_id>[0-9a-f-]+)/items/(?P<item_id>[0-9a-f-]+)/?$', views.order_item_detail, name='order_item_detail'),
    re_path(r'^(?P<order_id>[0-9a-f-]+)/payments/?$', views.create_payment, name='create_payment'),
    re_path(r'^(?P<order_id>[0-9a-f-]+)/refund/?$', views.refund_payment, name='refund_payment'),
    re_path(r'^(?P<order_id>[0-9a-f-]+)/receipt/?$', views.get_receipt, name='get_receipt'),
]
