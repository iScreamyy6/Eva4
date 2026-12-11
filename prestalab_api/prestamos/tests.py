from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Categoria, Equipo, Prestamo


User = get_user_model()


class PrestaLabAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(
            username="admin",
            password="admin",
            is_staff=True,
        )
        cls.user1 = User.objects.create_user(
            username="usuario1",
            password="usuario1",
            is_staff=False,
        )
        cls.user2 = User.objects.create_user(
            username="usuario2",
            password="usuario2",
            is_staff=False,
        )

        cls.cat_notebooks = Categoria.objects.create(
            nombre="Notebooks",
            descripcion="Portátiles de laboratorio",
        )
        cls.cat_vacia = Categoria.objects.create(
            nombre="Tablets",
            descripcion="Categoría sin equipos asociados",
        )

        cls.equipo_disponible = Equipo.objects.create(
            codigo="NB-001",
            nombre="Notebook Lenovo ThinkPad E14",
            categoria=cls.cat_notebooks,
            descripcion="16 GB RAM",
            activo=True,
        )
        cls.equipo_disponible_2 = Equipo.objects.create(
            codigo="NB-002",
            nombre="Notebook Dell Latitude 5440",
            categoria=cls.cat_notebooks,
            descripcion="16 GB RAM Core i7",
            activo=True,
        )
        cls.equipo_inactivo = Equipo.objects.create(
            codigo="CAM-001",
            nombre="Cámara Canon EOS Rebel T7",
            categoria=cls.cat_notebooks,
            descripcion="En mantención",
            activo=False,
        )
        cls.equipo_sin_historial = Equipo.objects.create(
            codigo="NB-099",
            nombre="Notebook Temporal",
            categoria=cls.cat_notebooks,
            activo=True,
        )

    def autenticar(self, usuario):
        claves = {
            "admin": "admin",
            "usuario1": "usuario1",
            "usuario2": "usuario2",
        }
        resp = self.client.post(
            "/api/token/",
            {"username": usuario, "password": claves[usuario]},
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")
        return resp.data

    # 1. JWT: credenciales válidas, inválidas, renovación y tokens corruptos
    def test_01_jwt_credenciales_validas_invalidas_y_renovacion(self):
        invalido = self.client.post(
            "/api/token/",
            {"username": "admin", "password": "ClaveIncorrecta123"},
            format="json",
        )
        self.assertEqual(invalido.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("Credenciales inválidas", invalido.data["detail"])

        valido = self.client.post(
            "/api/token/",
            {"username": "admin", "password": "admin"},
            format="json",
        )
        self.assertEqual(valido.status_code, status.HTTP_200_OK)
        self.assertIn("access", valido.data)
        self.assertIn("refresh", valido.data)

        renovado = self.client.post(
            "/api/token/refresh/",
            {"refresh": valido.data["refresh"]},
            format="json",
        )
        self.assertEqual(renovado.status_code, status.HTTP_200_OK)
        self.assertIn("access", renovado.data)

        refresh_invalido = self.client.post(
            "/api/token/refresh/",
            {"refresh": "token.refresh.invalido"},
            format="json",
        )
        self.assertEqual(refresh_invalido.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("inválido o ha expirado", refresh_invalido.data["detail"])

        self.client.credentials(HTTP_AUTHORIZATION="Bearer token.corrupto.123")
        acceso_token_malo = self.client.get("/api/equipos/")
        self.assertEqual(acceso_token_malo.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("inválido o ha expirado", acceso_token_malo.data["detail"])

    # 2. Solicitudes sin autenticación rechazadas en todos los endpoints del sistema
    def test_02_solicitud_sin_autenticacion_rechazada_en_toda_la_api(self):
        rutas = [
            ("get", "/api/categorias/"),
            ("post", "/api/categorias/"),
            ("get", f"/api/categorias/{self.cat_notebooks.id}/"),
            ("get", "/api/equipos/"),
            ("post", "/api/equipos/"),
            ("get", f"/api/equipos/{self.equipo_disponible.id}/"),
            ("get", "/api/prestamos/"),
            ("post", "/api/prestamos/"),
            ("post", "/api/prestamos/1/devolver/"),
            ("get", "/api/ruta-inexistente/"),
        ]
        for metodo, ruta in rutas:
            resp = getattr(self.client, metodo)(ruta)
            self.assertEqual(
                resp.status_code,
                status.HTTP_401_UNAUTHORIZED,
                f"Se esperaba 401 en {metodo.upper()} {ruta}",
            )

    # 3. Usuario común: lectura permitida y administración rechazada (403)
    def test_03_permisos_usuario_comun_frente_a_categorias_y_equipos(self):
        self.autenticar("usuario1")

        self.assertEqual(
            self.client.get("/api/categorias/").status_code, status.HTTP_200_OK
        )
        self.assertEqual(
            self.client.get(f"/api/categorias/{self.cat_notebooks.id}/").status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.get("/api/equipos/").status_code, status.HTTP_200_OK
        )
        self.assertEqual(
            self.client.get(f"/api/equipos/{self.equipo_disponible.id}/").status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            self.client.post(
                "/api/categorias/", {"nombre": "Audio"}, format="json"
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.patch(
                f"/api/categorias/{self.cat_notebooks.id}/",
                {"descripcion": "Intento"},
                format="json",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.delete(f"/api/categorias/{self.cat_vacia.id}/").status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.post(
                "/api/equipos/",
                {
                    "codigo": "AUD-001",
                    "nombre": "Micrófono USB",
                    "categoria": self.cat_notebooks.id,
                    "activo": True,
                },
                format="json",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.patch(
                f"/api/equipos/{self.equipo_disponible.id}/",
                {"activo": False},
                format="json",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.delete(
                f"/api/equipos/{self.equipo_sin_historial.id}/"
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )

    # 4. Administrador: CRUD completo de categorías y protección ante equipos asociados
    def test_04_admin_crud_completo_categorias_y_proteccion_409(self):
        self.autenticar("admin")

        vacio = self.client.post(
            "/api/categorias/", {"nombre": "   "}, format="json"
        )
        self.assertEqual(vacio.status_code, status.HTTP_400_BAD_REQUEST)

        creada = self.client.post(
            "/api/categorias/",
            {"nombre": "Proyectores", "descripcion": "Multimedia"},
            format="json",
        )
        self.assertEqual(creada.status_code, status.HTTP_201_CREATED)
        cat_id = creada.data["id"]

        duplicada = self.client.post(
            "/api/categorias/", {"nombre": "proyectores"}, format="json"
        )
        self.assertEqual(duplicada.status_code, status.HTTP_400_BAD_REQUEST)

        actualizada_put = self.client.put(
            f"/api/categorias/{cat_id}/",
            {"nombre": "Proyectores HD", "descripcion": "HDMI y láser"},
            format="json",
        )
        self.assertEqual(actualizada_put.status_code, status.HTTP_200_OK)
        self.assertEqual(actualizada_put.data["id"], cat_id)

        protegida = self.client.delete(f"/api/categorias/{self.cat_notebooks.id}/")
        self.assertEqual(protegida.status_code, status.HTTP_409_CONFLICT)

        eliminada = self.client.delete(f"/api/categorias/{cat_id}/")
        self.assertEqual(eliminada.status_code, status.HTTP_204_NO_CONTENT)

        no_existe = self.client.get(f"/api/categorias/{cat_id}/")
        self.assertEqual(no_existe.status_code, status.HTTP_404_NOT_FOUND)

    # 5. Administrador: CRUD completo de equipos, contrato PUT vs PATCH y unicidad
    def test_05_admin_crud_completo_equipos_put_vs_patch_y_unicidad(self):
        self.autenticar("admin")

        cat_inexistente = self.client.post(
            "/api/equipos/",
            {"codigo": "PRY-999", "nombre": "Proyector", "categoria": 9999},
            format="json",
        )
        self.assertEqual(cat_inexistente.status_code, status.HTTP_400_BAD_REQUEST)

        creado = self.client.post(
            "/api/equipos/",
            {
                "codigo": "PRY-001",
                "nombre": "Proyector Epson E20",
                "categoria": self.cat_notebooks.id,
                "descripcion": "3400 lúmenes",
                "activo": True,
            },
            format="json",
        )
        self.assertEqual(creado.status_code, status.HTTP_201_CREATED)
        eq_id = creado.data["id"]
        self.assertTrue(creado.data["disponible"])

        codigo_rep = self.client.post(
            "/api/equipos/",
            {
                "codigo": "nb-001",
                "nombre": "Duplicado minúsculas",
                "categoria": self.cat_notebooks.id,
            },
            format="json",
        )
        self.assertEqual(codigo_rep.status_code, status.HTTP_400_BAD_REQUEST)

        # PUT sin 'activo' debe rechazarse con 400 sin modificar el registro (Regla 8)
        put_incompleto = self.client.put(
            f"/api/equipos/{eq_id}/",
            {
                "codigo": "PRY-001",
                "nombre": "Intento Incompleto",
                "categoria": self.cat_notebooks.id,
            },
            format="json",
        )
        self.assertEqual(put_incompleto.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            Equipo.objects.get(pk=eq_id).nombre, "Proyector Epson E20"
        )

        # PUT completo con el mismo código actualiza sin crear duplicado
        total_antes = Equipo.objects.count()
        put_completo = self.client.put(
            f"/api/equipos/{eq_id}/",
            {
                "codigo": "PRY-001",
                "nombre": "Proyector Epson PowerLite E20",
                "categoria": self.cat_notebooks.id,
                "descripcion": "Actualizado por PUT",
                "activo": True,
            },
            format="json",
        )
        self.assertEqual(put_completo.status_code, status.HTTP_200_OK)
        self.assertEqual(Equipo.objects.count(), total_antes)

        # PATCH parcial actualiza solo lo indicado
        patch_ok = self.client.patch(
            f"/api/equipos/{eq_id}/",
            {"descripcion": "Actualizado por PATCH"},
            format="json",
        )
        self.assertEqual(patch_ok.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_ok.data["nombre"], "Proyector Epson PowerLite E20")

        # DELETE de equipo sin préstamos -> 204 y luego 404
        borrado = self.client.delete(f"/api/equipos/{eq_id}/")
        self.assertEqual(borrado.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(
            self.client.get(f"/api/equipos/{eq_id}/").status_code,
            status.HTTP_404_NOT_FOUND,
        )

    # 6. Préstamo válido, asignación automática de solicitante/fecha y disponibilidad
    def test_06_prestamo_valido_asignacion_automatica_y_cambio_disponibilidad(self):
        self.autenticar("usuario1")

        resp = self.client.post(
            "/api/prestamos/",
            {
                "equipo": self.equipo_disponible.id,
                "observacion": "Taller de APIs RESTful",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp.data["solicitante"], self.user1.id)
        self.assertEqual(resp.data["username_solicitante"], "usuario1")
        self.assertIsNotNone(resp.data["fecha_prestamo"])
        self.assertIsNone(resp.data["fecha_devolucion"])
        self.assertTrue(resp.data["vigente"])

        eq_det = self.client.get(f"/api/equipos/{self.equipo_disponible.id}/")
        self.assertFalse(eq_det.data["disponible"])

    # 7. Rechazo explícito ante envío de solicitante, fechas o vigencia en el body
    def test_07_rechazo_manipulacion_solicitante_fechas_y_vigencia_en_creacion(self):
        self.autenticar("usuario1")

        payloads_invalidos = [
            {"equipo": self.equipo_disponible.id, "solicitante": self.user2.id},
            {"equipo": self.equipo_disponible.id, "usuario": self.user2.id},
            {"equipo": self.equipo_disponible.id, "fecha_prestamo": "2026-01-01T10:00:00Z"},
            {"equipo": self.equipo_disponible.id, "fecha_devolucion": "2026-01-02T10:00:00Z"},
            {"equipo": self.equipo_disponible.id, "vigente": False},
        ]
        for body in payloads_invalidos:
            resp = self.client.post("/api/prestamos/", body, format="json")
            self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertEqual(Prestamo.objects.count(), 0)

    # 8. Rechazo de préstamo en equipo inactivo, segundo préstamo vigente y constraint SQLite
    def test_08_rechazo_equipo_inactivo_y_segundo_prestamo_vigente(self):
        self.autenticar("usuario1")

        inactivo = self.client.post(
            "/api/prestamos/", {"equipo": self.equipo_inactivo.id}, format="json"
        )
        self.assertEqual(inactivo.status_code, status.HTTP_400_BAD_REQUEST)

        primero = self.client.post(
            "/api/prestamos/", {"equipo": self.equipo_disponible.id}, format="json"
        )
        self.assertEqual(primero.status_code, status.HTTP_201_CREATED)

        self.autenticar("usuario2")
        segundo = self.client.post(
            "/api/prestamos/", {"equipo": self.equipo_disponible.id}, format="json"
        )
        self.assertEqual(segundo.status_code, status.HTTP_400_BAD_REQUEST)

        # Comprobar también la restricción UniqueConstraint parcial a nivel SQLite
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Prestamo.objects.create(
                    equipo=self.equipo_disponible,
                    solicitante=self.user2,
                )

    # 9. Separación estricta de accesos entre usuarios comunes y administrador
    def test_09_separacion_estricta_de_accesos_entre_usuarios_y_admin(self):
        self.autenticar("usuario1")
        p1 = self.client.post(
            "/api/prestamos/", {"equipo": self.equipo_disponible.id}, format="json"
        ).data["id"]

        self.autenticar("usuario2")
        p2 = self.client.post(
            "/api/prestamos/", {"equipo": self.equipo_disponible_2.id}, format="json"
        ).data["id"]

        # usuario2 solo ve p2 en su listado
        lista_m = self.client.get("/api/prestamos/")
        self.assertEqual([item["id"] for item in lista_m.data], [p2])

        # usuario2 recibe 403 al consultar, editar o devolver p1 (de usuario1)
        self.assertEqual(
            self.client.get(f"/api/prestamos/{p1}/").status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.patch(
                f"/api/prestamos/{p1}/", {"observacion": "Intruso"}, format="json"
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.post(f"/api/prestamos/{p1}/devolver/").status_code,
            status.HTTP_403_FORBIDDEN,
        )

        # Un id inexistente sigue devolviendo 404 Not Found
        self.assertEqual(
            self.client.get("/api/prestamos/9999/").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        # El administrador ve todos los préstamos y puede devolver cualquiera
        self.autenticar("admin")
        lista_adm = self.client.get("/api/prestamos/")
        self.assertEqual(len(lista_adm.data), 2)
        dev_adm = self.client.post(
            f"/api/prestamos/{p1}/devolver/",
            {"observacion": "Recepcionado por administrador"},
            format="json",
        )
        self.assertEqual(dev_adm.status_code, status.HTTP_200_OK)

    # 10. Regla 7 (inmutabilidad de equipo y solicitante) y prohibición de DELETE en préstamos
    def test_10_inmutabilidad_equipo_solicitante_y_bloqueo_delete_prestamo(self):
        self.autenticar("usuario1")
        p_id = self.client.post(
            "/api/prestamos/",
            {"equipo": self.equipo_disponible.id, "observacion": "Nota inicial"},
            format="json",
        ).data["id"]

        # Actualizar únicamente la observación es válido
        obs_ok = self.client.patch(
            f"/api/prestamos/{p_id}/",
            {"observacion": "Nota actualizada"},
            format="json",
        )
        self.assertEqual(obs_ok.status_code, status.HTTP_200_OK)
        self.assertEqual(obs_ok.data["observacion"], "Nota actualizada")

        # Intentar cambiar equipo o solicitante -> 400 y sin cambios guardados
        for intento in (
            {"equipo": self.equipo_disponible_2.id},
            {"solicitante": self.user2.id},
            {"fecha_devolucion": "2026-12-12T10:00:00Z"},
        ):
            r = self.client.patch(f"/api/prestamos/{p_id}/", intento, format="json")
            self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

        guardado = Prestamo.objects.get(pk=p_id)
        self.assertEqual(guardado.equipo_id, self.equipo_disponible.id)
        self.assertEqual(guardado.solicitante_id, self.user1.id)
        self.assertIsNone(guardado.fecha_devolucion)

        # DELETE no permitido ni siquiera para administrador (405)
        self.autenticar("admin")
        del_resp = self.client.delete(f"/api/prestamos/{p_id}/")
        self.assertEqual(del_resp.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertIn("conservar el historial", del_resp.data["detail"])

    # 11. Devolución válida, bloqueo de segunda devolución y devolución si equipo pasó a inactivo
    def test_11_devolucion_valida_segunda_devolucion_y_equipo_inactivado_durante_prestamo(self):
        self.autenticar("usuario1")
        p1_id = self.client.post(
            "/api/prestamos/", {"equipo": self.equipo_disponible.id}, format="json"
        ).data["id"]

        # Devolución normal -> equipo activo vuelve a quedar disponible
        dev1 = self.client.post(f"/api/prestamos/{p1_id}/devolver/", format="json")
        self.assertEqual(dev1.status_code, status.HTTP_200_OK)
        self.assertFalse(dev1.data["vigente"])
        fecha_dev = dev1.data["fecha_devolucion"]
        self.assertIsNotNone(fecha_dev)
        self.assertTrue(
            self.client.get(f"/api/equipos/{self.equipo_disponible.id}/").data["disponible"]
        )

        # Segunda devolución -> 400 Bad Request y fecha intacta
        dev_rep = self.client.post(f"/api/prestamos/{p1_id}/devolver/", format="json")
        self.assertEqual(dev_rep.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            self.client.get(f"/api/prestamos/{p1_id}/").data["fecha_devolucion"],
            fecha_dev,
        )

        # Caso "equipo liberado, si permanece activo": se presta NB-002, admin lo inactiva por falla y luego se devuelve
        p2_id = self.client.post(
            "/api/prestamos/", {"equipo": self.equipo_disponible_2.id}, format="json"
        ).data["id"]

        self.autenticar("admin")
        self.client.patch(
            f"/api/equipos/{self.equipo_disponible_2.id}/",
            {"activo": False},
            format="json",
        )

        self.autenticar("usuario1")
        dev2 = self.client.post(
            f"/api/prestamos/{p2_id}/devolver/",
            {"observacion": "Devuelto con falla en batería"},
            format="json",
        )
        self.assertEqual(dev2.status_code, status.HTTP_200_OK)
        self.assertIsNotNone(dev2.data["fecha_devolucion"])

        # Como permanece inactivo, disponible sigue siendo False aunque el préstamo terminó
        eq2 = self.client.get(f"/api/equipos/{self.equipo_disponible_2.id}/").data
        self.assertFalse(eq2["activo"])
        self.assertFalse(eq2["disponible"])

    # 12. Protección de equipo con historial (409) e inactivación para conservar historial
    def test_12_proteccion_historial_equipo_409_e_inactivacion_alternativa(self):
        self.autenticar("usuario1")
        p_id = self.client.post(
            "/api/prestamos/", {"equipo": self.equipo_disponible.id}, format="json"
        ).data["id"]
        self.client.post(f"/api/prestamos/{p_id}/devolver/", format="json")

        self.autenticar("admin")
        borrar = self.client.delete(f"/api/equipos/{self.equipo_disponible.id}/")
        self.assertEqual(borrar.status_code, status.HTTP_409_CONFLICT)
        self.assertTrue(Equipo.objects.filter(pk=self.equipo_disponible.id).exists())
        self.assertTrue(Prestamo.objects.filter(pk=p_id).exists())

        inactivar = self.client.patch(
            f"/api/equipos/{self.equipo_disponible.id}/",
            {"activo": False},
            format="json",
        )
        self.assertEqual(inactivar.status_code, status.HTTP_200_OK)
        self.assertFalse(inactivar.data["activo"])
        self.assertFalse(inactivar.data["disponible"])

    # 13. Rendimiento sin consultas N+1 y validación de filtros por query params
    def test_13_optimizacion_consultas_sin_n_mas_1_y_filtros_query_params(self):
        for i in range(10, 22):
            Equipo.objects.create(
                codigo=f"EXTRA-{i}",
                nombre=f"Equipo Extra {i}",
                categoria=self.cat_notebooks,
                activo=(i % 2 == 0),
            )
        Prestamo.objects.create(
            equipo=self.equipo_disponible, solicitante=self.user1
        )

        self.autenticar("usuario1")
        # 2 consultas constantes O(1): 1 de autenticación JWT (auth_user) + 1 del catálogo con JOIN y EXISTS
        with self.assertNumQueries(2):
            resp = self.client.get("/api/equipos/")
            self.assertEqual(resp.status_code, status.HTTP_200_OK)
            self.assertGreaterEqual(len(resp.data), 15)

        disp_true = self.client.get("/api/equipos/?disponible=true")
        self.assertTrue(all(e["disponible"] for e in disp_true.data))

        disp_false = self.client.get("/api/equipos/?disponible=false")
        self.assertTrue(all(not e["disponible"] for e in disp_false.data))

        filtro_malo = self.client.get("/api/equipos/?disponible=quizas")
        self.assertEqual(filtro_malo.status_code, status.HTTP_400_BAD_REQUEST)

    # 14. Respuestas JSON coherentes ante JSON malformado, Content-Type inválido, rutas 404 y clean()
    def test_14_respuestas_json_en_errores_de_formato_metodo_y_rutas_inexistentes(self):
        self.autenticar("admin")

        json_roto = self.client.generic(
            "POST",
            "/api/categorias/",
            '{"nombre": "Roto",}',
            content_type="application/json",
        )
        self.assertEqual(json_roto.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("JSON válido", json_roto.data["detail"])

        media_invalida = self.client.generic(
            "POST",
            "/api/categorias/",
            "nombre=TextoPlano",
            content_type="text/plain",
        )
        self.assertEqual(
            media_invalida.status_code, status.HTTP_415_UNSUPPORTED_MEDIA_TYPE
        )

        subruta_404 = self.client.get("/api/equipos/id-no-numerico/")
        self.assertEqual(subruta_404.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(subruta_404["Content-Type"], "application/json")

        # Validación clean() del modelo para uso desde Django Admin
        p_invalido = Prestamo(equipo=self.equipo_inactivo, solicitante=self.user1)
        with self.assertRaises(DjangoValidationError):
            p_invalido.full_clean()
