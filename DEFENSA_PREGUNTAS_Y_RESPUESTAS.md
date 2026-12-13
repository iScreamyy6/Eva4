# Guía de Defensa Oral — Preguntas y Respuestas (PrestaLab)

Documento de preparación para la defensa y evaluación de **PrestaLab** (*Evaluación 4 — Programación Back End · Unidad 3*). Incluye respuestas directas, justificación técnica y la ubicación exacta de cada implementación en el código.

---

## Bloque 1: Arquitectura RESTful, HTTP y JSON

### 1. ¿Por qué PrestaLab es una API RESTful y no una aplicación Django tradicional con HTML?
**Respuesta:**  
Porque separa los datos del cliente que los consume: en lugar de devolver plantillas HTML, nuestras vistas entregan y reciben datos estructurados en formato **JSON** mediante **Django REST Framework**, usando URIs orientadas a recursos (`/api/categorias/`, `/api/equipos/`, `/api/prestamos/`) y métodos HTTP con semántica consistente (`GET` consultar, `POST` crear/ejecutar acción, `PUT` reemplazo completo, `PATCH` actualización parcial y `DELETE` eliminar), junto con códigos de estado estándar (`200`, `201`, `204`, `400`, `401`, `403`, `404`, `405`, `409`, `415`). Cualquier cliente —Postman, web o móvil— puede consumir exactamente la misma API sin cambiar el backend.

---

