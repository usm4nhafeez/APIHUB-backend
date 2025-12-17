from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.shortcuts import get_object_or_404
from django.db.models import Count

from apis.models import API


class PublicAPIListView(APIView):
    """Public marketplace - list published APIs."""
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        search = request.query_params.get("search", "")
        
        qs = API.objects.filter(status="PUBLISHED", is_approved=True)
        
        if search:
            qs = qs.filter(name__icontains=search)
        
        # Add subscription count
        qs = qs.annotate(subscribers=Count("subscription"))
        
        apis = qs.values(
            "id", "name", "description", "created_at", "subscribers"
        ).order_by("-subscribers", "-created_at")[:50]
        
        return Response(list(apis))


class PublicAPIDetailView(APIView):
    """Public API detail page."""
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, api_id):
        api = get_object_or_404(
            API.objects.filter(status="PUBLISHED", is_approved=True),
            id=api_id
        )
        
        endpoints = list(api.endpoints.values("id", "path", "method", "description"))
        
        return Response({
            "id": api.id,
            "name": api.name,
            "description": api.description,
            "base_url": api.base_url,
            "endpoints": endpoints,
            "owner": api.owner.email,
            "created_at": api.created_at,
        })