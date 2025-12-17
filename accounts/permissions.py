from rest_framework.permissions import BasePermission


def role_required(*roles):
    """
    Factory function to create role-based permission classes.
    
    Usage:
        permission_classes = [role_required("ADMIN")]
        permission_classes = [role_required("ADMIN", "SELLER")]
    """
    class RolePermission(BasePermission):
        def has_permission(self, request, view):
            if not request.user or not request.user.is_authenticated:
                return False
            return request.user.role in roles
    
    return RolePermission


# Convenience classes for common use
class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == "ADMIN"
        )


class IsSeller(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == "SELLER"
        )


class IsSellerOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role in ("SELLER", "ADMIN")
        )