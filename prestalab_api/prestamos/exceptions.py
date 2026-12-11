from rest_framework.exceptions import (
    MethodNotAllowed,
    NotAuthenticated,
    ParseError,
    UnsupportedMediaType,
)
from rest_framework.views import exception_handler
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError


def manejador_excepciones_api(exc, context):
    """
    Normaliza los mensajes de error de DRF y SimpleJWT en español claro
    conservando los códigos de estado HTTP estándar.
    """
    response = exception_handler(exc, context)
    if response is None:
        return None

    request = context.get("request")

    if isinstance(exc, NotAuthenticated):
        response.data = {
            "detail": (
                "Autenticación requerida. Debe enviar un token JWT válido en el "
                "encabezado Authorization (Bearer <token>)."
            )
        }
    elif isinstance(exc, (InvalidToken, TokenError)):
        response.data = {
            "detail": "El token JWT proporcionado es inválido o ha expirado.",
            "code": "token_not_valid",
        }
    elif isinstance(exc, ParseError):
        response.data = {
            "detail": "El cuerpo de la solicitud no contiene un formato JSON válido."
        }
    elif isinstance(exc, UnsupportedMediaType):
        response.data = {
            "detail": (
                "Formato de contenido no soportado. Utilice el encabezado "
                "Content-Type: application/json."
            )
        }
    elif isinstance(exc, MethodNotAllowed):
        metodo = getattr(request, "method", "")
        ruta = getattr(request, "path", "")
        if metodo == "DELETE" and "/prestamos/" in ruta:
            response.data = {
                "detail": (
                    f'Método "{metodo}" no permitido. Los préstamos no pueden '
                    "eliminarse mediante la API para conservar el historial."
                )
            }
        else:
            response.data = {
                "detail": f'El método HTTP "{metodo}" no está permitido en este endpoint.'
            }

    return response
