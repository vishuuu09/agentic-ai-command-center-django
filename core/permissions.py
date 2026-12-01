from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsProjectOwner(BasePermission):
    """Allow access only when the authenticated user owns the project."""
    def has_object_permission(self, request, view, obj):
        if hasattr(obj, "owner_id"):
            return obj.owner_id == request.user.id
        if hasattr(obj, "project"):
            return obj.project.owner_id == request.user.id
        return False
