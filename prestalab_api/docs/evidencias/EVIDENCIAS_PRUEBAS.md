# Documento de Evidencias de Pruebas — PrestaLab (Evaluación 4)

**Integrantes:** Benjamín Antipa y Álvaro Obregon  
**Asignatura:** Programación Back End — Unidad 3 (API RESTful con integración a base de datos)  
**Proyecto:** PrestaLab — API RESTful para administración y préstamo de equipos de laboratorio  
**Seguridad de evidencias:** Se emplearon exclusivamente cuentas y datos ficticios de laboratorio. Los tokens JWT vigentes fueron omitidos y sustituidos por `<TOKEN_JWT_OMITIDO_POR_SEGURIDAD>`.

## 1. Perfiles ficticios utilizados

| Rol en el sistema | Usuario (`username`) | `is_staff` | Propósito en pruebas |
|---|---|---|---|
| Administrador de laboratorio | `admin` | `True` | CRUD de categorías y equipos, protección de historial, consulta global de préstamos |
| Usuario de Prueba 1 | `usuario1` | `False` | Consulta de catálogo, registro y devolución de préstamos propios |
| Usuario de Prueba 2 | `usuario2` | `False` | Verificación de separación de accesos y rechazo de préstamos simultáneos |

## 2. Matriz resumen de resultados

| Caso | Situación comprobada | Solicitud | Esperado | Obtenido | Estado |
|---|---|---|---|---|---|
| `01A` | Credenciales válidas (obtención de tokens JWT) | `POST /api/token/` | `200 OK` | `200 OK` | Aprobada |
| `01B` | Credenciales inválidas (rechazo de autenticación) | `POST /api/token/` | `401 Unauthorized` | `401 Unauthorized` | Aprobada |
| `02` | Renovación del token JWT | `POST /api/token/refresh/` | `200 OK` | `200 OK` | Aprobada |
| `03` | Solicitud sin autenticación | `GET /api/equipos/` | `401 Unauthorized` | `401 Unauthorized` | Aprobada |
| `04` | Usuario común intenta administrar equipos | `POST /api/equipos/` | `403 Forbidden` | `403 Forbidden` | Aprobada |
| `05A` | Creación de categoría válida (Administrador) | `POST /api/categorias/` | `201 Created` | `201 Created` | Aprobada |
| `05B` | Creación de equipo válido (Administrador) | `POST /api/equipos/` | `201 Created` | `201 Created` | Aprobada |
| `06` | Código de equipo repetido | `POST /api/equipos/` | `400 Bad Request` | `400 Bad Request` | Aprobada |
| `07` | Préstamo de equipo disponible | `POST /api/prestamos/` | `201 Created` | `201 Created` | Aprobada |
| `08` | Segundo préstamo del mismo equipo con préstamo vigente | `POST /api/prestamos/` | `400 Bad Request` | `400 Bad Request` | Aprobada |
| `09` | Préstamo de equipo inactivo | `POST /api/prestamos/` | `400 Bad Request` | `400 Bad Request` | Aprobada |
| `10` | Consulta de un préstamo ajeno por usuario común | `GET /api/prestamos/3/` | `403 Forbidden` | `403 Forbidden` | Aprobada |
| `11` | Devolución válida de préstamo | `POST /api/prestamos/3/devolver/` | `200 OK` | `200 OK` | Aprobada |
| `12` | Segunda devolución del mismo préstamo | `POST /api/prestamos/3/devolver/` | `400 Bad Request` | `400 Bad Request` | Aprobada |
| `13` | Eliminación de equipo con historial de préstamos | `DELETE /api/equipos/1/` | `409 Conflict` | `409 Conflict` | Aprobada |
| `14` | Eliminación de categoría con equipos asociados | `DELETE /api/categorias/1/` | `409 Conflict` | `409 Conflict` | Aprobada |
| `15` | Rechazo al intentar enviar solicitante en el cuerpo (Regla 3) | `POST /api/prestamos/` | `400 Bad Request` | `400 Bad Request` | Aprobada |
| `16` | Inmutabilidad de equipo/solicitante en préstamo registrado (Regla 7) | `PATCH /api/prestamos/3/` | `400 Bad Request` | `400 Bad Request` | Aprobada |
| `17` | Prohibición de eliminar préstamos mediante la API | `DELETE /api/prestamos/3/` | `405 Method Not Allowed` | `405 Method Not Allowed` | Aprobada |
| `18` | Inactivación de equipo con historial mediante PATCH | `PATCH /api/equipos/1/` | `200 OK` | `200 OK` | Aprobada |

