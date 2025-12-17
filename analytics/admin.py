from django.contrib import admin
from analytics.models import APIUsageEvent

@admin.register(APIUsageEvent)
class APIUsageEventAdmin(admin.ModelAdmin):
    list_display = ("api", "endpoint", "status_code", "response_time_ms", "created_at")
    list_filter = ("status_code", "api")
