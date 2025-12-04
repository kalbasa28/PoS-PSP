from django.urls import path
from . import views

urlpatterns = [
    path('', views.discounts, name='discounts'),
    path('<uuid:discountId>/', views.discount, name='discount'),
    path('validate/<str:discountCode>/', views.discounts_validate, name='validate-discount'),
]
