import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_SECRET_KEY


def create_checkout_session(user, api, plan: str) -> str:
    """Create Stripe checkout session and return URL."""
    
    if plan == "FREE":
        # For free plans, no payment needed
        return None
    
    price_amount = 1000  # $10.00 in cents
    
    session = stripe.checkout.Session.create(
        mode="payment",
        payment_method_types=["card"],
        line_items=[{
            "price_data": {
                "currency": "usd",
                "product_data": {
                    "name": f"{api.name} - {plan} Plan"
                },
                "unit_amount": price_amount,
            },
            "quantity": 1,
        }],
        success_url=f"{settings.FRONTEND_URL}/subscription/success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{settings.FRONTEND_URL}/subscription/cancel",
        metadata={
            "user_id": str(user.id),
            "api_id": str(api.id),
            "plan": plan,
        }
    )
    
    return session.url