from django.urls import path
from . import views

urlpatterns = [
    path('', views.orders, name='orders'),
    path('items/', views.list_available_items, name='list_available_items'),
    path('<uuid:order_id>/', views.order_detail, name='order_detail'),
    path('<uuid:order_id>/items/', views.add_order_item, name='add_order_item'),
    path('<uuid:order_id>/items/<uuid:item_id>/', views.order_item_detail, name='order_item_detail'),
    path('<uuid:order_id>/payments/', views.create_payment, name='create_payment'),
    path('<uuid:order_id>/refund/', views.refund_payment, name='refund_payment'),
    path('<uuid:order_id>/receipt/', views.get_receipt, name='get_receipt'),
]
