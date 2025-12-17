from django.db import models
from apis.models import API, APIKey


class APIUsageEvent(models.Model):
    api = models.ForeignKey(API, on_delete=models.CASCADE, null=True, blank=True)
    api_key = models.ForeignKey(APIKey, on_delete=models.SET_NULL, null=True, blank=True)
    endpoint = models.CharField(max_length=500)
    method = models.CharField(max_length=10)
    status_code = models.IntegerField()
    response_time_ms = models.IntegerField()
    is_error = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [
            models.Index(fields=["api", "created_at"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["api_key", "created_at"]),
        ]
        ordering = ["-created_at"]