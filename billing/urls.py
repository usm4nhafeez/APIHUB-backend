from django.urls import path
from billing.webhooks.stripe_webhook import stripe_webhook

urlpatterns = [
    path("stripe/webhook/", stripe_webhook),
]