from django.urls import path
from billing.webhooks.stripe_webhook import stripe_webhook
from billing.views import (
    SubscribeView,
    MySubscriptionsView,
    CancelSubscriptionView,
    MyAPIKeysView,
    RevokeAPIKeyView,
)

urlpatterns = [
    # Stripe webhook
    path("stripe/webhook/", stripe_webhook),
    
    # Subscriptions
    path("subscribe/<int:api_id>/", SubscribeView.as_view()),
    path("subscriptions/", MySubscriptionsView.as_view()),
    path("subscriptions/<int:subscription_id>/cancel/", CancelSubscriptionView.as_view()),
    
    # API Keys
    path("keys/", MyAPIKeysView.as_view()),
    path("keys/<int:key_id>/revoke/", RevokeAPIKeyView.as_view()),
]