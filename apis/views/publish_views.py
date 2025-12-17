from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from apis.models import API, APIEndpoint
from accounts.permissions import IsSellerOrAdmin


class MyAPIsView(APIView):
    """List APIs owned by current user."""
    permission_classes = [IsSellerOrAdmin]
    
    def get(self, request):
        apis = API.objects.filter(owner=request.user).values(
            "id", "name", "status", "is_approved", "created_at"
        )
        return Response(list(apis))


class CreateAPIView(APIView):
    """Create a new API."""
    permission_classes = [IsSellerOrAdmin]
    
    def post(self, request):
        data = request.data
        
        api = API.objects.create(
            name=data.get("name"),
            description=data.get("description", ""),
            base_url=data.get("base_url"),
            owner=request.user,
            status="DRAFT",
        )
        
        # Create endpoints if provided
        endpoints = data.get("endpoints", [])
        for ep in endpoints:
            APIEndpoint.objects.create(
                api=api,
                path=ep.get("path"),
                method=ep.get("method", "GET"),
                description=ep.get("description", ""),
            )
        
        return Response({
            "id": api.id,
            "name": api.name,
            "status": api.status,
        }, status=status.HTTP_201_CREATED)


class APIDetailView(APIView):
    """Get, update, or delete an API."""
    permission_classes = [IsSellerOrAdmin]
    
    def get(self, request, api_id):
        api = get_object_or_404(API, id=api_id, owner=request.user)
        endpoints = list(api.endpoints.values("id", "path", "method", "description"))
        
        return Response({
            "id": api.id,
            "name": api.name,
            "description": api.description,
            "base_url": api.base_url,
            "status": api.status,
            "is_approved": api.is_approved,
            "endpoints": endpoints,
        })
    
    def put(self, request, api_id):
        api = get_object_or_404(API, id=api_id, owner=request.user)
        data = request.data
        
        api.name = data.get("name", api.name)
        api.description = data.get("description", api.description)
        api.base_url = data.get("base_url", api.base_url)
        api.save()
        
        return Response({"updated": True})
    
    def delete(self, request, api_id):
        api = get_object_or_404(API, id=api_id, owner=request.user)
        api.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class SubmitForApprovalView(APIView):
    """Submit API for admin approval."""
    permission_classes = [IsSellerOrAdmin]
    
    def post(self, request, api_id):
        api = get_object_or_404(API, id=api_id, owner=request.user)
        
        if api.status != "DRAFT":
            return Response(
                {"error": "Only draft APIs can be submitted"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        api.status = "PENDING"
        api.save()
        
        return Response({"status": api.status})