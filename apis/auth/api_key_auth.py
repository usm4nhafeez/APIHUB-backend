from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from apis.models import APIKey
from django.utils import timezone


class APIKeyAuthentication(BaseAuthentication):
    keyword = "Api-Key"

    def authenticate(self, request):
        key = request.headers.get("X-API-KEY")
        if not key:
            return None  # let other auth methods try

        try:
            api_key = APIKey.objects.select_related("api").get(
                key=key,
                is_active=True
            )
        except APIKey.DoesNotExist:
            raise AuthenticationFailed("Invalid API key")

        if api_key.expires_at and api_key.expires_at < timezone.now():
            raise AuthenticationFailed("API key expired")

        request.api_key = api_key
        request.api = api_key.api

        return (api_key.user, None)