---

## Evidencia 01A: Credenciales válidas (obtención de tokens JWT)

- **Método y URL:** `POST http://127.0.0.1:8000/api/token/`
- **Perfil / Autenticación:** `Público (sin token previo)`
- **Código esperado:** `200 OK` | **Código obtenido:** `200 OK`
- **Resultado de la prueba:** APROBADA — Se autenticó correctamente al usuario administrador (admin) y se entregaron los tokens access y refresh (omitidos por seguridad).

**Datos enviados (Request Body):**
```json
{
  "username": "admin",
  "password": "admin"
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "refresh": "<TOKEN_JWT_OMITIDO_POR_SEGURIDAD>",
  "access": "<TOKEN_JWT_OMITIDO_POR_SEGURIDAD>"
}
```

![Captura Evidencia 01A](capturas/evidencia_01a.png)

---

## Evidencia 01B: Credenciales inválidas (rechazo de autenticación)

- **Método y URL:** `POST http://127.0.0.1:8000/api/token/`
- **Perfil / Autenticación:** `Público (sin token previo)`
- **Código esperado:** `401 Unauthorized` | **Código obtenido:** `401 Unauthorized`
- **Resultado de la prueba:** APROBADA — La API rechazó las credenciales incorrectas con estado 401 Unauthorized y mensaje comprensible en español.

**Datos enviados (Request Body):**
```json
{
  "username": "admin",
  "password": "ClaveIncorrecta999"
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "detail": "Credenciales inválidas. No se encontró una cuenta activa con los datos proporcionados."
}
```

![Captura Evidencia 01B](capturas/evidencia_01b.png)

---

## Evidencia 02: Renovación del token JWT

- **Método y URL:** `POST http://127.0.0.1:8000/api/token/refresh/`
- **Perfil / Autenticación:** `Público (envío de refresh token)`
- **Código esperado:** `200 OK` | **Código obtenido:** `200 OK`
- **Resultado de la prueba:** APROBADA — SimpleJWT validó el token de renovación y emitió un nuevo token de acceso.

**Datos enviados (Request Body):**
```json
{
  "refresh": "<TOKEN_JWT_OMITIDO_POR_SEGURIDAD>"
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "access": "<TOKEN_JWT_OMITIDO_POR_SEGURIDAD>"
}
```

![Captura Evidencia 02](capturas/evidencia_02.png)

---

## Evidencia 03: Solicitud sin autenticación

- **Método y URL:** `GET http://127.0.0.1:8000/api/equipos/`
- **Perfil / Autenticación:** `Sin encabezado Authorization`
- **Código esperado:** `401 Unauthorized` | **Código obtenido:** `401 Unauthorized`
- **Resultado de la prueba:** APROBADA — El endpoint protegido rechazó el acceso anónimo devolviendo 401 Unauthorized con mensaje claro en español.

**Datos enviados (Request Body):**
```json
// Sin cuerpo en la solicitud
```

**Respuesta obtenida (Response Body):**
```json
{
  "detail": "Autenticación requerida. Debe enviar un token JWT válido en el encabezado Authorization (Bearer <token>)."
}
```

![Captura Evidencia 03](capturas/evidencia_03.png)

---

## Evidencia 04: Usuario común intenta administrar equipos

- **Método y URL:** `POST http://127.0.0.1:8000/api/equipos/`
- **Perfil / Autenticación:** `Bearer JWT · usuario1 (is_staff=False)`
- **Código esperado:** `403 Forbidden` | **Código obtenido:** `403 Forbidden`
- **Resultado de la prueba:** APROBADA — La operación fue rechazada con 403 Forbidden sin guardar ningún registro.

**Datos enviados (Request Body):**
```json
{
  "codigo": "NB-900",
  "nombre": "Notebook No Autorizado",
  "categoria": 1,
  "descripcion": "Intento de registro por usuario sin is_staff",
  "activo": true
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "detail": "Acceso denegado. Solo los administradores pueden crear, modificar o eliminar categorías y equipos."
}
```

![Captura Evidencia 04](capturas/evidencia_04.png)

---

## Evidencia 05A: Creación de categoría válida (Administrador)

- **Método y URL:** `POST http://127.0.0.1:8000/api/categorias/`
- **Perfil / Autenticación:** `Bearer JWT · admin (is_staff=True)`
- **Código esperado:** `201 Created` | **Código obtenido:** `201 Created`
- **Resultado de la prueba:** APROBADA — La categoría fue creada y persistida en SQLite con identificador autogenerado.

