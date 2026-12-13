# Manual de Usuario — PrestaLab API RESTful

**Sistema:** PrestaLab — API RESTful para el Préstamo y Devolución de Equipos de Laboratorio  
**Integrantes:** Benjamín Antipa y Álvaro Obregon  
**Entorno de ejecución:** Local (`http://127.0.0.1:8000/`) con SQLite, Postman y Django Admin

---

## 1. Requisitos Previos

Antes de iniciar el sistema en un computador local, verifique contar con:

- **Python `3.12` o superior** instalado en el equipo.
- **Postman** instalado para importar la colección y enviar solicitudes HTTP/JSON.
- **Navegador web** (opcional, únicamente si desea ingresar al panel de administración de usuarios `/admin/`).

> SQLite 3 viene integrado de forma nativa con Python y Django, por lo que no necesita instalar servidores de bases de datos externos.

---

## 2. Instalación Limpia y Puesta en Marcha

Abra una terminal dentro de la carpeta `prestalab_api` y siga los pasos según su consola:

### Opción A — Windows PowerShell

```powershell
cd prestalab_api
python -m venv entorno
.\entorno\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py cargar_datos_prueba --reiniciar
python manage.py runserver
```

> **Si PowerShell bloquea `Activate.ps1` por permisos de ejecución**, ejecute los comandos directamente usando el intérprete del entorno virtual sin modificar políticas del sistema:
> ```powershell
> .\entorno\Scripts\python.exe -m pip install -r requirements.txt
> .\entorno\Scripts\python.exe manage.py migrate
> .\entorno\Scripts\python.exe manage.py cargar_datos_prueba --reiniciar
> .\entorno\Scripts\python.exe manage.py runserver
> ```

### Opción B — Símbolo del Sistema (CMD)

```bat
cd prestalab_api
py -m venv entorno
entorno\Scripts\activate.bat
pip install -r requirements.txt
python manage.py migrate
python manage.py cargar_datos_prueba --reiniciar
python manage.py runserver
```

---

## 3. Cómo Acceder a `localhost`

Al ejecutar `python manage.py runserver`, la terminal indicará que el servidor está activo en `http://127.0.0.1:8000/` (equivalente a `http://localhost:8000/`).

| Canal de Acceso | Dirección URL | Herramienta | Cómo Ingresar |
| :--- | :--- | :--- | :--- |
| **API RESTful PrestaLab** *(Uso principal)* | `http://127.0.0.1:8000/api/...` | **Postman** | Encabezado `Authorization: Bearer <access_token>` obtenido en `POST /api/token/`. |
| **Panel Django Admin** *(Gestión de usuarios)* | `http://127.0.0.1:8000/admin/` | **Navegador Web** | Usuario `admin` / Contraseña `admin`. |

> **Nota importante:** Esta API no utiliza páginas web ni templates HTML en su raíz (`http://127.0.0.1:8000/`). Si abre directamente `http://127.0.0.1:8000/api/equipos/` en el navegador sin enviar un token JWT, recibirá la respuesta JSON `401 Unauthorized` (`"Autenticación requerida..."`), lo cual confirma que la seguridad JWT está protegiendo los endpoints.

---

## 4. Credenciales y Datos Iniciales de Prueba

El comando `python manage.py cargar_datos_prueba --reiniciar` (y el archivo `db.sqlite3` incluido) deja cargados **tres usuarios** y un conjunto completo de datos iniciales para probar todos los flujos:

### 4.1 Usuarios de Prueba

| Perfil | Usuario (`username`) | Contraseña | `is_staff` | Nombre Visible | Alcance en el Sistema |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Administrador** | `admin` | `admin` | `True` | `Administrador PrestaLab` | Acceso a `/admin/`, CRUD completo de categorías y equipos, consulta global de préstamos y devolución de cualquier préstamo. |
| **Usuario de Prueba 1** | `usuario1` | `usuario1` | `False` | `Usuario de Prueba 1` | Consulta categorías y equipos; solicita préstamos propios; consulta y devuelve únicamente sus préstamos. |
| **Usuario de Prueba 2** | `usuario2` | `usuario2` | `False` | `Usuario de Prueba 2` | Consulta categorías y equipos; solicita préstamos propios; permite verificar rechazo (`403`) al consultar o devolver préstamos de `usuario1`. |

### 4.2 Categorías, Equipos y Préstamos Precargados

- **Categorías:**
  - `id=1` — `Notebooks`
  - `id=2` — `Proyectores`
  - `id=3` — `Cámaras`
