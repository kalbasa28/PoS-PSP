from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.decorators import api_view
#from .models import Reservations
#from .serializers import ReservationSerializer

@api_view(['POST', 'GET'])
def reservation(request):
    if request.method == 'POST':
        pass
    elif request.method == 'GET':
        pass