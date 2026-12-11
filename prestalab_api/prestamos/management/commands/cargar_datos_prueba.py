from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import connection, transaction
from django.utils import timezone

from prestamos.models import Categoria, Equipo, Prestamo


class Command(BaseCommand):
    help = (
        "Carga usuarios ficticios (admin, usuario1 y usuario2) y datos "
        "de prueba iniciales para evaluar PrestaLab."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--reiniciar",
            action="store_true",
            help="Limpia los registros existentes y restablece usuarios y catálogo inicial.",
        )

    def handle(self, *args, **options):
        User = get_user_model()

        with transaction.atomic():
            if options["reiniciar"]:
                Prestamo.objects.all().delete()
                Equipo.objects.all().delete()
                Categoria.objects.all().delete()
                User.objects.all().delete()
                if connection.vendor == "sqlite":
                    with connection.cursor() as cursor:
                        cursor.execute(
                            "DELETE FROM sqlite_sequence WHERE name IN "
                            "('prestamos_categoria', 'prestamos_equipo', 'prestamos_prestamo', 'auth_user');"
                        )

            # 1. Usuarios de prueba: 1 administrador y 2 usuarios comunes
            admin_user, _ = User.objects.update_or_create(
                username="admin",
                defaults={
                    "first_name": "Administrador",
                    "last_name": "PrestaLab",
                    "email": "admin@prestalab.local",
                    "is_staff": True,
                    "is_superuser": True,
                    "is_active": True,
                },
            )
            admin_user.set_password("admin")
            admin_user.save()

            usuario_1, _ = User.objects.update_or_create(
                username="usuario1",
                defaults={
                    "first_name": "Usuario",
                    "last_name": "de Prueba 1",
                    "email": "usuario1@prestalab.local",
                    "is_staff": False,
                    "is_superuser": False,
                    "is_active": True,
                },
            )
            usuario_1.set_password("usuario1")
            usuario_1.save()

            usuario_2, _ = User.objects.update_or_create(
                username="usuario2",
                defaults={
                    "first_name": "Usuario",
                    "last_name": "de Prueba 2",
                    "email": "usuario2@prestalab.local",
                    "is_staff": False,
                    "is_superuser": False,
                    "is_active": True,
                },
            )
            usuario_2.set_password("usuario2")
            usuario_2.save()

            # 2. Categorías iniciales
            cat_notebooks, _ = Categoria.objects.get_or_create(
                nombre="Notebooks",
                defaults={
                    "descripcion": "Equipos portátiles para prácticas de programación y redes."
                },
            )
            cat_proyectores, _ = Categoria.objects.get_or_create(
                nombre="Proyectores",
                defaults={
                    "descripcion": "Proyectores multimedia para presentaciones en aula y laboratorio."
                },
            )
            cat_camaras, _ = Categoria.objects.get_or_create(
                nombre="Cámaras",
                defaults={
                    "descripcion": "Cámaras fotográficas y de video para proyectos audiovisuales."
                },
            )

            # 3. Equipos iniciales
            eq_nb1, _ = Equipo.objects.get_or_create(
                codigo="NB-001",
                defaults={
                    "nombre": "Notebook Lenovo ThinkPad E14",
                    "categoria": cat_notebooks,
                    "descripcion": "Intel Core i5, 16 GB RAM, 512 GB SSD.",
                    "activo": True,
                },
            )
            eq_nb2, _ = Equipo.objects.get_or_create(
                codigo="NB-002",
                defaults={
                    "nombre": "Notebook Dell Latitude 5440",
                    "categoria": cat_notebooks,
                    "descripcion": "Intel Core i7, 16 GB RAM, 512 GB SSD.",
                    "activo": True,
                },
            )
            eq_pry1, _ = Equipo.objects.get_or_create(
                codigo="PRY-001",
                defaults={
                    "nombre": "Proyector Epson PowerLite E20",
                    "categoria": cat_proyectores,
                    "descripcion": "3400 lúmenes, conexión HDMI y VGA.",
                    "activo": True,
                },
            )
            eq_cam1, _ = Equipo.objects.get_or_create(
                codigo="CAM-001",
                defaults={
                    "nombre": "Cámara Canon EOS Rebel T7",
                    "categoria": cat_camaras,
                    "descripcion": "En mantención preventiva del lente 18-55mm.",
                    "activo": False,
                },
            )
            eq_cam2, _ = Equipo.objects.get_or_create(
                codigo="CAM-002",
                defaults={
                    "nombre": "Cámara Sony Alpha ZV-E10",
                    "categoria": cat_camaras,
                    "descripcion": "Cámara mirrorless 4K con micrófono direccional.",
                    "activo": True,
                },
            )

            # 4. Préstamos iniciales (1 vigente y 1 devuelto con historial)
            if not Prestamo.objects.filter(
                equipo=eq_nb2, fecha_devolucion__isnull=True
            ).exists():
                Prestamo.objects.create(
                    equipo=eq_nb2,
                    solicitante=usuario_1,
                    observacion="Préstamo vigente para laboratorio de Programación Back End.",
                )

            if not Prestamo.objects.filter(equipo=eq_pry1).exists():
                p_hist = Prestamo.objects.create(
                    equipo=eq_pry1,
                    solicitante=usuario_2,
                    observacion="Devuelto con cable HDMI y control remoto.",
                )
                ahora = timezone.now()
                Prestamo.objects.filter(pk=p_hist.pk).update(
                    fecha_prestamo=ahora - timedelta(days=2, hours=3),
                    fecha_devolucion=ahora - timedelta(days=2),
                )

        self.stdout.write(
            self.style.SUCCESS(
                "Datos ficticios de PrestaLab cargados correctamente:\n"
                "  - Usuarios: admin (clave: admin), usuario1 (clave: usuario1), usuario2 (clave: usuario2)\n"
                f"  - Categorías: {Categoria.objects.count()} | "
                f"Equipos: {Equipo.objects.count()} | "
                f"Préstamos: {Prestamo.objects.count()}"
            )
        )
