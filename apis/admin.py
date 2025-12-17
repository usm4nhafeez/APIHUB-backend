from django.contrib import admin
from apis.models import API, APIEndpoint, APIKey


@admin.register(API)
class APIAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "status", "is_approved", "created_at")
    list_filter = ("status", "is_approved")
    search_fields = ("name", "owner__email")
    readonly_fields = ("created_at",)


@admin.register(APIEndpoint)
class APIEndpointAdmin(admin.ModelAdmin):
    list_display = ("api", "method", "path")
    list_filter = ("method", "api")


@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):
    list_display = ("user", "api", "is_active", "created_at", "expires_at")
    list_filter = ("is_active", "api")
    search_fields = ("user__email", "key")