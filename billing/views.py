from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from billing.models import Subscription
from billing.services.subscription_service import subscribe_user, get_user_subscriptions
from billing.services.stripe_service import create_checkout_session
from apis.models import API
from apis.services.key_service import generate_api_key, get_user_api_keys


class SubscribeView(APIView):
    """Subscribe to an API (free plan) or get checkout URL (premium)."""
    
    def post(self, request, api_id):
        api = get_object_or_404(API, id=api_id, status="PUBLISHED", is_approved=True)
        plan = request.data.get("plan", "FREE")
        
        if plan == "FREE":
            # Direct subscription for free plan
            sub = subscribe_user(request.user, api, "FREE")
            api_key = generate_api_key(request.user, api)
            
            return Response({
                "subscription_id": sub.id,
                "plan": sub.plan,
                "api_key": api_key.key,
            }, status=status.HTTP_201_CREATED)
        
        elif plan == "PREMIUM":
            # Create Stripe checkout session
            checkout_url = create_checkout_session(request.user, api, "PREMIUM")
            
            if not checkout_url:
                return Response(
                    {"error": "Payment service unavailable"},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            
            return Response({"checkout_url": checkout_url})
        
        return Response(
            {"error": "Plan must be FREE or PREMIUM"},
            status=status.HTTP_400_BAD_REQUEST
        )


class MySubscriptionsView(APIView):
    """List current user's subscriptions."""
    
    def get(self, request):
        subs = get_user_subscriptions(request.user)
        
        data = [{
            "id": sub.id,
            "api_id": sub.api.id,
            "api_name": sub.api.name,
            "plan": sub.plan,
            "is_active": sub.is_active,
            "created_at": sub.created_at,
        } for sub in subs]
        
        return Response(data)


class CancelSubscriptionView(APIView):
    """Cancel a subscription."""
    
    def post(self, request, subscription_id):
        sub = get_object_or_404(
            Subscription, 
            id=subscription_id, 
            user=request.user
        )
        
        sub.is_active = False
        sub.save()
        
        return Response({"cancelled": True})


class MyAPIKeysView(APIView):
    """List current user's API keys."""
    
    def get(self, request):
        keys = get_user_api_keys(request.user)
        
        data = [{
            "id": key.id,
            "api_id": key.api.id,
            "api_name": key.api.name,
            "key": key.key,
            "is_active": key.is_active,
            "expires_at": key.expires_at,
            "created_at": key.created_at,
        } for key in keys]
        
        return Response(data)


class RevokeAPIKeyView(APIView):
    """Revoke an API key."""
    
    def post(self, request, key_id):
        from apis.models import APIKey
        
        api_key = get_object_or_404(
            APIKey,
            id=key_id,
            user=request.user
        )
        
        api_key.is_active = False
        api_key.save()
        
        return Response({"revoked": True})