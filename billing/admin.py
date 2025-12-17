from django.contrib import admin
from billing.models import Subscription, Payment


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "api", "plan", "is_active", "created_at")
    list_filter = ("plan", "is_active")
    search_fields = ("user__email", "api__name")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("user", "subscription", "amount", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("user__email",)