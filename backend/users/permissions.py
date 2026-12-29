from rest_framework.permissions import BasePermission, SAFE_METHODS

from users.models import User


class IsAdmin(BasePermission):
    """Accès réservé au rôle ADMIN."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
        )


class IsGestionnaire(BasePermission):
    """Accès réservé au rôle GESTIONNAIRE."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.GESTIONNAIRE
        )


class IsMagasinier(BasePermission):
    """Accès réservé au rôle MAGASINIER."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.MAGASINIER
        )


class IsAdminOrGestionnaire(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in {User.Role.ADMIN, User.Role.GESTIONNAIRE}
        )


class IsAdminOrMagasinier(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in {User.Role.ADMIN, User.Role.MAGASINIER}
        )


class ReadOnlyOrAdminGestionnaire(BasePermission):
    """Lecture pour tout utilisateur authentifié, écriture ADMIN / GESTIONNAIRE."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return request.user.role in {User.Role.ADMIN, User.Role.GESTIONNAIRE}
