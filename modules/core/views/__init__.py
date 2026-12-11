from django.db import DatabaseError, connection
from django.http import JsonResponse

from .design import design_system

__all__ = ["design_system", "health"]


def health(request):
    try:
        connection.ensure_connection()
    except DatabaseError:
        return JsonResponse({"status": "unavailable"}, status=503)

    return JsonResponse({"status": "ok"})
