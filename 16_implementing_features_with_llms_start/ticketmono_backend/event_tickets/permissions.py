from django.contrib.auth import get_user_model
from rest_framework.permissions import BasePermission

User = get_user_model()


class IsEventOrganizer(BasePermission):
    def has_permission(self, request, view):
        return getattr(request.user, "role", None) == User.ROLE_EVENT_ORGANIZER
