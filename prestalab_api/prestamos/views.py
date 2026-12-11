from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Categoria, Equipo, Prestamo
from .permissions import (
    EsAdministradorOSoloLectura,
    EsPropietarioPrestamoOAdministrador,
)
from .serializers import (
    CategoriaSerializer,
    DevolucionPrestamoSerializer,
    EquipoSerializer,
    PrestamoSerializer,
)


class PrestaLabTokenObtainPairSerializer(TokenObtainPairSerializer):
    default_error_messages = {
        "no_active_account": (
            "Credenciales inválidas. No se encontró una cuenta activa con los "
            "datos proporcionados."
        )
    }


class PrestaLabTokenObtainPairView(TokenObtainPairView):
    serializer_class = PrestaLabTokenObtainPairSerializer


def obtener_o_404(origen, mensaje_error, **filtros):
    manejador = origen.objects if hasattr(origen, "objects") else origen
    modelo = origen if hasattr(origen, "objects") else origen.model
    try:
        return manejador.get(**filtros)
    except modelo.DoesNotExist as exc:
        raise NotFound(detail=mensaje_error) from exc


def interpretar_filtro_booleano(nombre_parametro, valor_crudo):
    valor = valor_crudo.strip().lower()
    if valor in ("true", "1"):
        return True
    if valor in ("false", "0"):
        return False
    raise ValidationError(
        {
            nombre_parametro: (
                f'Valor de filtro inválido "{valor_crudo}". Utilice true o false.'
            )
        }
    )


def verificar_permiso_prestamo(request, prestamo):
    permiso = EsPropietarioPrestamoOAdministrador()
    if not permiso.has_object_permission(request, None, prestamo):
        raise PermissionDenied(detail=permiso.message)


# ---------------------------------------------------------------------------
# Categorías
# ---------------------------------------------------------------------------


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated, EsAdministradorOSoloLectura])
def listar_categorias(request):
    if request.method == "GET":
        categorias = Categoria.objects.all().order_by("id")
        serializer = CategoriaSerializer(categorias, many=True)
        return Response(serializer.data)

    with transaction.atomic():
        serializer = CategoriaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated, EsAdministradorOSoloLectura])
def detalle_categoria(request, pk):
    categoria = obtener_o_404(
        Categoria, "La categoría solicitada no existe.", pk=pk
    )

    if request.method == "GET":
        return Response(CategoriaSerializer(categoria).data)

    if request.method == "DELETE":
        try:
            with transaction.atomic():
                categoria.delete()
        except ProtectedError:
            return Response(
                {
                    "detail": (
                        "No se puede eliminar la categoría porque tiene equipos asociados."
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)

    with transaction.atomic():
        serializer = CategoriaSerializer(
            categoria,
            data=request.data,
            partial=request.method == "PATCH",
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
    return Response(serializer.data)


# ---------------------------------------------------------------------------
# Equipos
# ---------------------------------------------------------------------------


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated, EsAdministradorOSoloLectura])
def listar_equipos(request):
    if request.method == "GET":
        equipos = (
            Equipo.objects.select_related("categoria")
            .con_disponibilidad()
            .order_by("id")
        )

        filtro_activo = request.query_params.get("activo")
        if filtro_activo is not None:
            es_activo = interpretar_filtro_booleano("activo", filtro_activo)
            equipos = equipos.filter(activo=es_activo)

        filtro_categoria = request.query_params.get("categoria")
        if filtro_categoria is not None:
            if not filtro_categoria.strip().isdigit():
                raise ValidationError(
                    {"categoria": "El filtro categoria debe ser un número entero."}
                )
            equipos = equipos.filter(categoria_id=int(filtro_categoria.strip()))

        filtro_disponible = request.query_params.get("disponible")
        if filtro_disponible is not None:
            es_disponible = interpretar_filtro_booleano(
                "disponible", filtro_disponible
            )
            if es_disponible:
                equipos = equipos.filter(activo=True, _tiene_prestamo_vigente=False)
            else:
                equipos = equipos.exclude(activo=True, _tiene_prestamo_vigente=False)

        serializer = EquipoSerializer(equipos, many=True)
        return Response(serializer.data)

    with transaction.atomic():
        serializer = EquipoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated, EsAdministradorOSoloLectura])