**Datos enviados (Request Body):**
```json
{
  "nombre": "Audio y Video",
  "descripcion": "Micrófonos, capturadoras e interfaces de sonido."
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "id": 4,
  "nombre": "Audio y Video",
  "descripcion": "Micrófonos, capturadoras e interfaces de sonido."
}
```

![Captura Evidencia 05A](capturas/evidencia_05a.png)

---

## Evidencia 05B: Creación de equipo válido (Administrador)

- **Método y URL:** `POST http://127.0.0.1:8000/api/equipos/`
- **Perfil / Autenticación:** `Bearer JWT · admin (is_staff=True)`
- **Código esperado:** `201 Created` | **Código obtenido:** `201 Created`
- **Resultado de la prueba:** APROBADA — El equipo se registró correctamente asociado a la nueva categoría e informa disponible: true.

**Datos enviados (Request Body):**
```json
{
  "codigo": "AUD-001",
  "nombre": "Micrófono Condensador Rode NT-USB",
  "categoria": 4,
  "descripcion": "Micrófono USB de estudio con soporte y filtro.",
  "activo": true
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "id": 6,
  "codigo": "AUD-001",
  "nombre": "Micrófono Condensador Rode NT-USB",
  "categoria": 4,
  "nombre_categoria": "Audio y Video",
  "descripcion": "Micrófono USB de estudio con soporte y filtro.",
  "activo": true,
  "disponible": true
}
```

![Captura Evidencia 05B](capturas/evidencia_05b.png)

---

## Evidencia 06: Código de equipo repetido

- **Método y URL:** `POST http://127.0.0.1:8000/api/equipos/`
- **Perfil / Autenticación:** `Bearer JWT · admin (is_staff=True)`
- **Código esperado:** `400 Bad Request` | **Código obtenido:** `400 Bad Request`
- **Resultado de la prueba:** APROBADA — El serializador detectó la duplicidad del código NB-001 y rechazó la solicitud con 400 Bad Request.

**Datos enviados (Request Body):**
```json
{
  "codigo": "NB-001",
  "nombre": "Notebook Duplicado",
  "categoria": 1,
  "descripcion": "Prueba de código repetido",
  "activo": true
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "codigo": [
    "Ya existe un equipo registrado con este código."
  ]
}
```

![Captura Evidencia 06](capturas/evidencia_06.png)

---

## Evidencia 07: Préstamo de equipo disponible

- **Método y URL:** `POST http://127.0.0.1:8000/api/prestamos/`
- **Perfil / Autenticación:** `Bearer JWT · usuario1 (is_staff=False)`
- **Código esperado:** `201 Created` | **Código obtenido:** `201 Created`
- **Resultado de la prueba:** APROBADA — El préstamo quedó registrado automáticamente a nombre de usuario1 con fecha_prestamo automática y fecha_devolucion en null.

**Datos enviados (Request Body):**
```json
{
  "equipo": 1,
  "observacion": "Préstamo para práctica de laboratorio de redes."
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "id": 3,
  "equipo": 1,
  "codigo_equipo": "NB-001",
  "nombre_equipo": "Notebook Lenovo ThinkPad E14",
  "solicitante": 2,
  "username_solicitante": "usuario1",
  "fecha_prestamo": "2026-12-11T13:52:43.243483-03:00",
  "fecha_devolucion": null,
  "vigente": true,
  "observacion": "Préstamo para práctica de laboratorio de redes."
}
```

![Captura Evidencia 07](capturas/evidencia_07.png)

---

## Evidencia 08: Segundo préstamo del mismo equipo con préstamo vigente

- **Método y URL:** `POST http://127.0.0.1:8000/api/prestamos/`
- **Perfil / Autenticación:** `Bearer JWT · usuario2 (is_staff=False)`
- **Código esperado:** `400 Bad Request` | **Código obtenido:** `400 Bad Request`
- **Resultado de la prueba:** APROBADA — La solicitud fue rechazada con 400 Bad Request porque el equipo NB-001 mantiene un préstamo vigente.

**Datos enviados (Request Body):**
```json
{
  "equipo": 1,
  "observacion": "Segundo intento de préstamo sobre NB-001."
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "equipo": [
    "El equipo seleccionado ya tiene un préstamo vigente y no está disponible."
  ]
}
```

![Captura Evidencia 08](capturas/evidencia_08.png)

