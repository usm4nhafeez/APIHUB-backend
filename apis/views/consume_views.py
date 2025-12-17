import time
import requests as http_requests

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication

from apis.auth.api_key_auth import APIKeyAuthentication
from analytics.services.event_logger import log_api_event
from billing.services.subscription_service import can_consume_api


class ConsumeAPIView(APIView):
    """Proxy requests to subscribed APIs."""
    authentication_classes = [APIKeyAuthentication, JWTAuthentication]
    permission_classes = []

    def post(self, request):
        # These are set by APIKeyAuthentication
        api = getattr(request, "api", None)
        api_key = getattr(request, "api_key", None)
        
        if not api or not api_key:
            return Response(
                {"error": "Valid API key required"},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        user = request.user
        
        # Check subscription
        if not can_consume_api(user, api):
            return Response(
                {"error": "Active subscription required"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Extract request details
        method = request.data.get("method", "GET")
        path = request.data.get("path", "")
        headers = request.data.get("headers", {})
        params = request.data.get("params", {})
        body = request.data.get("body")
        
        # Forward request
        start = time.time()
        
        try:
            url = api.base_url.rstrip("/") + "/" + path.lstrip("/")
            response = http_requests.request(
                method=method,
                url=url,
                headers=headers,
                params=params,
                json=body,
                timeout=30,
            )
            status_code = response.status_code
            
            try:
                data = response.json()
            except ValueError:
                data = {"text": response.text}
                
        except http_requests.Timeout:
            status_code = 504
            data = {"error": "Upstream timeout"}
        except http_requests.RequestException as e:
            status_code = 502
            data = {"error": f"Upstream error: {str(e)}"}
        
        duration = int((time.time() - start) * 1000)
        
        # Log analytics
        log_api_event(
            api=api,
            api_key=api_key,
            endpoint=path,
            method=method,
            status=status_code,
            time_ms=duration,
        )
        
        return Response(data, status=status_code)