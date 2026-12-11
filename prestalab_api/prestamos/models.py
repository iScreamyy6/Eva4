from django.conf import settings
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import models
from django.db.models import Exists, OuterRef


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["id"]
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"

    def clean(self):
        super().clean()
        if self.nombre is not None:
            self.nombre = self.nombre.strip()
        if not self.nombre:
            raise DjangoValidationError(
                {"nombre": "El nombre de la categoría es obligatorio."}
            )
        coincidencias = Categoria.objects.filter(nombre__iexact=self.nombre)
        if self.pk is not None:
            coincidencias = coincidencias.exclude(pk=self.pk)
        if coincidencias.exists():
            raise DjangoValidationError(
                {"nombre": "Ya existe una categoría registrada con este nombre."}
            )

    def __str__(self):
        return self.nombre


class EquipoQuerySet(models.QuerySet):
    def con_disponibilidad(self):
        prestamos_vigentes = Prestamo.objects.filter(
            equipo=OuterRef("pk"),
            fecha_devolucion__isnull=True,
        )
        return self.annotate(_tiene_prestamo_vigente=Exists(prestamos_vigentes))


class Equipo(models.Model):
    codigo = models.CharField(max_length=50, unique=True)
    nombre = models.CharField(max_length=120)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="equipos",
    )
    descripcion = models.TextField(blank=True, default="")
    activo = models.BooleanField(default=True)

    objects = EquipoQuerySet.as_manager()

    class Meta:
        ordering = ["id"]
        verbose_name = "Equipo"
        verbose_name_plural = "Equipos"

    @property
    def disponible(self):
        if not self.activo:
            return False
        if hasattr(self, "_tiene_prestamo_vigente"):
            return not self._tiene_prestamo_vigente
        return not self.prestamos.filter(fecha_devolucion__isnull=True).exists()

    def clean(self):
        super().clean()
        if self.codigo is not None:
            self.codigo = self.codigo.strip()
        if self.nombre is not None:
            self.nombre = self.nombre.strip()
        errores = {}
        if not self.codigo:
            errores["codigo"] = "El código del equipo es obligatorio."
        else:
            coincidencias = Equipo.objects.filter(codigo__iexact=self.codigo)
            if self.pk is not None:
                coincidencias = coincidencias.exclude(pk=self.pk)
            if coincidencias.exists():
                errores["codigo"] = "Ya existe un equipo registrado con este código."
        if not self.nombre:
            errores["nombre"] = "El nombre del equipo es obligatorio."
        if errores:
            raise DjangoValidationError(errores)

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Prestamo(models.Model):
    equipo = models.ForeignKey(
        Equipo,
        on_delete=models.PROTECT,
        related_name="prestamos",
    )
    solicitante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="prestamos",
    )
    fecha_prestamo = models.DateTimeField(auto_now_add=True)
    fecha_devolucion = models.DateTimeField(null=True, blank=True, default=None)
    observacion = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["id"]
        verbose_name = "Préstamo"
        verbose_name_plural = "Préstamos"
        constraints = [
            models.UniqueConstraint(
                fields=["equipo"],
                condition=models.Q(fecha_devolucion__isnull=True),
                name="unique_prestamo_vigente_por_equipo",
            )
        ]

    @property
    def vigente(self):
        return self.fecha_devolucion is None

    def clean(self):
        super().clean()
        if self.equipo_id:
            if self.pk is None and not self.equipo.activo:
                raise DjangoValidationError(
                    {"equipo": "Un equipo inactivo no puede prestarse."}
                )
            if self.fecha_devolucion is None:
                vigentes = Prestamo.objects.filter(
                    equipo_id=self.equipo_id,
                    fecha_devolucion__isnull=True,
                )
                if self.pk is not None:
                    vigentes = vigentes.exclude(pk=self.pk)
                if vigentes.exists():
                    raise DjangoValidationError(
                        {
                            "equipo": (
                                "El equipo seleccionado ya tiene un préstamo vigente "
                                "y no está disponible."
                            )
                        }
                    )
        if (
            self.fecha_prestamo is not None
            and self.fecha_devolucion is not None
            and self.fecha_devolucion < self.fecha_prestamo
        ):
            raise DjangoValidationError(
                {
                    "fecha_devolucion": (
                        "La fecha de devolución no puede ser anterior a la fecha de préstamo."
                    )
                }
            )

    def __str__(self):
        estado = "vigente" if self.vigente else "devuelto"
        return f"Préstamo #{self.pk} - {self.equipo.codigo} ({estado})"
