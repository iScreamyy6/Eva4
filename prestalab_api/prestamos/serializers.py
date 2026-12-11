from collections.abc import Mapping

from rest_framework import serializers

from .models import Categoria, Equipo, Prestamo


CAMPOS_SOLICITANTE_PROHIBIDOS = (
    "solicitante",
    "solicitante_id",
    "usuario",
    "usuario_id",
    "usuario_solicitante",
    "user",
    "user_id",
)

CAMPOS_EQUIPO_PROHIBIDOS_EDICION = ("equipo", "equipo_id")


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["id", "nombre", "descripcion"]
        extra_kwargs = {
            "nombre": {
                "required": True,
                "allow_blank": False,
                "validators": [],
                "error_messages": {
                    "required": "El nombre de la categoría es obligatorio.",
                    "blank": "El nombre de la categoría no puede estar vacío.",
                    "null": "El nombre de la categoría no puede ser nulo.",
                    "max_length": "El nombre de la categoría no puede superar los 100 caracteres.",
                },
            },
            "descripcion": {
                "required": False,
                "allow_blank": True,
                "allow_null": True,
            },
        }

    def validate_nombre(self, value):
        limpio = value.strip()
        if not limpio:
            raise serializers.ValidationError(
                "El nombre de la categoría no puede contener solo espacios."
            )
        coincidencias = Categoria.objects.filter(nombre__iexact=limpio)
        if self.instance is not None:
            coincidencias = coincidencias.exclude(pk=self.instance.pk)
        if coincidencias.exists():
            raise serializers.ValidationError(
                "Ya existe una categoría registrada con este nombre."
            )
        return limpio

    def validate_descripcion(self, value):
        if value is None:
            return ""
        return value.strip()


class EquipoSerializer(serializers.ModelSerializer):
    categoria = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.all(),
        error_messages={
            "required": "La categoría del equipo es obligatoria.",
            "does_not_exist": "La categoría indicada no existe.",
            "incorrect_type": "El identificador de categoría debe ser un número entero.",
            "null": "Debe indicar una categoría válida.",
        },
    )
    nombre_categoria = serializers.CharField(source="categoria.nombre", read_only=True)
    activo = serializers.BooleanField(
        required=False,
        default=True,
        error_messages={
            "invalid": "El campo activo debe ser un valor booleano válido (true o false).",
            "null": "El campo activo no puede ser nulo.",
        },
    )
    disponible = serializers.BooleanField(read_only=True)

    class Meta:
        model = Equipo
        fields = [
            "id",
            "codigo",
            "nombre",
            "categoria",
            "nombre_categoria",
            "descripcion",
            "activo",
            "disponible",
        ]
        extra_kwargs = {
            "codigo": {
                "required": True,
                "allow_blank": False,
                "validators": [],
                "error_messages": {
                    "required": "El código del equipo es obligatorio.",
                    "blank": "El código del equipo no puede estar vacío.",
                    "null": "El código del equipo no puede ser nulo.",
                    "max_length": "El código del equipo no puede superar los 50 caracteres.",
                },
            },
            "nombre": {
                "required": True,
                "allow_blank": False,
                "error_messages": {
                    "required": "El nombre del equipo es obligatorio.",
                    "blank": "El nombre del equipo no puede estar vacío.",
                    "null": "El nombre del equipo no puede ser nulo.",
                    "max_length": "El nombre del equipo no puede superar los 120 caracteres.",
                },
            },
            "descripcion": {
                "required": False,
                "allow_blank": True,
                "allow_null": True,
            },
        }

    def validate_codigo(self, value):
        limpio = value.strip()
        if not limpio:
            raise serializers.ValidationError("El código del equipo es obligatorio.")
        coincidencias = Equipo.objects.filter(codigo__iexact=limpio)
        if self.instance is not None:
            coincidencias = coincidencias.exclude(pk=self.instance.pk)
        if coincidencias.exists():
            raise serializers.ValidationError(
                "Ya existe un equipo registrado con este código."
            )
        return limpio

    def validate_nombre(self, value):
        limpio = value.strip()
        if not limpio:
            raise serializers.ValidationError("El nombre del equipo es obligatorio.")
        return limpio

    def validate_descripcion(self, value):
        if value is None:
            return ""
        return value.strip()

    def validate(self, attrs):
        datos_crudos = (
            self.initial_data if isinstance(self.initial_data, Mapping) else {}
        )
        # En PUT (actualización completa sobre instancia existente), exigir el campo activo explícito
        if self.instance is not None and not self.partial and "activo" not in datos_crudos:
            raise serializers.ValidationError(
                {
                    "activo": (
                        "En una actualización completa (PUT) debe especificar el "
                        "estado activo del equipo (true o false)."
                    )
                }
            )
        return attrs


