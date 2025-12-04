from django.urls import path
from . import views

urlpatterns = [
    path('', views.taxes, name='taxes'),
    path('<uuid:taxId>/', views.tax, name='tax'),
    path('<uuid:taxId>/', views.tax, name='tax'),
]
