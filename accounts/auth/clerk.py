import jwt
import requests
from django.conf import settings
from django.core.cache import cache
from rest_framework.exceptions import AuthenticationFailed


def get_clerk_jwks():
    """Fetch and cache Clerk JWKS."""
    cached = cache.get("clerk_jwks")
    if cached:
        return cached
    
    if not settings.CLERK_JWKS_URL:
        raise AuthenticationFailed("Clerk not configured")
    
    try:
        response = requests.get(settings.CLERK_JWKS_URL, timeout=5)
        response.raise_for_status()
        jwks = response.json()
        cache.set("clerk_jwks", jwks, 3600)  # Cache 1 hour
        return jwks
    except requests.RequestException as e:
        raise AuthenticationFailed(f"Auth service unavailable: {e}")


def verify_clerk_token(token: str) -> dict:
    """Verify Clerk JWT token and return payload."""
    if not token:
        raise AuthenticationFailed("No token provided")
    
    try:
        jwks = get_clerk_jwks()
        unverified_header = jwt.get_unverified_header(token)
        
        # Find matching key
        key = next(
            (k for k in jwks.get("keys", []) if k.get("kid") == unverified_header.get("kid")),
            None
        )
        if not key:
            raise AuthenticationFailed("Token signing key not found")
        
        # Decode and verify
        from jwt import PyJWKClient
        signing_key = PyJWKClient(settings.CLERK_JWKS_URL).get_signing_key_from_jwt(token)
        
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            audience=settings.CLERK_AUDIENCE if settings.CLERK_AUDIENCE else None,
            options={"verify_aud": bool(settings.CLERK_AUDIENCE)},
        )
        return payload
        
    except jwt.ExpiredSignatureError:
        raise AuthenticationFailed("Token expired")
    except jwt.InvalidTokenError as e:
        raise AuthenticationFailed(f"Invalid token: {e}")