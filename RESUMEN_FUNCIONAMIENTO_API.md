# Resumen del Funcionamiento de la API y su Relación con el Proyecto PrestaLab

Este documento explica de manera clara y directa **cómo funciona internamente la API RESTful de PrestaLab**, **cómo se conectan todos sus archivos** y **cómo responde a la problemática del laboratorio**, pensado también como guía rápida de estudio y defensa del proyecto.

---

## 1. ¿Qué papel cumple la API dentro del proyecto?

En una aplicación web tradicional de Django, las vistas devuelven páginas HTML (`templates`) listas para ver en el navegador. En **PrestaLab**, en cambio, construimos una **API RESTful pura**:

- **No entrega pantallas HTML**, sino **datos estructurados en formato JSON** (`application/json`).
- Actúa como el **cerebro central del laboratorio**: recibe solicitudes HTTP desde un cliente (**Postman**, o en el futuro una app móvil o frontend web), verifica quién es el usuario mediante un **token JWT**, comprueba si cumple los permisos y las **8 reglas de negocio**, consulta o actualiza **SQLite (`db.sqlite3`)** a través del **ORM de Django**, y devuelve una respuesta JSON con un código de estado HTTP preciso.

### Relación directa con el problema del laboratorio

| Problema de la planilla manual | Cómo lo resuelve la API de PrestaLab |
| :--- | :--- |
| No se sabía con certeza si un equipo estaba libre o prestado. | `EquipoSerializer` expone el campo calculado `disponible`, que vale `true` únicamente si el equipo tiene `activo = true` y **no posee ningún préstamo con `fecha_devolucion = null`**. |
| Se podía anotar dos veces el mismo equipo sin haberlo devuelto. | La API bloquea un segundo préstamo vigente en tres capas: serializador (`400`), bloqueo transaccional (`select_for_update`) e índice único parcial en SQLite (`UniqueConstraint`). |
| Cualquiera podía escribir otro nombre de solicitante o alterar fechas. | `solicitante` se toma obligatoriamente del usuario autenticado por JWT (`request.user`), y `fecha_prestamo` / `fecha_devolucion` las asigna el servidor automáticamente. Si alguien intenta enviarlas en el JSON, se rechaza con `400`. |
| Al borrar un equipo antiguo se perdía quién lo había usado. | Las llaves foráneas usan `on_delete=models.PROTECT` (respondiendo `409 Conflict` si tiene historial), los equipos se dan de baja con `PATCH {"activo": false}`, y los préstamos no admiten `DELETE` (`405 Method Not Allowed`). |
| No había separación entre alumnos/docentes y encargados. | Se usa `User.is_staff`: cualquier usuario autenticado consulta el catálogo y gestiona **sus propios** préstamos, pero solo un administrador (`is_staff=True`) administra el catálogo y ve/devuelve préstamos de todos. |

---

## 2. El recorrido completo de una solicitud HTTP en el código

Cada vez que presionan **Send** en Postman, la solicitud atraviesa **7 etapas** exactas dentro de `prestalab_api/`:

```mermaid
flowchart TD
    A["1. Cliente (Postman)\nEnvía Método + URL + Header Bearer JWT + Body JSON"] --> B["2. Enrutamiento URL\nconfig/urls.py (/api/) -> prestamos/urls.py"]
    B --> C["3. Autenticación JWT (SimpleJWT)\nValida firma del token y carga request.user desde auth_user"]
    C -->|Sin token o inválido| E401["401 Unauthorized (exceptions.py)"]
    C -->|Token válido| D["4. Permisos (prestamos/permissions.py)\nRevisa is_staff y titularidad del préstamo"]
    D -->|Sin permiso| E403["403 Forbidden (exceptions.py)"]
    D -->|Autorizado| V["5. Vista (@api_view en prestamos/views.py)\nSelecciona operación según GET / POST / PUT / PATCH / DELETE"]
    V --> S["6. Serializador (prestamos/serializers.py)\nValida tipos, unicidad y las 8 reglas de negocio"]
    S -->|Datos inválidos| E400["400 Bad Request (sin guardar nada en BD)"]
    S -->|Datos válidos| M["7. Modelos ORM y SQLite (prestamos/models.py -> db.sqlite3)\nGuarda o consulta dentro de transaction.atomic()"]
    M --> R["Respuesta Response(...) -> JSONRenderer\nConvierte Python (True/None) a JSON (true/null) + Código HTTP"]
```

