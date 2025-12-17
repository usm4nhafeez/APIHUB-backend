from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

def health_check(request):
    return JsonResponse({"status": "ok"})

urlpatterns = [
    path("", health_check),
    path("health/", health_check),
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("accounts.urls")),
    path("api/v1/apis/", include("apis.urls")),
    path("api/v1/billing/", include("billing.urls")),
    path("api/v1/admin/", include("adminpanel.urls")),
    path("api/v1/analytics/", include("analytics.urls")),
    path("api/v1/marketplace/", include("marketplace.urls")),
]