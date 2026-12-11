from rest_framework.permissions import SAFE_METHODS, BasePermission


class EsAdministradorOSoloLectura(BasePermission):
    """
    Permite consultas (GET, HEAD, OPTIONS) a cualquier usuario autenticado,
    pero restringe creación, edición y eliminación a administradores (is_staff=True).
    """

    message = (
        "Acceso denegado. Solo los administradores pueden crear, modificar "
        "o eliminar categorías y equipos."
    )

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return bool(request.user.is_staff)


class EsPropietarioPrestamoOAdministrador(BasePermission):
    """
    Permite a un administrador acceder o gestionar cualquier préstamo,
    y a un usuario común únicamente sus propios préstamos.
    """

    message = (
        "Acceso denegado. No tiene permisos para consultar o gestionar "
        "préstamos pertenecientes a otro usuario."
    )

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        return bool(request.user.is_staff or obj.solicitante_id == request.user.id)