- **Equipos:**
  - `id=1` (`NB-001`) — *Notebook Lenovo ThinkPad E14* (`activo: true`, **`disponible: true`**) $\rightarrow$ Disponible para solicitar en préstamo.
  - `id=2` (`NB-002`) — *Notebook Dell Latitude 5440* (`activo: true`, **`disponible: false`**) $\rightarrow$ Ocupado con el préstamo vigente #1 de `usuario1`.
  - `id=3` (`PRY-001`) — *Proyector Epson PowerLite E20* (`activo: true`, **`disponible: true`**) $\rightarrow$ Posee préstamo histórico #2 ya devuelto (protegido frente a `DELETE` con `409 Conflict`).
  - `id=4` (`CAM-001`) — *Cámara Canon EOS Rebel T7* (`activo: false`, **`disponible: false`**) $\rightarrow$ Equipo inactivo en mantención (no se puede prestar).
  - `id=5` (`CAM-002`) — *Cámara Sony Alpha ZV-E10* (`activo: true`, **`disponible: true`**) $\rightarrow$ Equipo disponible sin historial.
- **Préstamos:**
  - `id=1` (**vigente**): `NB-002` solicitado por `usuario1` (`fecha_devolucion: null`).
  - `id=2` (**devuelto / historial**): `PRY-001` solicitado por `usuario2` (`fecha_devolucion` registrada).

---

## 5. Uso Paso a Paso en Postman

### Paso 1: Importar la Colección
1. Abra **Postman**.
2. Haga clic en **Import** (esquina superior izquierda).
3. Seleccione el archivo [`prestalab_api/postman/PrestaLab.postman_collection.json`](prestalab_api/postman/PrestaLab.postman_collection.json).
4. Se cargará la colección **`PrestaLab - Evaluación 4 (API RESTful Completa)`** organizada en 4 carpetas numeradas (33 solicitudes en total).

### Paso 2: Iniciar Sesión y Obtener Tokens JWT (Carpeta `01`)
1. Despliegue la carpeta **`01. Autenticación JWT y Seguridad`**.
2. Ejecute con **Send** las solicitudes de inicio de sesión:
   - **`1.1 Login Administrador`** (`admin` / `admin`) $\rightarrow$ guarda el token automáticamente en `{{admin_access_token}}`.
   - **`1.2 Login Usuario de Prueba 1`** (`usuario1` / `usuario1`) $\rightarrow$ guarda automáticamente `{{user1_access_token}}` y `{{user1_refresh_token}}`.
   - **`1.3 Login Usuario de Prueba 2`** (`usuario2` / `usuario2`) $\rightarrow$ guarda automáticamente `{{user2_access_token}}`.
3. **Renovar token:** El token `access` dura **60 minutos**. Cuando caduque (o cuando quiera probar la renovación), ejecute **`1.5 Renovación del token JWT`** (`POST /api/token/refresh/`), que enviará `{{user1_refresh_token}}` y actualizará `{{user1_access_token}}` automáticamente.

### Paso 3: Flujo del Usuario Común (`usuario1` / `usuario2`)
1. **Consultar catálogo y disponibilidad:**
   - Ejecute **`2.1 Listar categorías`** (`GET /api/categorias/`) y **`3.2 Listar equipos e informar disponibilidad`** (`GET /api/equipos/`).
   - Si quiere ver solo los equipos que se pueden pedir en ese momento, ejecute **`3.3 Filtrar equipos disponibles`** (`GET /api/equipos/?disponible=true`).
2. **Solicitar un préstamo:**
   - Ejecute **`4.1 Préstamo de equipo disponible NB-001`** (`POST /api/prestamos/`) enviando en el Body JSON únicamente:
     ```json
     {
         "equipo": 1,
         "observacion": "Préstamo para evaluación práctica de redes."
     }
     ```
   - No debe enviar `solicitante` ni `fecha_prestamo`; la API los asigna automáticamente y devuelve `201 Created`.
3. **Consultar sus propios préstamos:**
   - Ejecute **`4.5 Listar préstamos propios`** (`GET /api/prestamos/`). Solo aparecerán los registros del usuario autenticado.
   - Si `usuario2` intenta ver o devolver un préstamo de `usuario1` (**`4.6`**), recibirá `403 Forbidden`.
4. **Registrar la devolución:**
   - Ejecute **`4.9 Devolución válida del préstamo`** (`POST /api/prestamos/<id>/devolver/`), opcionalmente con `{"observacion": "..."}` o `{}` vacío.
   - La API registra automáticamente `fecha_devolucion`, cambia `vigente` a `false` y vuelve a marcar el equipo como `"disponible": true` (si permanece activo).

