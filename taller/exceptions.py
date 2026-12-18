"""Manejadores para errores de la API con respuestas JSON uniformes."""

from django.http import JsonResponse
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    """Delega los errores de DRF a su manejador estándar."""
    return exception_handler(exc, context)


def bad_request(request, exception=None):
    """Devuelve la respuesta para solicitudes incorrectas."""
    return JsonResponse({'detail': 'Solicitud incorrecta.'}, status=400)


def forbidden(request, exception=None):
    """Devuelve la respuesta para solicitudes sin autorización."""
    return JsonResponse({'detail': 'Acceso prohibido.'}, status=403)


def not_found(request, exception=None):
    """Devuelve la respuesta cuando no existe el recurso solicitado."""
    return JsonResponse({'detail': 'Recurso no encontrado.'}, status=404)


def server_error(request):
    """Devuelve la respuesta para errores internos del servidor."""
    return JsonResponse({'detail': 'Error interno del servidor.'}, status=500)
