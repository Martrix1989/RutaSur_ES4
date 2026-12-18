"""Resolución de roles y permisos para las operaciones de la API."""

from rest_framework.permissions import BasePermission, SAFE_METHODS


def rol_usuario(user):
    """Obtiene el rol reconocido para el usuario autenticado."""
    if not user.is_authenticated:
        return None
    if user.is_superuser or user.groups.filter(name='Administrador').exists():
        return 'Administrador'
    if user.groups.filter(name='Tecnico').exists():
        return 'Tecnico'
    if user.groups.filter(name='Cliente').exists():
        return 'Cliente'
    return None


class PermisoTaller(BasePermission):
    """Aplica permisos de lectura y escritura según el rol del usuario."""

    message = 'No tiene permisos para realizar esta operación.'

    def has_permission(self, request, view):
        """Evalúa si el rol puede realizar el método HTTP solicitado."""
        rol = rol_usuario(request.user)
        if rol == 'Administrador':
            return True
        if rol == 'Tecnico':
            return request.method in SAFE_METHODS or (
                view.basename == 'ordenes' and request.method in ('POST', 'PUT')
            )
        return rol == 'Cliente' and request.method in SAFE_METHODS
