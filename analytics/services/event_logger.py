from analytics.models import APIUsageEvent

def log_api_event(api, api_key, endpoint, method, status, time_ms):
    APIUsageEvent.objects.create(
        api=api,
        api_key=api_key,
        endpoint=endpoint,
        method=method,
        status_code=status,
        response_time_ms=time_ms,
        is_error=status >= 400,
    )