### 2. ¿Cómo aseguraron que la API responda exclusivamente en JSON y nunca muestre la interfaz HTML navegable ni páginas de error HTML?
**Respuesta:**  
En [config/settings.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/config/settings.py#L91-L105), dentro de `REST_FRAMEWORK`, configuramos `DEFAULT_RENDERER_CLASSES` únicamente con `JSONRenderer` y `DEFAULT_PARSER_CLASSES` únicamente con `JSONParser` (sin `BrowsableAPIRenderer`). Además, en [prestamos/urls.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/urls.py#L29) agregamos una ruta de respaldo `re_path(r"^.*$", views.ruta_api_no_encontrada)` y en [prestamos/exceptions.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/exceptions.py#L11-L60) registramos `manejador_excepciones_api` para que incluso rutas inválidas bajo `/api/`, JSON malformado o errores JWT respondan siempre en `application/json`.

---

### 3. ¿Cuál es la diferencia práctica entre `POST`, `PUT` y `PATCH` en su proyecto?
**Respuesta:**
- **`POST`** crea un recurso nuevo (por ejemplo en `/api/equipos/` o `/api/prestamos/`), devolviendo **`201 Created`** con un `id` autogenerado. No es idempotente.
- **`PUT`** realiza una actualización completa sobre un `id` existente (por ejemplo `PUT /api/equipos/6/`), exigiendo todos los campos editables —en `EquipoSerializer.validate()` exigimos explícitamente `activo` cuando `not self.partial`— y responde **`200 OK`**.
- **`PATCH`** realiza una actualización parcial enviando únicamente los campos que cambian (`partial=request.method == "PATCH"`), como `{"activo": false}` para dar de baja un equipo sin perder su historial.

---

### 4. ¿Por qué el método `__str__` de los modelos no determina los campos del JSON?
**Respuesta:**  
`__str__` únicamente define la representación legible en texto del objeto dentro de **Django Admin** o la consola de Python (`manage.py shell`). La estructura, los tipos y los campos visibles en la respuesta JSON los define exclusivamente `ModelSerializer` en [prestamos/serializers.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/serializers.py) a través de `Meta.fields`.

---

### 5. ¿Por qué usaron `@api_view` (vistas basadas en funciones) en vez de `ModelViewSet`?
**Respuesta:**  
Porque sigue la arquitectura trabajada en la Unidad 3 y nos da control explícito sobre cada método HTTP y código de respuesta. En `Prestamo`, las operaciones permitidas no son un CRUD simétrico: no existe `DELETE` (se responde `405`), la edición de `equipo` o `solicitante` está prohibida y la devolución requiere una acción dedicada (`/api/prestamos/<pk>/devolver/`). Con `@api_view` la lectura del flujo y de los permisos resulta directa y transparente.

---

## Bloque 2: Modelos ORM, Relaciones y SQLite

### 6. ¿Por qué usaron `ForeignKey` en `Equipo` y `Prestamo` en lugar de guardar el nombre del equipo o del usuario como texto?
**Respuesta:**  
Porque `ForeignKey` garantiza **integridad referencial** en SQLite y evita duplicación de datos. Si el nombre de una categoría o de un equipo cambia, se refleja automáticamente a través de la relación (`source="categoria.nombre"`, `source="equipo.nombre"`). Además, nos permite usar `on_delete=models.PROTECT` para impedir eliminaciones destructivas que dejarían préstamos huérfanos.

---

### 7. ¿Qué hace `on_delete=models.PROTECT` y cómo se relaciona con el código `409 Conflict`?
**Respuesta:**  
En [prestamos/models.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/models.py), `Categoria -> Equipo`, `Equipo -> Prestamo` y `User -> Prestamo` usan `on_delete=models.PROTECT`. Cuando un administrador envía `DELETE` sobre una categoría que tiene equipos o sobre un equipo que tiene préstamos (vigentes o históricos), Django lanza `ProtectedError`. En `detalle_categoria` y `detalle_equipo` ([prestamos/views.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/views.py)) capturamos `ProtectedError` y respondemos **`409 Conflict`** conservando intactos todos los registros, en lugar de producir un error `500`.

---

### 8. ¿Cómo sabe el sistema si un equipo está disponible para préstamo y cómo evitaron consultas `N+1`?
**Respuesta:**  
Un equipo está disponible si `activo == True` **y** no tiene ningún préstamo con `fecha_devolucion` nula (`fecha_devolucion__isnull=True`). Para evitar hacer una consulta SQL extra por cada equipo al listar `/api/equipos/`, implementamos `EquipoQuerySet.con_disponibilidad()` en [prestamos/models.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/models.py#L36-L42), que anota `_tiene_prestamo_vigente` con una subconsulta `Exists(OuterRef("pk"))`. Así, listar todo el catálogo con su categoría y disponibilidad ejecuta siempre **2 consultas SQL constantes** (1 para autenticar el usuario del JWT y 1 `SELECT ... INNER JOIN ... EXISTS(...)`), comprobado con `assertNumQueries(2)` en `test_13`.

---

### 9. ¿Por qué no crearon un modelo de usuario personalizado?
**Respuesta:**  
Porque las instrucciones establecen explícitamente utilizar el modelo nativo de usuarios de Django (`django.contrib.auth.models.User`, referenciado mediante `settings.AUTH_USER_MODEL`) y usar su atributo booleano `is_staff` para distinguir entre usuario común autenticado (`is_staff=False`) y administrador (`is_staff=True`).

---

## Bloque 3: Serializadores y las 8 Reglas de Negocio

### 10. ¿Qué diferencia hay entre usar `Serializer(queryset, many=True)` y `Serializer(instancia)`?
**Respuesta:**  
`many=True` le indica al serializador que recibe una **colección (`QuerySet`)** de múltiples objetos para convertirla en una lista JSON `[...]` (en los endpoints de listado). Sin `many=True`, espera una **única instancia** para convertirla en un objeto JSON `{...}` (en los endpoints de detalle o creación). Si se pasa un `QuerySet` sin `many=True`, DRF falla al intentar leer atributos de instancia sobre la colección.

---

### 11. ¿Qué diferencia hay entre instanciar `Serializer(data=request.data)` y `Serializer(objeto, data=request.data, partial=...)`?
**Respuesta:**  
Cuando **no** pasamos una instancia existente (`Serializer(data=request.data)`), `serializer.save()` llama a `create()` e inserta un **registro nuevo** (`INSERT`). Cuando **sí** pasamos la instancia recuperada desde la base (`Serializer(equipo, data=request.data, partial=...)`), `serializer.save()` llama a `update()` y modifica ese mismo registro conservando su `id` (`UPDATE`). El parámetro `partial=True` (en `PATCH`) permite omitir campos que no se desean cambiar.

---

### 12. ¿Por qué en `PrestamoSerializer` revisaron `self.initial_data` en vez de confiar solo en `read_only=True`?
**Respuesta:**  
Por defecto en DRF, si un campo está marcado como `read_only=True` (como `solicitante`, `fecha_prestamo` o `fecha_devolucion`) y un cliente lo envía en el cuerpo JSON, DRF **lo ignora silenciosamente** y guarda la operación con `201`/`200`. Sin embargo, la **Regla 3** exige *"No debe aceptarse desde el cuerpo de la solicitud"* y la **Regla 7** exige *"No se permite cambiar el equipo ni el solicitante de un préstamo registrado"*. Por eso inspeccionamos `self.initial_data` en `validate()` ([prestamos/serializers.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/serializers.py#L223-L266)) y devolvemos explícitamente **`400 Bad Request`** sin guardar cambios si el cliente intenta manipular esos campos.

---

### 13. ¿Cómo evitan que dos solicitudes simultáneas presten el mismo equipo al mismo tiempo (condición de carrera)?
**Respuesta:**  
Aplicamos tres capas coordinadas:
1. Validación previa en `PrestamoSerializer.validate()`.
2. En `listar_prestamos` ([prestamos/views.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/views.py#L238-L270)), ejecutamos la operación dentro de `with transaction.atomic():` bloqueando la fila del equipo con `Equipo.objects.select_for_update()`.
3. En la base de datos SQLite ([prestamos/models.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/models.py#L114-L120)), definimos un `UniqueConstraint` parcial: `models.UniqueConstraint(fields=["equipo"], condition=models.Q(fecha_devolucion__isnull=True), name="unique_prestamo_vigente_por_equipo")`. Si ocurre un `IntegrityError`, la vista lo captura y responde JSON **`400 Bad Request`**.

---

### 14. ¿Qué ocurre si un préstamo está vigente, el administrador marca el equipo como inactivo (`activo: false`) y luego el usuario devuelve el equipo?
**Respuesta:**  
La devolución **sí se permite** (registra `fecha_devolucion` y cierra el préstamo con `vigente: false`), porque `DevolucionPrestamoSerializer` no bloquea devoluciones por estado del equipo. Sin embargo, como `Equipo.disponible` evalúa `self.activo and not prestamo_vigente`, al terminar la devolución el equipo **no** queda disponible (`disponible: false`) mientras siga inactivo. Esto cumple la pauta de pruebas: *"Equipo liberado, si permanece activo"* (comprobado en `test_11`).

---

### 15. ¿Cómo garantizan que una solicitud rechazada nunca guarde cambios parciales o inválidos (Regla 8)?
**Respuesta:**  
En todas las vistas llamamos primero a `serializer.is_valid(raise_exception=True)` **antes** de `serializer.save()`, y envolvemos las operaciones de escritura en bloques `with transaction.atomic():`. Si falla cualquier validación de campo, de objeto o de integridad, se lanza `ValidationError` (`400 Bad Request`) o se revierte la transacción automáticamente sin tocar `db.sqlite3`.

---

## Bloque 4: Autenticación JWT y Control de Permisos

### 16. ¿Cuál es la diferencia entre los códigos `401 Unauthorized` y `403 Forbidden` en PrestaLab?
**Respuesta:**
- **`401 Unauthorized` (Autenticación):** Falta el token JWT, está mal formado o expiró (`NotAuthenticated` / `InvalidToken`), o las credenciales en `/api/token/` son incorrectas. El sistema no puede verificar quién es el usuario.
- **`403 Forbidden` (Permisos / Autorización):** El usuario **sí está autenticado** con un token válido, pero su rol o titularidad no le permite esa acción: por ejemplo, `usuario1` (`is_staff=False`) intentando crear/editar/borrar un equipo, o `usuario2` intentando consultar o devolver un préstamo de `usuario1`.

---

### 17. ¿Cómo funcionan los tokens `access` y `refresh` en SimpleJWT?
**Respuesta:**  
Al enviar `POST /api/token/` con credenciales válidas, `SimpleJWT` devuelve un token `access` (configurado con `ACCESS_TOKEN_LIFETIME = timedelta(minutes=60)`) que se adjunta en cada solicitud protegida en el encabezado `Authorization: Bearer <access>`, y un token `refresh` (`REFRESH_TOKEN_LIFETIME = timedelta(days=1)`). Cuando `access` vence, el cliente envía el `refresh` a `POST /api/token/refresh/` para obtener un nuevo `access` sin volver a pedir la contraseña.

---

### 18. ¿Por qué en `detalle_prestamo` se verifica primero que el préstamo existe (`404`) y luego la titularidad (`403`)?
**Respuesta:**  
En [prestamos/views.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/views.py#L280-L285), `obtener_o_404` busca el registro por `pk` (devolviendo `404` si el ID no existe) y luego `verificar_permiso_prestamo(request, prestamo)` evalúa `EsPropietarioPrestamoOAdministrador` (devolviendo `403` si existe pero pertenece a otro usuario). Así se distingue claramente un registro inexistente (`404`) de un acceso denegado a un préstamo ajeno (`403`, requerido explícitamente en la tabla de pruebas en Postman).

---

## Bloque 5: Pruebas, Uso de IA y Preguntas de Cierre

### 19. ¿Qué ocurre si alguien intenta eliminar un préstamo mediante la API y por qué?
**Respuesta:**  
`detalle_prestamo` ([prestamos/views.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/views.py#L273)) solo declara `@api_view(["GET", "PUT", "PATCH"])`. Por lo tanto, cualquier solicitud `DELETE /api/prestamos/<id>/` (incluso de un administrador) es rechazada con **`405 Method Not Allowed`** y un mensaje claro en español explicando que los préstamos no pueden eliminarse para conservar el historial.

---

### 20. ¿Qué recomendación recibieron de la Inteligencia Artificial, cómo la aplicaron y cómo comprobaron que funcionaba?
**Respuesta:**  
La IA nos hizo dos observaciones clave combinadas sobre seguridad y concurrencia en `Prestamo`:
1. **Qué sugirió:** No depender solo de `read_only=True` en el serializador (porque ignora en silencio campos enviados por el cliente) y añadir en SQLite un `UniqueConstraint` parcial sobre `equipo` cuando `fecha_devolucion IS NULL`.
2. **Qué adoptamos y qué modificamos:** Adoptamos la validación de `self.initial_data` y el `UniqueConstraint` en `Prestamo.Meta.constraints`, pero **modificamos** el manejo en la vista `listar_prestamos` agregando `select_for_update()` y capturando `IntegrityError` dentro de `transaction.atomic()` para responder JSON **`400 Bad Request`** en español en lugar de un error `500` de base de datos. También **descartamos** la sugerencia de cambiar a `ModelViewSet` con `BrowsableAPIRenderer` para cumplir con la prohibición de interfaz HTML y mantener el control estricto de métodos HTTP.
3. **Cómo lo comprobamos:** Aplicamos las migraciones verificando el índice parcial en SQLite y ejecutamos las 14 pruebas automatizadas (`python manage.py test`) más las 33 solicitudes en Postman, validando que un equipo prestado rechaza un segundo préstamo (`400`), que al devolverlo vuelve a admitir préstamos sin perder el historial, y que enviar `solicitante` o cambiar `equipo` con `PATCH` devuelve `400` sin modificar la base de datos.
