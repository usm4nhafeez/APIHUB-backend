from billing.models import Subscription
from common.constants import SUBSCRIPTION_PLANS


def can_consume_api(user, api) -> bool:
    """Check if user has active subscription for API."""
    return Subscription.objects.filter(
        user=user,
        api=api,
        is_active=True
    ).exists()


def get_user_subscriptions(user):
    """Get all active subscriptions for a user."""
    return Subscription.objects.filter(
        user=user,
        is_active=True
    ).select_related("api")


def subscribe_user(user, api, plan: str) -> Subscription:
    """Create or reactivate subscription."""
    sub, created = Subscription.objects.update_or_create(
        user=user,
        api=api,
        defaults={"plan": plan, "is_active": True}
    )
    return sub