---

## Evidencia 09: Préstamo de equipo inactivo

- **Método y URL:** `POST http://127.0.0.1:8000/api/prestamos/`
- **Perfil / Autenticación:** `Bearer JWT · usuario1 (is_staff=False)`
- **Código esperado:** `400 Bad Request` | **Código obtenido:** `400 Bad Request`
- **Resultado de la prueba:** APROBADA — Se cumplió la Regla 1 que impide prestar equipos marcados como inactivos (activo: false).

**Datos enviados (Request Body):**
```json
{
  "equipo": 4,
  "observacion": "Solicitud sobre equipo CAM-001 inactivo."
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "equipo": [
    "Un equipo inactivo no puede prestarse."
  ]
}
```

![Captura Evidencia 09](capturas/evidencia_09.png)

---

## Evidencia 10: Consulta de un préstamo ajeno por usuario común

- **Método y URL:** `GET http://127.0.0.1:8000/api/prestamos/3/`
- **Perfil / Autenticación:** `Bearer JWT · usuario2 (is_staff=False)`
- **Código esperado:** `403 Forbidden` | **Código obtenido:** `403 Forbidden`
- **Resultado de la prueba:** APROBADA — Se rechazó el acceso con 403 Forbidden al comprobar que el préstamo pertenece a usuario1.

**Datos enviados (Request Body):**
```json
// Sin cuerpo en la solicitud
```

**Respuesta obtenida (Response Body):**
```json
{
  "detail": "Acceso denegado. No tiene permisos para consultar o gestionar préstamos pertenecientes a otro usuario."
}
```

![Captura Evidencia 10](capturas/evidencia_10.png)

---

## Evidencia 11: Devolución válida de préstamo

- **Método y URL:** `POST http://127.0.0.1:8000/api/prestamos/3/devolver/`
- **Perfil / Autenticación:** `Bearer JWT · usuario1 (is_staff=False)`
- **Código esperado:** `200 OK` | **Código obtenido:** `200 OK`
- **Resultado de la prueba:** APROBADA — Se registró automáticamente fecha_devolucion, vigente pasó a false y el equipo NB-001 quedó liberado (disponible: true).

**Datos enviados (Request Body):**
```json
{
  "observacion": "Equipo devuelto en óptimas condiciones con su cargador."
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "id": 3,
  "equipo": 1,
  "codigo_equipo": "NB-001",
  "nombre_equipo": "Notebook Lenovo ThinkPad E14",
  "solicitante": 2,
  "username_solicitante": "usuario1",
  "fecha_prestamo": "2026-12-11T13:52:43.243483-03:00",
  "fecha_devolucion": "2026-12-11T13:52:43.411647-03:00",
  "vigente": false,
  "observacion": "Equipo devuelto en óptimas condiciones con su cargador."
}
```

![Captura Evidencia 11](capturas/evidencia_11.png)

---

## Evidencia 12: Segunda devolución del mismo préstamo

- **Método y URL:** `POST http://127.0.0.1:8000/api/prestamos/3/devolver/`
- **Perfil / Autenticación:** `Bearer JWT · usuario1 (is_staff=False)`
- **Código esperado:** `400 Bad Request` | **Código obtenido:** `400 Bad Request`
- **Resultado de la prueba:** APROBADA — Se rechazó con 400 Bad Request evitando sobrescribir la fecha original de devolución (Regla 6).

**Datos enviados (Request Body):**
```json
{}
```

**Respuesta obtenida (Response Body):**
```json
{
  "detail": [
    "Este préstamo ya fue devuelto anteriormente y no puede devolverse nuevamente."
  ]
}
```

![Captura Evidencia 12](capturas/evidencia_12.png)

---

## Evidencia 13: Eliminación de equipo con historial de préstamos

- **Método y URL:** `DELETE http://127.0.0.1:8000/api/equipos/1/`
- **Perfil / Autenticación:** `Bearer JWT · admin (is_staff=True)`
- **Código esperado:** `409 Conflict` | **Código obtenido:** `409 Conflict`
- **Resultado de la prueba:** APROBADA — PROTECT impidió el borrado respondiendo 409 Conflict y conservando intactos el equipo y su historial.

**Datos enviados (Request Body):**
```json
// Sin cuerpo en la solicitud
```

**Respuesta obtenida (Response Body):**
```json
{
  "detail": "No se puede eliminar el equipo porque tiene préstamos registrados en el historial. Puede marcarlo como inactivo (activo: false) para conservar el historial."
}
```

