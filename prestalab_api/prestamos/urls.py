from django.urls import path, re_path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

urlpatterns = [
    # Autenticación JWT
    path(
        "token/",
        views.PrestaLabTokenObtainPairView.as_view(),
        name="token_obtain_pair",
    ),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # Categorías
    path("categorias/", views.listar_categorias, name="listar_categorias"),
    path("categorias/<int:pk>/", views.detalle_categoria, name="detalle_categoria"),
    # Equipos
    path("equipos/", views.listar_equipos, name="listar_equipos"),
    path("equipos/<int:pk>/", views.detalle_equipo, name="detalle_equipo"),
    # Préstamos y devoluciones
    path("prestamos/", views.listar_prestamos, name="listar_prestamos"),
    path("prestamos/<int:pk>/", views.detalle_prestamo, name="detalle_prestamo"),
    path(
        "prestamos/<int:pk>/devolver/",
        views.devolver_prestamo,
        name="devolver_prestamo",
    ),
    # Respuesta JSON 404 consistente para cualquier subruta inválida en /api/
    re_path(r"^.*$", views.ruta_api_no_encontrada, name="ruta_api_no_encontrada"),
]