---

## 3. Mapa archivo por archivo: ¿qué hace cada parte del proyecto?

Si necesitan ubicar o explicar cualquier parte del código, esta es la responsabilidad exacta de cada archivo:

### Carpeta `config/` (Configuración global del servidor)
- **[config/settings.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/config/settings.py):**
  - Registra las aplicaciones instaladas (`rest_framework`, `rest_framework_simplejwt` y `prestamos`).
  - Configura la base de datos local **SQLite** (`BASE_DIR / "db.sqlite3"`).
  - Configura `REST_FRAMEWORK` para usar **únicamente `JSONRenderer` y `JSONParser`** (sin interfaz HTML navegable), exigir autenticación `JWTAuthentication` + `IsAuthenticated` por defecto, y conectar nuestro manejador de errores `manejador_excepciones_api`.
  - Configura `SIMPLE_JWT` (duración de `access` en 60 minutos, `refresh` en 1 día y prefijo `Bearer`).
- **[config/urls.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/config/urls.py):**
  - Define los dos prefijos raíz del proyecto: `/admin/` (panel Django Admin) y `/api/` (que delega todas las rutas de la API a `prestamos/urls.py`).

### Carpeta `prestamos/` (Lógica de negocio de la API)
- **[prestamos/models.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/models.py):**
  - Define las 3 entidades del dominio (`Categoria`, `Equipo` y `Prestamo`) conectadas al modelo nativo `User` de Django mediante `ForeignKey(..., on_delete=models.PROTECT)`.
  - Incluye `EquipoQuerySet.con_disponibilidad()`, que calcula en **una sola consulta SQL (`Exists`)** si cada equipo tiene préstamos vigentes (evitando el problema de `1 + N` consultas).
  - Define la propiedad `equipo.disponible` y la restricción `UniqueConstraint` parcial en `Prestamo` (`WHERE fecha_devolucion IS NULL`).
- **[prestamos/serializers.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/serializers.py):**
  - Traduce instancias/QuerySets del ORM a diccionarios listos para JSON y valida los datos de entrada antes de tocar la base de datos.
  - Usa listas **explícitas** en `Meta.fields` (para no exponer campos por accidente) y campos derivados de solo lectura (`nombre_categoria`, `disponible`, `codigo_equipo`, `nombre_equipo`, `username_solicitante`, `vigente`).
  - Aplica las validaciones de negocio (`validate_nombre`, `validate_codigo` y `validate()`).
- **[prestamos/permissions.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/permissions.py):**
  - `EsAdministradorOSoloLectura`: deja hacer `GET` a cualquier usuario autenticado, pero exige `request.user.is_staff == True` para `POST`, `PUT`, `PATCH` y `DELETE` en categorías y equipos.
  - `EsPropietarioPrestamoOAdministrador`: permite ver o devolver un préstamo únicamente si pertenece al usuario autenticado (`obj.solicitante_id == request.user.id`) o si es administrador (`is_staff=True`).
- **[prestamos/views.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/views.py):**
  - Contiene las vistas basadas en funciones con `@api_view`:
    - `listar_categorias` y `detalle_categoria`
    - `listar_equipos` y `detalle_equipo`
    - `listar_prestamos`, `detalle_prestamo` y `devolver_prestamo`
    - `PrestaLabTokenObtainPairView` (personaliza el mensaje en español cuando las credenciales JWT son inválidas) y `ruta_api_no_encontrada` (garantiza que cualquier URL `/api/...` inexistente responda en JSON y nunca en HTML: `404` si el usuario está autenticado, o `401` si no envió token).