![Captura Evidencia 13](capturas/evidencia_13.png)

---

## Evidencia 14: Eliminación de categoría con equipos asociados

- **Método y URL:** `DELETE http://127.0.0.1:8000/api/categorias/1/`
- **Perfil / Autenticación:** `Bearer JWT · admin (is_staff=True)`
- **Código esperado:** `409 Conflict` | **Código obtenido:** `409 Conflict`
- **Resultado de la prueba:** APROBADA — La API impidió eliminar la categoría Notebooks con 409 Conflict porque tiene equipos asociados.

**Datos enviados (Request Body):**
```json
// Sin cuerpo en la solicitud
```

**Respuesta obtenida (Response Body):**
```json
{
  "detail": "No se puede eliminar la categoría porque tiene equipos asociados."
}
```

![Captura Evidencia 14](capturas/evidencia_14.png)

---

## Evidencia 15: Rechazo al intentar enviar solicitante en el cuerpo (Regla 3)

- **Método y URL:** `POST http://127.0.0.1:8000/api/prestamos/`
- **Perfil / Autenticación:** `Bearer JWT · usuario1 (is_staff=False)`
- **Código esperado:** `400 Bad Request` | **Código obtenido:** `400 Bad Request`
- **Resultado de la prueba:** APROBADA — La solicitud fue rechazada explícitamente con 400 Bad Request en lugar de aceptar o ignorar silenciosamente el campo solicitante.

**Datos enviados (Request Body):**
```json
{
  "equipo": 5,
  "solicitante": 3
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "solicitante": [
    "El usuario solicitante se obtiene automáticamente del usuario autenticado y no debe enviarse en la solicitud."
  ]
}
```

![Captura Evidencia 15](capturas/evidencia_15.png)

---

## Evidencia 16: Inmutabilidad de equipo/solicitante en préstamo registrado (Regla 7)

- **Método y URL:** `PATCH http://127.0.0.1:8000/api/prestamos/3/`
- **Perfil / Autenticación:** `Bearer JWT · usuario1 (is_staff=False)`
- **Código esperado:** `400 Bad Request` | **Código obtenido:** `400 Bad Request`
- **Resultado de la prueba:** APROBADA — Se rechazó el cambio de equipo sobre el préstamo registrado devolviendo 400 Bad Request sin modificar el registro.

**Datos enviados (Request Body):**
```json
{
  "equipo": 5
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "equipo": [
    "No se permite cambiar el equipo de un préstamo registrado."
  ]
}
```

![Captura Evidencia 16](capturas/evidencia_16.png)

---

## Evidencia 17: Prohibición de eliminar préstamos mediante la API

- **Método y URL:** `DELETE http://127.0.0.1:8000/api/prestamos/3/`
- **Perfil / Autenticación:** `Bearer JWT · admin (is_staff=True)`
- **Código esperado:** `405 Method Not Allowed` | **Código obtenido:** `405 Method Not Allowed`
- **Resultado de la prueba:** APROBADA — El método DELETE respondió 405 Method Not Allowed con mensaje explícito de conservación del historial.

**Datos enviados (Request Body):**
```json
// Sin cuerpo en la solicitud
```

**Respuesta obtenida (Response Body):**
```json
{
  "detail": "Método \"DELETE\" no permitido. Los préstamos no pueden eliminarse mediante la API para conservar el historial."
}
```

![Captura Evidencia 17](capturas/evidencia_17.png)

---

## Evidencia 18: Inactivación de equipo con historial mediante PATCH

- **Método y URL:** `PATCH http://127.0.0.1:8000/api/equipos/1/`
- **Perfil / Autenticación:** `Bearer JWT · admin (is_staff=True)`
- **Código esperado:** `200 OK` | **Código obtenido:** `200 OK`
- **Resultado de la prueba:** APROBADA — El administrador marcó el equipo con historial como inactivo (activo: false, disponible: false), conservando su historial de préstamos.

**Datos enviados (Request Body):**
```json
{
  "activo": false
}
```

**Respuesta obtenida (Response Body):**
```json
{
  "id": 1,
  "codigo": "NB-001",
  "nombre": "Notebook Lenovo ThinkPad E14",
  "categoria": 1,
  "nombre_categoria": "Notebooks",
  "descripcion": "Intel Core i5, 16 GB RAM, 512 GB SSD.",
  "activo": false,
  "disponible": false
}
```

![Captura Evidencia 18](capturas/evidencia_18.png)

---
