import time
import requests
from urllib.parse import urlparse

# Block internal URLs for security
BLOCKED_HOSTS = {
    "localhost",
    "127.0.0.1",
    "0.0.0.0",
    "169.254.169.254",  # AWS metadata
    "metadata.google.internal",
}


def execute_test_request(method: str, url: str, headers: dict, params: dict, body: dict) -> dict:
    """Execute a test API request with safety checks."""
    
    # Validate URL
    try:
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return {"error": "Invalid URL format"}
        if parsed.hostname in BLOCKED_HOSTS:
            return {"error": "URL not allowed"}
        if parsed.scheme not in ("http", "https"):
            return {"error": "Only HTTP/HTTPS allowed"}
    except Exception:
        return {"error": "Invalid URL"}
    
    # Execute request
    start = time.time()
    
    try:
        response = requests.request(
            method=method.upper(),
            url=url,
            headers=headers or {},
            params=params or {},
            json=body if body else None,
            timeout=10,
            allow_redirects=True,
        )
        duration = int((time.time() - start) * 1000)
        
        # Try to parse JSON
        try:
            data = response.json()
        except ValueError:
            data = response.text[:5000]  # Limit text response
        
        return {
            "status": response.status_code,
            "time_ms": duration,
            "headers": dict(response.headers),
            "data": data,
        }
        
    except requests.Timeout:
        return {"error": "Request timeout (10s)", "status": 504}
    except requests.RequestException as e:
        return {"error": str(e), "status": 0}