- **[prestamos/exceptions.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/exceptions.py):**
  - Intercepta errores de DRF y SimpleJWT (`400` JSON malformado, `401` sin token o token vencido, `405` método no permitido como `DELETE` en préstamos, `415` tipo de contenido incorrecto) para entregar siempre mensajes claros en español.
- **[prestamos/urls.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/urls.py):**
  - Conecta cada endpoint (`token/`, `token/refresh/`, `categorias/`, `equipos/`, `prestamos/`, `prestamos/<int:pk>/devolver/`) con su vista.
- **[prestamos/management/commands/cargar_datos_prueba.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/management/commands/cargar_datos_prueba.py):**
  - Comando `python manage.py cargar_datos_prueba --reiniciar` que deja creados los 3 usuarios (`admin`, `usuario1`, `usuario2`), las 3 categorías, los 5 equipos y los 2 préstamos iniciales.
- **[prestamos/tests.py](file:///C:/Users/iScreamyy6/Documents/Eva4/prestalab_api/prestamos/tests.py):**
  - 14 pruebas automatizadas (`python manage.py test`) que comprueban todos los casos de éxito, rechazo, permisos y rendimiento SQL.

---

## 4. Funcionamiento detallado de los 4 módulos de endpoints

### A. Autenticación JWT (`/api/token/` y `/api/token/refresh/`)
1. El cliente envía `POST /api/token/` con `{"username": "usuario1", "password": "usuario1"}`.
2. Si es válido, recibe `200 OK` con dos tokens:
   - **`access`**: se envía en cada petición protegida dentro del header `Authorization: Bearer <access>`.
   - **`refresh`**: cuando el `access` caduca, se envía a `POST /api/token/refresh/` para recibir un nuevo `access`.
3. Si las credenciales fallan o no se envía token a un endpoint protegido, la API responde **`401 Unauthorized`**.

### B. Categorías (`/api/categorias/` y `/api/categorias/<id>/`)
- **Lectura (`GET`)**: permitida a todo usuario autenticado (`200 OK`).
- **Escritura (`POST`, `PUT`, `PATCH`)**: solo administrador (`is_staff=True`). Valida que `nombre` sea obligatorio y único sin importar mayúsculas/minúsculas (`400 Bad Request` si se repite).
- **Eliminación (`DELETE`)**: solo administrador. Si la categoría no tiene equipos, responde `204 No Content` (cuerpo vacío); si tiene equipos asociados, `models.PROTECT` impide borrarla y responde **`409 Conflict`**.

### C. Equipos (`/api/equipos/` y `/api/equipos/<id>/`)
- **Lectura (`GET`)**: permitida a todo usuario autenticado. Informa en cada equipo `"disponible": true/false` y admite filtros opcionales (`?disponible=true`, `?activo=true`, `?categoria=1`).
- **Escritura (`POST`, `PUT`, `PATCH`)**: solo administrador. Valida que `codigo` sea único (ej. `NB-001`) y que `categoria` exista.
- **Eliminación vs. Inactivación**: si un equipo nunca tuvo préstamos, `DELETE` lo borra (`204 No Content`). Si ya tiene préstamos en el historial (vigentes o devueltos), `DELETE` responde **`409 Conflict`** y el administrador puede desactivarlo con `PATCH /api/equipos/<id>/` enviando `{"activo": false}` (`200 OK`).

### D. Préstamos y Devoluciones (`/api/prestamos/` y `/api/prestamos/<id>/devolver/`)
- **Solicitar préstamo (`POST /api/prestamos/`)**: cualquier usuario autenticado envía `{"equipo": 1, "observacion": "..."}`.
  - Verifica que el equipo esté `activo` (Regla 1) y no tenga otro préstamo vigente (Regla 2).
  - Rechaza con `400` si el cliente intenta enviar `solicitante` o fechas en el JSON (Reglas 3, 4 y 5).
  - Guarda `solicitante = request.user` y `fecha_prestamo` automática, respondiendo `201 Created`.
- **Consultar préstamos (`GET /api/prestamos/` y `/api/prestamos/<id>/`)**:
  - Un usuario común solo ve los suyos en el listado, y si intenta consultar el ID de otro usuario recibe **`403 Forbidden`**.
  - Un administrador ve todos los préstamos del sistema.
- **Devolver préstamo (`POST /api/prestamos/<id>/devolver/`)**:
  - Solo puede ejecutarlo el dueño del préstamo o un administrador (`403` si es ajeno).
  - Si ya había sido devuelto antes, responde `400 Bad Request` (Regla 6).
  - Si estaba vigente, registra `fecha_devolucion = timezone.now()`, pasa `vigente` a `false` y el equipo vuelve a quedar `disponible: true` (siempre que el equipo siga `activo: true`).
- **Historial protegido**: `DELETE /api/prestamos/<id>/` no está permitido para ningún rol y responde **`405 Method Not Allowed`**.

---

## 5. Preguntas clave para defensa oral (con respuestas rápidas)

1. **¿Cuál es la diferencia entre `401 Unauthorized` y `403 Forbidden` en nuestra API?**
   - **`401`** significa *"no sé quién eres"* (no enviaste token JWT o el token es inválido/expirado).
   - **`403`** significa *"sí sé quién eres, pero no tienes permiso"* (por ejemplo, `usuario1` autenticado intentando crear un equipo sin ser `is_staff`, o `usuario2` intentando ver un préstamo de `usuario1`).

2. **¿Por qué en el listado usamos `Serializer(queryset, many=True)` y en el detalle `Serializer(objeto)` sin `many=True`?**
   - Porque una consulta de listado entrega una **colección (`QuerySet`)** de varios registros y debe serializarse como una **lista JSON `[...]`**, mientras que el detalle entrega **una sola instancia** y debe serializarse como un **objeto JSON `{...}`**.

3. **¿Qué diferencia hay entre crear con `Serializer(data=request.data)` y actualizar con `Serializer(instancia, data=request.data, partial=...)`?**
   - Si no pasamos una `instancia` existente, `serializer.save()` ejecuta un `INSERT` creando un registro nuevo (`POST` -> `201`).
   - Al pasar la `instancia` recuperada de la base, `serializer.save()` ejecuta un `UPDATE` sobre ese mismo `id` sin duplicarlo (`200`). Y `partial=True` (usado en `PATCH`) permite enviar solo los campos que cambian, mientras que en `PUT` (`partial=False`) se exige enviar todos los campos editables.

4. **¿Por qué el método `__str__` del modelo no define lo que sale en el JSON?**
   - `__str__` solo define cómo se muestra el objeto como texto en **Django Admin** o en la consola de Python. Qué campos salen en el JSON y cómo se validan lo decide exclusivamente la clase **`ModelSerializer`** en `prestamos/serializers.py`.

5. **¿Por qué cuando el cliente envía `solicitante` en el body de `POST /api/prestamos/` revisamos `self.initial_data` en vez de dejarlo solo como `read_only=True`?**
   - Porque en DRF los campos `read_only=True` enviados en el JSON se **ignoran en silencio** y la petición igual se guardaría con `201`. Revisando `self.initial_data` cumplimos estrictamente la Regla 3 y la Regla 7: rechazamos la solicitud inválida con **`400 Bad Request`** sin guardar cambios (Regla 8).

6. **¿Cómo comprobaron la recomendación recibida de la Inteligencia Artificial?**
   - Adoptamos y adaptamos el `UniqueConstraint` parcial en SQLite (`WHERE fecha_devolucion IS NULL`) junto con `transaction.atomic()` y `select_for_update()` capturando `IntegrityError` para devolver JSON `400` en lugar de un error `500`. Lo comprobamos aplicando `migrate`, corriendo las 14 pruebas con `python manage.py test` y verificando en Postman que un equipo ocupado rechaza un segundo préstamo (`400`), pero una vez devuelto sí permite volver a prestarse sin perder el registro histórico anterior.
