from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User
from accounts.auth.clerk import verify_clerk_token


class ClerkLoginView(APIView):
    """Exchange Clerk token for Django JWT tokens."""
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return Response(
                {"error": "Authorization header must be: Bearer <token>"},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        clerk_token = auth_header.replace("Bearer ", "")
        
        try:
            payload = verify_clerk_token(clerk_token)
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Extract email from Clerk payload
        email_data = payload.get("email_addresses", [])
        if not email_data:
            return Response(
                {"error": "No email in Clerk token"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        email = email_data[0].get("email_address")
        clerk_id = payload.get("sub")
        
        # Get or create user
        user, created = User.objects.get_or_create(
            email=email,
            defaults={"role": User.Role.CONSUMER}
        )
        
        # Update clerk_user_id if changed
        if user.clerk_user_id != clerk_id:
            user.clerk_user_id = clerk_id
            user.save(update_fields=["clerk_user_id"])
        
        # Generate Django JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role,
            }
        })


class MeView(APIView):
    """Get current user info."""
    
    def get(self, request):
        return Response({
            "id": request.user.id,
            "email": request.user.email,
            "role": request.user.role,
        })