### Paso 4: Flujo del Administrador (`admin`)
1. **Administrar categorías (`Carpeta 02`):**
   - Cree categorías con **`2.3`** (`POST /api/categorias/`), edítelas con **`2.5`** (`PATCH`) o compruebe la protección de integridad con **`2.6`** (`DELETE` sobre categoría con equipos $\rightarrow$ `409 Conflict`).
2. **Administrar equipos (`Carpeta 03`):**
   - Cree equipos con **`3.4`** (`POST /api/equipos/`).
   - Para actualizar todos los campos editables use **`3.6`** (`PUT`); para cambiar solo un campo (como estado o descripción) use **`3.8`** (`PATCH`).
   - **Dar de baja un equipo con historial:** Si intenta eliminar (`DELETE`) un equipo que ya tuvo préstamos (como `PRY-001`, `id=3`), la API responde `409 Conflict` (**`3.7`**). En ese caso, desactívelo con `PATCH /api/equipos/<id>/` enviando `{"activo": false}` (**`3.8`**) para conservar todo su historial.
3. **Supervisar y recepcionar préstamos (`Carpeta 04`):**
   - Ejecute **`4.11 Consultar todos los préstamos`** (`GET /api/prestamos/`) para ver los préstamos de todos los usuarios.
   - Puede registrar la devolución de cualquier préstamo ejecutando `POST /api/prestamos/<id>/devolver/` con el token de `admin`.

### Paso 5: Ejecución Automática de Toda la Colección
Si desea ejecutar las **33 pruebas** automáticamente en secuencia:
1. Reinicie la base de datos con `python manage.py cargar_datos_prueba --reiniciar`.
2. En Postman haga clic derecho sobre **`PrestaLab - Evaluación 4 (API RESTful Completa)`** $\rightarrow$ **Run collection**.
3. Presione **Run PrestaLab...** y compruebe que todas las aserciones queden en verde (`PASS`).

---

## 6. Creación de Nuevos Usuarios desde Django Admin

La API no expone un endpoint de registro público; los usuarios se crean desde Django Admin:

1. Abra en su navegador http://127.0.0.1:8000/admin/.
2. Inicie sesión con usuario **`admin`** y contraseña **`admin`**.
3. Entre en **Autenticación y autorización $\rightarrow$ Usuarios $\rightarrow$ Añadir usuario**.
4. Ingrese el `Nombre de usuario` y la contraseña, guarde y configure sus permisos:
   - Deje **`Es staff` desmarcado** (`is_staff=False`) si será un **Usuario común**.
   - Marque **`Es staff`** (`is_staff=True`) si será **Administrador** del catálogo y préstamos.

---

## 7. Mantenimiento, Pruebas y Solución de Errores Frecuentes

### Comandos útiles
```bash
# Restaurar usuarios y datos iniciales limpios después de probar en Postman
python manage.py cargar_datos_prueba --reiniciar

# Ejecutar las 14 pruebas automatizadas del proyecto
python manage.py test -v 2
```

### Tabla rápida de códigos de error

| Código HTTP | Significado | Qué revisar o hacer |
| :---: | :--- | :--- |
| **`400 Bad Request`** | Regla de negocio o validación fallida | Revise el JSON de respuesta: puede ser código/nombre duplicado, equipo inactivo u ocupado, préstamo ya devuelto, `PUT` incompleto, o envío indebido de `solicitante`/fechas/`equipo` en el body. |
| **`401 Unauthorized`** | Sin token o token inválido/expirado | Ejecute `1.1`, `1.2`, `1.3` o `1.5 Renovación del token` en Postman y verifique el header `Authorization: Bearer <token>`. |
| **`403 Forbidden`** | Permisos insuficientes | Está intentando modificar categorías/equipos con un usuario común (`is_staff=False`), o intentando ver/devolver un préstamo que pertenece a otro usuario. |
| **`404 Not Found`** | Registro o ruta inexistente | El `id` consultado no existe en la base de datos o la URL bajo `/api/` es incorrecta. |
| **`405 Method Not Allowed`** | Método HTTP no admitido | Por ejemplo, intentar `DELETE /api/prestamos/<id>/` (los préstamos no pueden eliminarse para conservar el historial). |
| **`409 Conflict`** | Registro protegido por relaciones | Está intentando eliminar una categoría con equipos asociados o un equipo con préstamos en su historial. En equipos, use `PATCH` con `{"activo": false}`. |
| **`415 Unsupported Media Type`** | Formato de envío incorrecto | En Postman asegúrese de usar **Body $\rightarrow$ raw $\rightarrow$ JSON** (`Content-Type: application/json`). |
