from django.urls import path
from . import views

urlpatterns = [
    path('', views.employees, name='employees'),
    path('<uuid:id>/', views.employee, name='employee')
]