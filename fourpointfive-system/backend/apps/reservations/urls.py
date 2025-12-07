from django.urls import path
from . import views

urlpatterns = [
    path('', views.reservations, name='reservations'),
    path('<uuid:reservation_id>/', views.reservation_detail, name='reservation_detail'),
    path('<uuid:reservation_id>/complete/', views.complete_reservation, name='complete_reservation'),
    path('<uuid:reservation_id>/no-show/', views.mark_no_show, name='mark_no_show'),
]