def detalle_equipo(request, pk):
    equipo = obtener_o_404(
        Equipo.objects.select_related("categoria").con_disponibilidad(),
        "El equipo solicitado no existe.",
        pk=pk,
    )

    if request.method == "GET":
        return Response(EquipoSerializer(equipo).data)

    if request.method == "DELETE":
        try:
            with transaction.atomic():
                equipo.delete()
        except ProtectedError:
            return Response(
                {
                    "detail": (
                        "No se puede eliminar el equipo porque tiene préstamos "
                        "registrados en el historial. Puede marcarlo como inactivo "
                        "(activo: false) para conservar el historial."
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)

    with transaction.atomic():
        serializer = EquipoSerializer(
            equipo,
            data=request.data,
            partial=request.method == "PATCH",
        )
        serializer.is_valid(raise_exception=True)
        instancia = serializer.save()
        if hasattr(instancia, "_tiene_prestamo_vigente"):
            delattr(instancia, "_tiene_prestamo_vigente")
    return Response(EquipoSerializer(instancia).data)


# ---------------------------------------------------------------------------
# Préstamos y devoluciones
# ---------------------------------------------------------------------------


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def listar_prestamos(request):
    if request.method == "GET":
        prestamos = Prestamo.objects.select_related(
            "equipo", "equipo__categoria", "solicitante"
        ).order_by("id")
        if not request.user.is_staff:
            prestamos = prestamos.filter(solicitante=request.user)

        filtro_vigente = request.query_params.get("vigente")
        if filtro_vigente is not None:
            es_vigente = interpretar_filtro_booleano("vigente", filtro_vigente)
            prestamos = prestamos.filter(fecha_devolucion__isnull=es_vigente)

        serializer = PrestamoSerializer(prestamos, many=True)
        return Response(serializer.data)

    serializer = PrestamoSerializer(data=request.data)
    with transaction.atomic():
        serializer.is_valid(raise_exception=True)
        equipo_bloqueado = Equipo.objects.select_for_update().get(
            pk=serializer.validated_data["equipo"].pk
        )
        if not equipo_bloqueado.activo:
            return Response(
                {"equipo": ["Un equipo inactivo no puede prestarse."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if Prestamo.objects.filter(
            equipo=equipo_bloqueado, fecha_devolucion__isnull=True
        ).exists():
            return Response(
                {
                    "equipo": [
                        "El equipo seleccionado ya tiene un préstamo vigente y no está disponible."
                    ]
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            serializer.save(solicitante=request.user)
        except IntegrityError:
            return Response(
                {
                    "equipo": [
                        "El equipo seleccionado ya tiene un préstamo vigente y no está disponible."
                    ]
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["GET", "PUT", "PATCH"])
@permission_classes([IsAuthenticated])
def detalle_prestamo(request, pk):
    """
    Consulta un préstamo o actualiza su observación.
    DELETE no está habilitado para conservar el historial de préstamos (405).
    """
    prestamo = obtener_o_404(
        Prestamo.objects.select_related("equipo", "equipo__categoria", "solicitante"),
        "El préstamo solicitado no existe.",
        pk=pk,
    )
    verificar_permiso_prestamo(request, prestamo)

    if request.method == "GET":
        return Response(PrestamoSerializer(prestamo).data)

    with transaction.atomic():
        serializer = PrestamoSerializer(
            prestamo,
            data=request.data,
            partial=request.method == "PATCH",
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
    return Response(serializer.data)


@api_view(["POST", "PATCH"])
@permission_classes([IsAuthenticated])
def devolver_prestamo(request, pk):
    """
    Registra automáticamente la fecha y hora de devolución de un préstamo vigente.
    """
    with transaction.atomic():
        prestamo = obtener_o_404(
            Prestamo.objects.select_for_update().select_related(
                "equipo", "equipo__categoria", "solicitante"
            ),
            "El préstamo solicitado no existe.",
            pk=pk,
        )
        verificar_permiso_prestamo(request, prestamo)

        serializer = DevolucionPrestamoSerializer(
            data=request.data,
            context={"prestamo": prestamo},
        )
        serializer.is_valid(raise_exception=True)

        prestamo.fecha_devolucion = timezone.now()
        if "observacion" in serializer.validated_data:
            prestamo.observacion = serializer.validated_data["observacion"]
        prestamo.save(update_fields=["fecha_devolucion", "observacion"])

    return Response(PrestamoSerializer(prestamo).data, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# Respaldo JSON para rutas inexistentes bajo /api/
# ---------------------------------------------------------------------------


@api_view(["GET", "POST", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def ruta_api_no_encontrada(request):
    raise NotFound(
        detail="La ruta o el recurso solicitado no existe en la API de PrestaLab."
    )
