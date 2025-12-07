from django.urls import path
from . import views

urlpatterns = [
    path('', views.businesses, name='businesses'),
    path('<uuid:id>/', views.business, name='business'),
]
