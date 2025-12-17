import stripe
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import os
from dotenv import load_dotenv

load_dotenv()
stripe.api_key = os.environ['STRIPE_SECRET_KEY']

@csrf_exempt
def create_payment_intent(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request method"}, status=400)

    try:
        data = json.loads(request.body)
        amount = data.get("amount")
        currency = data.get("currency", "eur")

        if not amount:
            return JsonResponse({"error": "Amount is required"}, status=400)

        payment_intent = stripe.PaymentIntent.create(
            amount=amount,
            currency=currency,
            automatic_payment_methods={"enabled": True},
        )

        return JsonResponse({"clientSecret": payment_intent.client_secret})

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)