class PrestamoSerializer(serializers.ModelSerializer):
    equipo = serializers.PrimaryKeyRelatedField(
        queryset=Equipo.objects.all(),
        required=False,
        error_messages={
            "does_not_exist": "El equipo indicado no existe.",
            "incorrect_type": "El identificador de equipo debe ser un número entero.",
            "null": "Debe indicar un equipo válido.",
        },
    )
    codigo_equipo = serializers.CharField(source="equipo.codigo", read_only=True)
    nombre_equipo = serializers.CharField(source="equipo.nombre", read_only=True)
    solicitante = serializers.IntegerField(source="solicitante.id", read_only=True)
    username_solicitante = serializers.CharField(
        source="solicitante.username", read_only=True
    )
    vigente = serializers.BooleanField(read_only=True)

    class Meta:
        model = Prestamo
        fields = [
            "id",
            "equipo",
            "codigo_equipo",
            "nombre_equipo",
            "solicitante",
            "username_solicitante",
            "fecha_prestamo",
            "fecha_devolucion",
            "vigente",
            "observacion",
        ]
        read_only_fields = [
            "id",
            "codigo_equipo",
            "nombre_equipo",
            "solicitante",
            "username_solicitante",
            "fecha_prestamo",
            "fecha_devolucion",
            "vigente",
        ]
        extra_kwargs = {
            "observacion": {
                "required": False,
                "allow_blank": True,
                "allow_null": True,
            },
        }

    def validate_observacion(self, value):
        if value is None:
            return ""
        return value.strip()

    def validate(self, attrs):
        datos_crudos = (
            self.initial_data if isinstance(self.initial_data, Mapping) else {}
        )
        errores = {}

        for campo in CAMPOS_SOLICITANTE_PROHIBIDOS:
            if campo in datos_crudos:
                if self.instance is None:
                    errores["solicitante"] = (
                        "El usuario solicitante se obtiene automáticamente del "
                        "usuario autenticado y no debe enviarse en la solicitud."
                    )
                else:
                    errores["solicitante"] = (
                        "No se permite cambiar el solicitante de un préstamo registrado."
                    )
                break

        if "fecha_prestamo" in datos_crudos:
            errores["fecha_prestamo"] = (
                "La fecha de préstamo se registra automáticamente."
            )

        if "fecha_devolucion" in datos_crudos:
            errores["fecha_devolucion"] = (
                "La fecha de devolución se registra automáticamente al devolver el préstamo."
            )

        if "vigente" in datos_crudos:
            errores["vigente"] = (
                "El estado de vigencia se calcula automáticamente según la fecha de devolución."
            )

        if self.instance is not None:
            for campo_eq in CAMPOS_EQUIPO_PROHIBIDOS_EDICION:
                if campo_eq in datos_crudos:
                    errores["equipo"] = (
                        "No se permite cambiar el equipo de un préstamo registrado."
                    )
                    break

        if errores:
            raise serializers.ValidationError(errores)

        if self.instance is None:
            equipo = attrs.get("equipo")
            if equipo is None:
                raise serializers.ValidationError(
                    {"equipo": "Debe indicar el equipo que desea solicitar en préstamo."}
                )
            if not equipo.activo:
                raise serializers.ValidationError(
                    {"equipo": "Un equipo inactivo no puede prestarse."}
                )
            if Prestamo.objects.filter(
                equipo=equipo, fecha_devolucion__isnull=True
            ).exists():
                raise serializers.ValidationError(
                    {
                        "equipo": (
                            "El equipo seleccionado ya tiene un préstamo vigente "
                            "y no está disponible."
                        )
                    }
                )

        return attrs


class DevolucionPrestamoSerializer(serializers.Serializer):
    observacion = serializers.CharField(
        required=False, allow_blank=True, allow_null=True
    )

    def validate_observacion(self, value):
        if value is None:
            return ""
        return value.strip()

    def validate(self, attrs):
        datos_crudos = (
            self.initial_data if isinstance(self.initial_data, Mapping) else {}
        )
        errores = {}

        for campo_eq in CAMPOS_EQUIPO_PROHIBIDOS_EDICION:
            if campo_eq in datos_crudos:
                errores["equipo"] = (
                    "No se permite cambiar el equipo de un préstamo registrado."
                )
                break

        for campo in CAMPOS_SOLICITANTE_PROHIBIDOS:
            if campo in datos_crudos:
                errores["solicitante"] = (
                    "No se permite cambiar el solicitante de un préstamo registrado."
                )
                break

        if "fecha_prestamo" in datos_crudos:
            errores["fecha_prestamo"] = (
                "No se permite modificar la fecha de préstamo."
            )

        if "fecha_devolucion" in datos_crudos:
            errores["fecha_devolucion"] = (
                "La fecha de devolución se registra automáticamente."
            )

        if "vigente" in datos_crudos:
            errores["vigente"] = (
                "El estado de vigencia se actualiza automáticamente al registrar la devolución."
            )

        if errores:
            raise serializers.ValidationError(errores)

        prestamo = self.context["prestamo"]
        if prestamo.fecha_devolucion is not None:
            raise serializers.ValidationError(
                {
                    "detail": (
                        "Este préstamo ya fue devuelto anteriormente y no puede "
                        "devolverse nuevamente."
                    )
                }
            )

        return attrs
