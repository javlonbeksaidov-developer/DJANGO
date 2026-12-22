from rest_framework.permissions import (
    AllowAny,
    BasePermission,
    IsAdminUser,
    IsAuthenticated,
    IsAuthenticatedOrReadOnly,
)


class IsSuperUser(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_superuser)


class IsCashierUser(BasePermission):
    def has_object_permission(self, request, view, obj):
        return super().has_object_permission(request, view, obj)


class IsSuperAdminOrCashier(BasePermission):
    def has_permission(self, request, view):
        return any(
            perm().has_permission(request, view)
            for perm in (IsSuperUser, IsAdminUser, IsCashierUser)
        )
