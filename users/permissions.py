from rest_framework.permissions import BasePermission

from .models import CustomUser


class IsVerified(BasePermission):
    def has_permission(self, request, view):
        return request.user.auth_status == CustomUser.AuthStatus.VERIFY



class IsDone(BasePermission):
    def has_permission(self, request, view):
        return request.user.auth_status == CustomUser.AuthStatus.DONE