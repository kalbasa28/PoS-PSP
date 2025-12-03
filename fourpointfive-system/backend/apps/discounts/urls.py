from django.urls import path
from . import views

urlpatterns = [
    path('', views.discounts, name='discounts'),
]
