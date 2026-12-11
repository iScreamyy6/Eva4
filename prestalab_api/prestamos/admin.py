from django.contrib import admin

from .models import Categoria, Equipo, Prestamo


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "descripcion")
    search_fields = ("nombre",)


@admin.register(Equipo)
class EquipoAdmin(admin.ModelAdmin):
    list_display = ("id", "codigo", "nombre", "categoria", "activo", "disponible")
    list_filter = ("activo", "categoria")
    search_fields = ("codigo", "nombre")


@admin.register(Prestamo)
class PrestamoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "equipo",
        "solicitante",
        "fecha_prestamo",
        "fecha_devolucion",
        "vigente",
    )
    list_filter = ("fecha_devolucion",)
    search_fields = ("equipo__codigo", "equipo__nombre", "solicitante__username")
    readonly_fields = ("fecha_prestamo",)
