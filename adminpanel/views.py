from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.db.models import Sum, Count

from accounts.permissions import IsAdmin
from accounts.models import User
from apis.models import API
from billing.models import Subscription, Payment


class AdminDashboardView(APIView):
    """Admin dashboard overview."""
    permission_classes = [IsAdmin]

    def get(self, request):
        revenue = Payment.objects.filter(status="success").aggregate(
            total=Sum("amount")
        )
        
        return Response({
            "users": {
                "total": User.objects.count(),
                "active": User.objects.filter(is_active=True).count(),
            },
            "apis": {
                "total": API.objects.count(),
                "published": API.objects.filter(status="PUBLISHED").count(),
                "pending": API.objects.filter(status="PENDING").count(),
            },
            "subscriptions": Subscription.objects.filter(is_active=True).count(),
            "revenue": revenue["total"] or 0,
        })


class AdminAPIListView(APIView):
    """List all APIs for admin."""
    permission_classes = [IsAdmin]

    def get(self, request):
        status_filter = request.query_params.get("status")
        
        qs = API.objects.select_related("owner")
        if status_filter:
            qs = qs.filter(status=status_filter)
        
        apis = qs.values(
            "id", "name", "status", "is_approved", 
            "created_at", "owner__email"
        )
        return Response(list(apis))


class APIApprovalView(APIView):
    """Approve or reject API."""
    permission_classes = [IsAdmin]

    def post(self, request, api_id):
        api = get_object_or_404(API, id=api_id)
        action = request.data.get("action")  # "approve" or "reject"
        
        if action == "approve":
            api.status = "PUBLISHED"
            api.is_approved = True
        elif action == "reject":
            api.status = "REJECTED"
            api.is_approved = False
        else:
            return Response(
                {"error": "Action must be 'approve' or 'reject'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        api.save()
        return Response({"status": api.status})


class UserListView(APIView):
    """List all users."""
    permission_classes = [IsAdmin]

    def get(self, request):
        users = User.objects.values(
            "id", "email", "role", "is_active", "created_at"
        )
        return Response(list(users))


class UserBlockView(APIView):
    """Block/unblock user."""
    permission_classes = [IsAdmin]

    def post(self, request, user_id):
        user = get_object_or_404(User, id=user_id)
        
        if user.role == "ADMIN":
            return Response(
                {"error": "Cannot block admin users"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.is_active = not user.is_active
        user.save()
        
        return Response({
            "user_id": user.id,
            "is_active": user.is_active,
        })