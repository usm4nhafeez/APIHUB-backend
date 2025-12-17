from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Count, Avg, Q
from django.db.models.functions import TruncDate  # ADD THIS
from django.utils import timezone
from datetime import timedelta

from analytics.models import APIUsageEvent
from apis.models import API
from accounts.permissions import IsSellerOrAdmin


class APIAnalyticsView(APIView):
    """Get analytics for a specific API (owner only)."""
    permission_classes = [IsSellerOrAdmin]
    
    def get(self, request, api_id):
        api = get_object_or_404(API, id=api_id, owner=request.user)
        
        days = int(request.query_params.get("days", 7))
        since = timezone.now() - timedelta(days=days)
        
        events = APIUsageEvent.objects.filter(api=api, created_at__gte=since)
        
        stats = events.aggregate(
            total_calls=Count("id"),
            error_count=Count("id", filter=Q(is_error=True)),
            avg_response_ms=Avg("response_time_ms"),
        )
        
        # FIXED: Use TruncDate instead of .extra()
        daily = (
            events
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(count=Count("id"))
            .order_by("date")
        )
        
        return Response({
            "api_id": api.id,
            "api_name": api.name,
            "period_days": days,
            "total_calls": stats["total_calls"] or 0,
            "error_count": stats["error_count"] or 0,
            "avg_response_ms": round(stats["avg_response_ms"] or 0, 2),
            "error_rate": round((stats["error_count"] or 0) / max(stats["total_calls"] or 1, 1) * 100, 2),
            "daily": list(daily),
        })