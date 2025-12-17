import stripe
from django.conf import settings
from django.http import HttpResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from billing.models import Subscription, Payment
from billing.services.subscription_service import subscribe_user
from apis.services.key_service import generate_api_key
from accounts.models import User
from apis.models import API


@csrf_exempt
@require_POST
def stripe_webhook(request):
    payload = request.body
    sig = request.headers.get("Stripe-Signature")
    
    if not sig:
        return HttpResponseBadRequest("Missing signature")
    
    try:
        event = stripe.Webhook.construct_event(
            payload,
            sig,
            settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return HttpResponseBadRequest("Invalid payload")
    except stripe.error.SignatureVerificationError:
        return HttpResponseBadRequest("Invalid signature")
    
    # Handle checkout completion
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        metadata = session.get("metadata", {})
        
        try:
            user = User.objects.get(id=metadata["user_id"])
            api = API.objects.get(id=metadata["api_id"])
            plan = metadata.get("plan", "PREMIUM")
            
            # Create subscription
            sub = subscribe_user(user, api, plan)
            
            # Create payment record
            Payment.objects.create(
                user=user,
                subscription=sub,
                amount=session.get("amount_total", 0),
                status="success",
            )
            
            # Generate API key
            generate_api_key(user, api)
            
        except (User.DoesNotExist, API.DoesNotExist, KeyError) as e:
            # Log error but return 200 to prevent Stripe retries
            print(f"Webhook error: {e}")
    
    return HttpResponse(status=200)