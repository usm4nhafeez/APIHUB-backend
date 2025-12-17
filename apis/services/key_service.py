import secrets
from datetime import timedelta
from django.utils import timezone
from apis.models import APIKey


def generate_api_key(user, api, expires_in_days: int = None) -> APIKey:
    """Generate a new API key for a user-api subscription."""
    key = secrets.token_urlsafe(32)
    
    expires_at = None
    if expires_in_days:
        expires_at = timezone.now() + timedelta(days=expires_in_days)
    
    return APIKey.objects.create(
        user=user,
        api=api,
        key=key,
        expires_at=expires_at,
    )


def revoke_api_key(key: str) -> bool:
    """Revoke an API key."""
    updated = APIKey.objects.filter(key=key).update(is_active=False)
    return updated > 0


def get_user_api_keys(user, api=None):
    """Get all API keys for a user, optionally filtered by API."""
    qs = APIKey.objects.filter(user=user, is_active=True)
    if api:
        qs = qs.filter(api=api)
    return qs.select_related("api")