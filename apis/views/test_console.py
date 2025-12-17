from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.throttling import AnonRateThrottle

from apis.services.test_executor import execute_test_request


class TestConsoleThrottle(AnonRateThrottle):
    rate = "10/minute"


class TestConsoleView(APIView):
    """Public API test console with rate limiting."""
    authentication_classes = []
    permission_classes = []
    throttle_classes = [TestConsoleThrottle]

    def post(self, request):
        method = request.data.get("method", "GET")
        url = request.data.get("url")
        headers = request.data.get("headers", {})
        params = request.data.get("params", {})
        body = request.data.get("body")
        
        if not url:
            return Response(
                {"error": "URL is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        result = execute_test_request(method, url, headers, params, body)
        return Response(result)