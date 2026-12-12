# INFORME TÉCNICO DE PROYECTO Y DOCUMENTACIÓN DE API RESTFUL
## SISTEMA DE PRÉSTAMO DE EQUIPOS DE LABORATORIO (PRESTALAB)
### INSTITUCIÓN EDUCATIVA — LABORATORIO DE EQUIPAMIENTO TECNOLÓGICO

---

<div align="center">

```
██████╗ ██████╗ ███████╗███████╗████████╗ █████╗ ██╗      █████╗ ██████╗ 
██╔══██╗██╔══██╗██╔════╝██╔════╝╚══██╔══╝██╔══██╗██║     ██╔══██╗██╔══██╗
██████╔╝██████╔╝█████╗  ███████╗   ██║   ███████║██║     ███████║██████╔╝
██╔═══╝ ██╔══██╗██╔══╝  ╚════██║   ██║   ██╔══██║██║     ██╔══██║██╔══██╗
██║     ██║  ██║███████╗███████║   ██║   ██║  ██║███████╗██║  ██║██████╔╝
╚═╝     ╚═╝  ╚═╝╚══════╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═════╝ 
```

### DOCUMENTACIÓN DE DESARROLLO, DESPLIEGUE LOCAL, MANUAL DE USUARIO Y SEGURIDAD JWT
**Evaluación 4 (30 %) — Programación Back End · Unidad 3**

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2%2B%20%7C%206.x-092E20?style=flat-square&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-API%20RESTful%20JSON-AD0000?style=flat-square)
![JWT](https://img.shields.io/badge/Seguridad-SimpleJWT%20Bearer-000000?style=flat-square&logo=jsonwebtokens)
![SQLite](https://img.shields.io/badge/Persistencia-SQLite3-003B57?style=flat-square&logo=sqlite&logoColor=white)
![QA](https://img.shields.io/badge/Tests-14%2F14%20OK%20%7C%20Postman%2033%2F33-16A34A?style=flat-square)

</div>

---

### FICHA DE IDENTIFICACIÓN ACADÉMICA

| Antecedente | Detalle |
| :--- | :--- |
| **Institución** | INACAP — Sede La Serena |
| **Carrera** | Ingeniería en Informática |
| **Asignatura** | Programación Back End |
| **Docente** | Mariavictoria Freites Ayala |
| **Unidad** | 3. API RESTful con integración a base de datos |
| **Proyecto / Evaluación** | Evaluación 4: **PrestaLab** — API RESTful para el préstamo de equipos |
| **Integrantes** | **Benjamín Antipa** y **Álvaro Obregon** |
| **Modalidad y Ponderación** | Parejas — 30 % (Instrumento: Escala de apreciación) |
| **Entorno de Ejecución** | Ejecución local (`http://127.0.0.1:8000/`) con SQLite y Postman |
| **Fecha de Entrega** | 18/12/2026 |

---

## RESUMEN EJECUTIVO (ABSTRACT)

El presente documento describe la instalación, operación, arquitectura y validación de **PrestaLab**, una **API RESTful** diseñada para administrar el catálogo de equipos de un laboratorio educativo (notebooks, proyectores, cámaras y periféricos audiovisuales) y controlar el registro de sus préstamos y devoluciones conservando el historial completo.

Desarrollada con **Django**, **Django REST Framework (DRF)**, **SimpleJWT** y **SQLite (`db.sqlite3`)** para ser consumida exclusivamente en formato **JSON (`application/json`)** desde **Postman**, la solución integra: autenticación mediante tokens JWT de acceso y renovación; control de permisos basado en el atributo nativo `is_staff` de Django y validación de titularidad sobre cada préstamo; protección de integridad referencial (`on_delete=models.PROTECT` con respuestas `409 Conflict`) y restricción parcial `UniqueConstraint` en base de datos para impedir préstamos vigentes simultáneos; cálculo dinámico de disponibilidad en tiempo constante `O(1)` libre de consultas `N+1`; bloqueo de eliminación de préstamos (`405 Method Not Allowed`); **14 suites automatizadas (`APITestCase`)**, **33 solicitudes en Postman** y **20 evidencias comprobadas**.

---

## ÍNDICE DE CONTENIDOS

```
1. DESPLIEGUE LOCAL, INSTALACIÓN LIMPIA Y ACCESO A LOCALHOST
   1.1 Requisitos Previos de Ejecución
   1.2 Instalación y Puesta en Marcha desde Cero (PowerShell y CMD)
   1.3 Cómo Acceder a localhost (API en Postman vs. Panel Django Admin)
   1.4 Comandos Rápidos de Funcionamiento, Pruebas y Reinicio de Base de Datos
2. CREDENCIALES DE ACCESO Y DATOS INICIALES DE PRUEBA
   2.1 Matriz Oficial de Credenciales del Sistema
   2.2 Catálogo Inicial Precargado (Categorías y Equipos)
   2.3 Préstamos Iniciales Precargados para Verificación Inmediata
3. MANUAL DE USUARIO PASO A PASO (POSTMAN Y DJANGO ADMIN)
   3.1 Paso 1: Importar la Colección Oficial en Postman
   3.2 Paso 2: Iniciar Sesión y Renovar Tokens JWT Automáticamente
   3.3 Paso 3: Operación como Usuario Común (usuario1 / usuario2)
   3.4 Paso 4: Operación como Administrador (admin)
   3.5 Paso 5: Gestión de Usuarios desde Django Admin (/admin/)
   3.6 Diagnóstico Rápido y Solución de Errores Frecuentes
4. INTRODUCCIÓN, PROBLEMÁTICA Y OBJETIVOS DEL SISTEMA
   4.1 Contexto y Problemática Diagnóstica del Laboratorio
   4.2 Solución Propuesta y Objetivos de la Unidad 3
5. ARQUITECTURA TECNOLÓGICA Y ORGANIZACIÓN DE CARPETAS
   5.1 Stack Tecnológico Seleccionado
   5.2 Estructura Jerárquica y Modular del Proyecto
6. MODELO DE DATOS Y PERSISTENCIA RELACIONAL
   6.1 Entidades y Diccionario de Datos Principal
   6.2 Diagrama Oficial del Modelo Entidad-Relación (MER)
   6.3 Análisis de Cardinalidades y Reglas de Integridad Referencial
   6.4 Diagrama Entidad-Relación Conceptual (Mermaid)
7. SEGURIDAD JWT, PERFILES Y CONTROL DE ACCESO
   7.1 Arquitectura Stateless con SimpleJWT
   7.2 Diagrama de Secuencia de Autenticación y Autorización
   7.3 Matriz Oficial de Permisos por Operación
   7.4 Separación de Accesos en Préstamos Propios vs. Ajenos
8. ESPECIFICACIÓN DE ENDPOINTS RESTFUL, REGLAS DE NEGOCIO Y EJEMPLOS JSON
   8.1 Mapa Completo de Endpoints y Códigos HTTP
   8.2 Matriz de Trazabilidad de las 8 Reglas de Negocio
   8.3 Contratos y Ejemplos JSON (Solicitudes, Respuestas y Errores)
9. ASEGURAMIENTO DE CALIDAD, POSTMAN Y EVIDENCIAS DE FUNCIONAMIENTO
   9.1 Suite Automatizada de Pruebas (python manage.py test)
   9.2 Trazabilidad de las 13 Pruebas Obligatorias en Postman y 20 Evidencias
10. EVALUACIÓN DEL USO DE INTELIGENCIA ARTIFICIAL EN EL PROYECTO
    10.1 Matriz Resumen de Recomendaciones Analizadas
    10.2 Análisis Crítico: Recomendaciones Adoptadas, Modificadas y Descartadas
11. CONCLUSIONES Y PROYECCIONES FUTURAS
12. ANEXO: PUNTOS DE ACCESO LOCALES Y CONTENIDO DEL PAQUETE DE ENTREGA
```

---

<div style="page-break-after: always;"></div>

## 1. DESPLIEGUE LOCAL, INSTALACIÓN LIMPIA Y ACCESO A `LOCALHOST`

### 1.1 Requisitos Previos de Ejecución
* **Python:** Versión `3.12` o superior instalada en el equipo.
* **Cliente API:** **Postman** (para importar y ejecutar la colección de pruebas).
* **Base de datos:** **SQLite 3** (integrada nativamente en Python y Django; no requiere instalar motores externos ni servidores en la nube).

### 1.2 Instalación y Puesta en Marcha desde Cero (PowerShell y CMD)

Para ejecutar y comprobar el sistema desde una **instalación completamente limpia** tras descomprimir el archivo ZIP, abra una terminal dentro de la carpeta `prestalab_api`:

#### Opción A — Windows PowerShell
```powershell
cd prestalab_api
python -m venv entorno
.\entorno\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py cargar_datos_prueba --reiniciar
python manage.py runserver
```

> **Nota para PowerShell:** Si la política `ExecutionPolicy` de Windows bloquea `Activate.ps1`, no necesita cambiar permisos del sistema; ejecute directamente el intérprete del entorno virtual:
> ```powershell
> .\entorno\Scripts\python.exe -m pip install -r requirements.txt
> .\entorno\Scripts\python.exe manage.py migrate
> .\entorno\Scripts\python.exe manage.py cargar_datos_prueba --reiniciar
> .\entorno\Scripts\python.exe manage.py runserver
> ```

#### Opción B — Símbolo del Sistema CMD (Windows)
```bat
cd prestalab_api
py -m venv entorno
entorno\Scripts\activate.bat
pip install -r requirements.txt
python manage.py migrate
python manage.py cargar_datos_prueba --reiniciar
python manage.py runserver
```

### 1.3 Cómo Acceder a `localhost` una vez Iniciado el Servidor

Al ejecutar `python manage.py runserver`, el servidor local queda escuchando en **`http://127.0.0.1:8000/`** (equivalente a `http://localhost:8000/`). Existen **dos canales de acceso** según la operación:

| Canal de Acceso | Dirección URL | Herramienta | Autenticación Requerida |
| :--- | :--- | :--- | :--- |
| **1. API RESTful PrestaLab** *(Principal)* | `http://127.0.0.1:8000/api/...` | **Postman** | Header `Authorization: Bearer <access_token>` obtenido en `POST /api/token/` |
| **2. Panel Django Admin** *(Gestión Usuarios)* | `http://127.0.0.1:8000/admin/` | **Navegador Web** | Usuario: `admin` / Contraseña: `admin` |

> **Comportamiento esperado en navegador:** Por especificación de la evaluación (*"La solución se utilizará desde Postman. No se requiere una interfaz web ni templates"* y *"Las solicitudes sin autenticación deben rechazarse"*), la raíz `http://127.0.0.1:8000/` no expone páginas HTML, y abrir `http://127.0.0.1:8000/api/equipos/` directamente en un navegador sin token JWT responde correctamente con el JSON `401 Unauthorized` (`"Autenticación requerida..."`).

### 1.4 Comandos Rápidos de Funcionamiento, Pruebas y Reinicio de Base de Datos

```bash
# Comprobar que la configuración de Django y SQLite no presenta errores
python manage.py check --database default

# Ejecutar las 14 suites automatizadas de pruebas (autenticación, permisos y reglas)
python manage.py test -v 2

# Restablecer usuarios, catálogo e historial inicial limpio en cualquier momento
python manage.py cargar_datos_prueba --reiniciar
```

---

<div style="page-break-after: always;"></div>

## 2. CREDENCIALES DE ACCESO Y DATOS INICIALES DE PRUEBA

> **Resguardo de seguridad:** Todas las cuentas emplean credenciales ficticias exclusivas para evaluación local. No se exponen contraseñas personales ni tokens JWT vigentes en el código, la colección exportada ni el documento de evidencias.

### 2.1 Matriz Oficial de Credenciales del Sistema

Estas cuentas ya vienen creadas en `db.sqlite3` (y se regeneran con `python manage.py cargar_datos_prueba --reiniciar`), permitiendo comprobar de inmediato la separación de accesos entre **un administrador y dos usuarios comunes**:

| Perfil en el Sistema | Usuario (`username`) | Contraseña | `is_staff` | Nombre Visible | Permisos Efectivos en PrestaLab |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Administrador** | `admin` | `admin` | `True` | `Administrador PrestaLab` | Acceso a `/admin/`, CRUD completo de categorías y equipos, consulta de todos los préstamos y devolución de cualquier préstamo. |
| **Usuario de Prueba 1** | `usuario1` | `usuario1` | `False` | `Usuario de Prueba 1` | Consulta de categorías y equipos, registro de préstamos para sí mismo, consulta y devolución exclusiva de sus préstamos. |
| **Usuario de Prueba 2** | `usuario2` | `usuario2` | `False` | `Usuario de Prueba 2` | Consulta de catálogo, préstamos propios y comprobación de rechazo (`403 Forbidden`) al intentar acceder a préstamos de `usuario1`. |

### 2.2 Catálogo Inicial Precargado (Categorías y Equipos)

#### Categorías Iniciales (`/api/categorias/`)

| ID | Nombre | Descripción | Equipos Asociados |
| :-: | :--- | :--- | :---: |
| `1` | `Notebooks` | Equipos portátiles para prácticas de programación y redes. | `NB-001`, `NB-002` |
| `2` | `Proyectores` | Proyectores multimedia para presentaciones en aula y laboratorio. | `PRY-001` |
| `3` | `Cámaras` | Cámaras fotográficas y de video para proyectos audiovisuales. | `CAM-001`, `CAM-002` |

#### Equipos Iniciales (`/api/equipos/`)

| ID | Código | Nombre del Equipo | Categoría | `activo` | `disponible` | Prueba que habilita de inmediato |
| :-: | :---: | :--- | :--- | :---: | :---: | :--- |
| `1` | `NB-001` | Notebook Lenovo ThinkPad E14 | Notebooks (`1`) | `true` | **`true`** | Préstamo válido de equipo disponible (`201 Created`). |
| `2` | `NB-002` | Notebook Dell Latitude 5440 | Notebooks (`1`) | `true` | **`false`** | Rechazo de segundo préstamo mientras está ocupado (`400`). |
| `3` | `PRY-001` | Proyector Epson PowerLite E20 | Proyectores (`2`) | `true` | **`true`** | Rechazo de eliminación por poseer historial de préstamos (`409`). |
| `4` | `CAM-001` | Cámara Canon EOS Rebel T7 | Cámaras (`3`) | `false` | **`false`** | Rechazo de préstamo sobre equipo inactivo (`400`). |
| `5` | `CAM-002` | Cámara Sony Alpha ZV-E10 | Cámaras (`3`) | `true` | **`true`** | Equipo disponible adicional sin préstamos previos. |

### 2.3 Préstamos Iniciales Precargados para Verificación Inmediata (`/api/prestamos/`)

| ID Préstamo | Equipo | Solicitante | `vigente` | `fecha_devolucion` | Prueba que habilita de inmediato |
| :-: | :--- | :---: | :---: | :---: | :--- |
| `1` | `NB-002` (`id=2`) | `usuario1` | **`true`** (Vigente) | `null` | Consulta de préstamo ajeno desde `usuario2` (`403 Forbidden`). |
| `2` | `PRY-001` (`id=3`) | `usuario2` | **`false`** (Devuelto) | Registrada | Rechazo de segunda devolución (`400`) y protección de historial (`409`). |

---

<div style="page-break-after: always;"></div>

## 3. MANUAL DE USUARIO PASO A PASO (POSTMAN Y DJANGO ADMIN)

### 3.1 Paso 1: Importar la Colección Oficial en Postman
1. Con el servidor corriendo (`python manage.py runserver`), abra **Postman**.
2. Haga clic en **Import** (esquina superior izquierda) y seleccione el archivo [`prestalab_api/postman/PrestaLab.postman_collection.json`](prestalab_api/postman/PrestaLab.postman_collection.json).
3. Se cargará la colección **`PrestaLab - Evaluación 4 (API RESTful Completa)`** con **4 carpetas temáticas** y **33 solicitudes** preconfiguradas sobre `{{base_url}}` (`http://127.0.0.1:8000`).

### 3.2 Paso 2: Iniciar Sesión y Renovar Tokens JWT Automáticamente
1. Despliegue la carpeta **`01. Autenticación JWT y Seguridad`**.
2. Presione **Send** en las tres primeras solicitudes:
   * **`1.1 Login Administrador`** (`admin` / `admin`) $\rightarrow$ guarda automáticamente el token en `{{admin_access_token}}`.
   * **`1.2 Login Usuario de Prueba 1`** (`usuario1` / `usuario1`) $\rightarrow$ guarda automáticamente `{{user1_access_token}}` y `{{user1_refresh_token}}`.
   * **`1.3 Login Usuario de Prueba 2`** (`usuario2` / `usuario2`) $\rightarrow$ guarda automáticamente `{{user2_access_token}}`.
3. Para renovar un token de acceso sin reenviar credenciales, ejecute **`1.5 Renovación del token JWT`** (`POST /api/token/refresh/`), que actualizará automáticamente `{{user1_access_token}}`.
4. Puede ejecutar también **`1.4`** (credenciales inválidas $\rightarrow$ `401`), **`1.6`** (sin token $\rightarrow$ `401`) y **`1.7`** (token adulterado $\rightarrow$ `401`).

### 3.3 Paso 3: Operación como Usuario Común (`usuario1` / `usuario2`)
1. **Consultar el catálogo y disponibilidad:**
   * En **`2.1 Listar categorías`** (`GET /api/categorias/`) y **`3.2 Listar equipos`** (`GET /api/equipos/`) podrá revisar todo el inventario e identificar qué equipos indican `"disponible": true`.
   * Con **`3.3 Filtrar equipos disponibles`** (`GET /api/equipos/?disponible=true`) obtendrá únicamente los equipos activos y libres para préstamo.
2. **Registrar un préstamo para sí mismo:**
   * Ejecute **`4.1 Préstamo de equipo disponible NB-001`** (`POST /api/prestamos/`) enviando en el Body JSON únicamente `{"equipo": 1, "observacion": "..."}`.
   * El sistema tomará automáticamente a `usuario1` desde su token JWT, asignará `fecha_prestamo`, dejará `fecha_devolucion: null` y cambiará la disponibilidad de `NB-001` a `false`.
3. **Consultar préstamos propios:**
   * Ejecute **`4.5 Listar préstamos propios`** (`GET /api/prestamos/`). Verá exclusivamente los préstamos de `usuario1`. Si `usuario2` intenta abrir un préstamo de `usuario1` (**`4.6`**), recibirá `403 Forbidden`.
4. **Registrar la devolución de un préstamo:**
   * Ejecute **`4.9 Devolución válida del préstamo`** (`POST /api/prestamos/<id>/devolver/`). El servidor registrará automáticamente `fecha_devolucion`, marcará `"vigente": false` y liberará el equipo (`"disponible": true`).

### 3.4 Paso 4: Operación como Administrador (`admin`)
1. **Crear, editar y eliminar categorías (`Carpeta 02`):**
   * Use **`2.3 Crear categoría válida`** (`POST /api/categorias/`) y **`2.5 Modificar categoría con PATCH`**.
   * Si intenta eliminar una categoría que ya posee equipos (**`2.6`**), el sistema protegerá la integridad devolviendo `409 Conflict`.
2. **Crear, editar e inactivar equipos (`Carpeta 03`):**
   * Registre nuevos equipos con **`3.4 Crear equipo válido`** (`POST /api/equipos/`) y actualícelos con **`3.6`** (`PUT` completo) o **`3.8`** (`PATCH` parcial).
   * **Baja lógica con conservación de historial:** Si un equipo tiene préstamos registrados (como `PRY-001`, `id=3`), `DELETE` es rechazado con `409 Conflict` (**`3.7`**). Para retirarlo del catálogo sin perder su historial, envíe `PATCH /api/equipos/<id>/` con `{"activo": false}` (**`3.8`**).
3. **Auditoría global y recepción de devoluciones:**
   * En **`4.11 Consultar todos los préstamos`** (`GET /api/prestamos/`), el administrador visualiza los préstamos de todos los usuarios y puede ejecutar `POST /api/prestamos/<id>/devolver/` sobre el préstamo de cualquier solicitante.

> **Ejecución automatizada de toda la colección:** Si hace clic derecho sobre la colección en Postman $\rightarrow$ **Run collection** (con la base recién reiniciada mediante `python manage.py cargar_datos_prueba --reiniciar`), las **33 solicitudes** se ejecutarán y aprobarán en secuencia automática.

### 3.5 Paso 5: Gestión de Usuarios desde Django Admin (`/admin/`)
1. Abra `http://127.0.0.1:8000/admin/` en el navegador e inicie sesión con **`admin`** / **`admin`**.
2. En **Autenticación y autorización $\rightarrow$ Usuarios $\rightarrow$ Añadir usuario**, cree cualquier cuenta adicional:
   * Deje **`Es staff` desmarcado** (`is_staff=False`) para perfil de **Usuario común**.
   * Marque **`Es staff`** (`is_staff=True`) para otorgar privilegios de **Administrador**.

### 3.6 Diagnóstico Rápido y Solución de Errores Frecuentes

| Código HTTP | Causa Habitual | Acción Recomendada |
| :---: | :--- | :--- |
| `400 Bad Request` | Código/nombre repetido, equipo ocupado o inactivo, préstamo ya devuelto o intento de enviar `solicitante`/fechas en el body. | Revise el detalle JSON del campo rechazado; la solicitud inválida no modifica ningún dato. |
| `401 Unauthorized` | Falta encabezado `Authorization: Bearer <token>` o el token caducó. | Ejecute `1.1`, `1.2`, `1.3` o `1.5 Renovación del token` en Postman. |
| `403 Forbidden` | Usuario sin `is_staff` intentando modificar catálogo o accediendo a un préstamo de otro usuario. | Utilice token de `admin` para catálogo o consulte únicamente préstamos propios. |
| `404 Not Found` | El `id` consultado o la subruta bajo `/api/` no existe en la base de datos. | Verifique los identificadores existentes mediante el endpoint `GET` de listado. |
| `405 Method Not Allowed` | Intento de enviar `DELETE` sobre `/api/prestamos/<id>/` u otro método no admitido. | Comportamiento esperado: los préstamos no pueden eliminarse para conservar el historial. |
| `409 Conflict` | Intento de eliminar una categoría con equipos o un equipo con historial de préstamos. | Para equipos con historial, utilice `PATCH` con `{"activo": false}`. |
| `415 Unsupported Media Type` | Solicitud enviada como texto plano en vez de JSON. | En Postman seleccione **Body $\rightarrow$ raw $\rightarrow$ JSON** (`Content-Type: application/json`). |

---

<div style="page-break-after: always;"></div>

## 4. INTRODUCCIÓN, PROBLEMÁTICA Y OBJETIVOS DEL SISTEMA

### 4.1 Contexto y Problemática Diagnóstica del Laboratorio
El laboratorio de una institución educativa presta diariamente **notebooks, proyectores y cámaras**. El registro previo en una planilla manual presentaba cinco limitaciones operativas:
1. **Falta de visibilidad inmediata de disponibilidad:** Dificultad para distinguir qué equipos estaban libres, prestados o inactivos por mantención.
2. **Riesgo de doble asignación:** Ausencia de validaciones que impidieran registrar un segundo préstamo sobre un equipo aún no devuelto.
3. **Inconsistencia en solicitantes y fechas:** Posibilidad de ingresar usuarios o fechas manuales erróneas.
4. **Fragilidad del historial:** Riesgo de borrar equipos antiguos perdiendo el registro histórico de préstamos asociados.
5. **Ausencia de control de acceso:** Inexistencia de separación técnica entre usuarios solicitantes y administradores del inventario.

### 4.2 Solución Propuesta y Objetivos de la Unidad 3
**PrestaLab** resuelve esta problemática mediante una **API RESTful** desacoplada en formato JSON que cumple progresivamente los cuatro ejes técnicos de la Unidad 3:

```mermaid
flowchart LR
    subgraph E1 ["1. Contrato RESTful JSON"]
        A1["DRF + JSONRenderer"]
        A2["Métodos y códigos HTTP"]
    end

    subgraph E2 ["2. Persistencia ORM"]
        B1["SQLite + Migraciones"]
        B2["Relaciones ForeignKey PROTECT"]
    end

    subgraph E3 ["3. CRUD y Validaciones"]
        C1["ModelSerializer explícito"]
        C2["8 Reglas de negocio"]
    end

    subgraph E4 ["4. Seguridad JWT y Pruebas"]
        D1["SimpleJWT (access/refresh)"]
        D2["Permisos is_staff + Postman"]
    end

    E1 --> E2 --> E3 --> E4
```

---

## 5. ARQUITECTURA TECNOLÓGICA Y ORGANIZACIÓN DE CARPETAS

### 5.1 Stack Tecnológico Seleccionado

| Capa / Componente | Tecnología | Especificación | Propósito en PrestaLab |
| :--- | :--- | :--- | :--- |
| **Lenguaje Back End** | Python | `3.12+` | Lógica de negocio y ejecución del servidor. |
| **Framework Base** | Django | `>= 5.2, < 7.0` | ORM, migraciones, modelo `auth.User` y panel `/admin/`. |
| **Framework API** | Django REST Framework | `>= 3.16, < 4.0` | Vistas `@api_view`, serializadores, permisos y respuestas JSON. |
| **Autenticación** | SimpleJWT + PyJWT | `>= 5.4` | Emisión y renovación de tokens JWT `Bearer`. |
| **Persistencia** | SQLite 3 | `db.sqlite3` | Base de datos relacional local con `UniqueConstraint` parcial. |
| **Pruebas y QA** | `APITestCase` + Postman | `14` suites / `33` requests | Comprobación automatizada e interactiva de todos los escenarios. |

### 5.2 Estructura Jerárquica y Modular del Proyecto

```text
prestalab_api/
├── config/                                   # Configuración central del proyecto Django
│   ├── __init__.py
│   ├── settings.py                           # SQLite, DRF (JSONRenderer), SimpleJWT y localización es-cl
│   ├── urls.py                               # Prefijos principales: /admin/ y /api/
│   ├── asgi.py
│   └── wsgi.py
├── prestamos/                                # Aplicación principal de dominio e inventario
│   ├── migrations/
│   │   └── 0001_initial.py                   # Esquema relacional e índice único parcial en SQLite
│   ├── management/commands/
│   │   └── cargar_datos_prueba.py            # Carga reproducible (--reiniciar) de usuarios y catálogo
│   ├── admin.py                              # Configuración de entidades en Django Admin
│   ├── apps.py
│   ├── exceptions.py                         # Manejador global de errores HTTP/JWT en JSON español
│   ├── models.py                             # Modelos Categoria, Equipo, Prestamo y QuerySet O(1)
│   ├── permissions.py                        # Clases de permisos por is_staff y titularidad
│   ├── serializers.py                        # Validaciones de campos, unicidad y reglas de negocio
│   ├── urls.py                               # Endpoints RESTful y respaldo JSON 404 en /api/
│   ├── views.py                              # Vistas transaccionales (@api_view)
│   └── tests.py                              # 14 suites automatizadas de pruebas (APITestCase)
├── postman/                                  # Recursos para pruebas en Postman
│   ├── PrestaLab.postman_collection.json     # Colección v2.1 exportada (33 solicitudes + scripts)
│   └── GUIA_POSTMAN.md                       # Guía rápida de importación y ejecución
├── docs/                                     # Diagramas y evidencias formales
│   ├── diagramas/
│   │   └── MER_PrestaLab.png                 # Diagrama oficial del Modelo Entidad-Relación
│   └── evidencias/
│       ├── Evidencias_Pruebas_PrestaLab.docx # Documento Word con tablas y 20 capturas PNG
│       ├── EVIDENCIAS_PRUEBAS.md             # Versión Markdown equivalente
│       └── capturas/                         # 20 capturas PNG (evidencia_01a.png .. evidencia_18.png)
├── .gitignore                                # Exclusión de entorno virtual, __pycache__ y temporales
├── db.sqlite3                                # Base SQLite lista con credenciales y datos de prueba
├── manage.py                                 # Utilidad de administración de Django
├── requirements.txt                          # Dependencias necesarias del proyecto
└── README.md                                 # Documentación general, credenciales y manual de usuario
```

---

<div style="page-break-after: always;"></div>

## 6. MODELO DE DATOS Y PERSISTENCIA RELACIONAL

### 6.1 Entidades y Diccionario de Datos Principal

| Tabla / Modelo | Clave Primaria | Campos y Condiciones | Reglas de Integridad |
| :--- | :---: | :--- | :--- |
| `auth_user` (`User`) | `id` (Auto) | `username` (único), `password` (hash), `first_name`, `last_name`, `is_staff`, `is_active` | Modelo nativo de Django; `is_staff=True` identifica al Administrador. |
| `prestamos_categoria` (`Categoria`) | `id` (Auto) | `nombre` (`VARCHAR(100)`, obligatorio y **único**), `descripcion` (`TEXT`, opcional) | No puede eliminarse si mantiene equipos asociados (`PROTECT` $\rightarrow$ `409`). |
| `prestamos_equipo` (`Equipo`) | `id` (Auto) | `codigo` (`VARCHAR(50)`, obligatorio y **único**), `nombre`, `categoria_id` (`FK`), `descripcion`, `activo` (`BOOL`) | Propiedad `disponible`: `True` si `activo=True` y no tiene préstamo vigente. |
| `prestamos_prestamo` (`Prestamo`) | `id` (Auto) | `equipo_id` (`FK`), `solicitante_id` (`FK`), `fecha_prestamo` (auto), `fecha_devolucion` (`NULL` si vigente), `observacion` | `UniqueConstraint` parcial cuando `fecha_devolucion IS NULL`. No eliminable (`405`). |

### 6.2 Diagrama Oficial del Modelo Entidad-Relación (MER)

<div align="center">

![Modelo Entidad-Relación (MER) Oficial — PrestaLab](prestalab_api/docs/diagramas/MER_PrestaLab.png)

*Figura 6.1: Modelo Entidad-Relación (MER) normalizado de PrestaLab con relaciones `ON DELETE PROTECT` e índice único parcial.*

</div>

### 6.3 Análisis de Cardinalidades y Reglas de Integridad Referencial
1. **`Categoria` $\xrightarrow{1:N}$ `Equipo` (`on_delete=models.PROTECT`):** Cada equipo pertenece a una categoría; intentar borrar una categoría con equipos responde `409 Conflict` conservando ambos registros.
2. **`Equipo` $\xrightarrow{1:N}$ `Prestamo` (`on_delete=models.PROTECT`):** Un equipo acumula historial de préstamos devueltos y como máximo un préstamo vigente; si tiene cualquier préstamo registrado, `DELETE` responde `409 Conflict` sugiriendo inactivarlo (`activo: false`).
3. **`User` $\xrightarrow{1:N}$ `Prestamo` (`on_delete=models.PROTECT`):** Vincula cada préstamo con el usuario autenticado que lo solicitó.

### 6.4 Diagrama Entidad-Relación Conceptual (Mermaid)

```mermaid
erDiagram
    CATEGORIA ||--o{ EQUIPO : "pertenece a (1:N PROTECT)"
    EQUIPO ||--o{ PRESTAMO : "registra historial (1:N PROTECT)"
    AUTH_USER ||--o{ PRESTAMO : "solicita (1:N PROTECT)"

    CATEGORIA {
        bigint id PK
        string nombre UK
        string descripcion
    }
    EQUIPO {
        bigint id PK
        string codigo UK
        string nombre
        bigint categoria_id FK
        string descripcion
        boolean activo
    }
    PRESTAMO {
        bigint id PK
        bigint equipo_id FK
        int solicitante_id FK
        datetime fecha_prestamo
        datetime fecha_devolucion
        string observacion
    }
    AUTH_USER {
        int id PK
        string username UK
        boolean is_staff
    }
```

---

<div style="page-break-after: always;"></div>

## 7. SEGURIDAD JWT, PERFILES Y CONTROL DE ACCESO

### 7.1 Arquitectura Stateless con SimpleJWT
* **Obtención de par de tokens (`POST /api/token/`):** Valida credenciales y retorna `access` (60 min) y `refresh` (24 h).
* **Renovación (`POST /api/token/refresh/`):** Recibe `refresh` y entrega un nuevo token `access`.
* **Protección por defecto:** Todos los demás endpoints exigen `Authorization: Bearer <access_token>`.

### 7.2 Diagrama de Secuencia de Autenticación y Autorización

```mermaid
sequenceDiagram
    autonumber
    actor Cliente as Postman
    participant Token as /api/token/ (SimpleJWT)
    participant API as Vista DRF (@api_view)
    participant Perm as permissions.py
    participant DB as SQLite3

    Cliente->>Token: POST {username, password}
    Token-->>Cliente: 200 OK {access, refresh} (o 401 si es inválido)
    Cliente->>API: Solicitud HTTP + Authorization: Bearer <access>
    API->>Perm: Verifica IsAuthenticated + is_staff / Titularidad
    alt Sin token o token inválido
        Perm-->>Cliente: 401 Unauthorized
    else Sin permisos de rol o préstamo perteneciente a otro usuario
        Perm-->>Cliente: 403 Forbidden
    else Autorizado
        API->>DB: Ejecuta consulta o escritura transaccional
        DB-->>Cliente: Respuesta JSON (200 / 201 / 204)
    end
```

### 7.3 Matriz Oficial de Permisos por Operación

| Operación | Sin Autenticación | Usuario Autenticado (`is_staff=False`) | Administrador (`is_staff=True`) |
| :--- | :---: | :---: | :---: |
| Obtener y renovar tokens JWT | Permitido | Permitido | Permitido |
| Consultar categorías y equipos (`GET`) | Rechazado (`401`) | **Permitido (`200`)** | **Permitido (`200`)** |
| Crear, modificar o eliminar categorías y equipos | Rechazado (`401`) | **No permitido (`403`)** | **Permitido (`201`/`200`/`204`)** |
| Registrar un préstamo para sí mismo | Rechazado (`401`) | **Permitido (`201`)** | **Permitido (`201`)** |
| Consultar préstamos (`GET`) | Rechazado (`401`) | **Solo los propios** (`403` si es ajeno) | **Todos (`200`)** |
| Registrar una devolución | Rechazado (`401`) | **Solo de sus propios préstamos** (`403` si es ajeno) | **De cualquier préstamo (`200`)** |

### 7.4 Separación de Accesos en Préstamos Propios vs. Ajenos
En `GET /api/prestamos/`, los usuarios con `is_staff=False` reciben un `QuerySet` filtrado por `solicitante=request.user`. En endpoints puntuales (`/api/prestamos/<id>/` y `/api/prestamos/<id>/devolver/`), primero se valida la existencia del registro (`404 Not Found` si no existe) y luego se verifica `EsPropietarioPrestamoOAdministrador`, devolviendo **`403 Forbidden`** ante cualquier intento de acceder o devolver un préstamo ajeno.

---

<div style="page-break-after: always;"></div>

## 8. ESPECIFICACIÓN DE ENDPOINTS RESTFUL, REGLAS DE NEGOCIO Y EJEMPLOS JSON

### 8.1 Mapa Completo de Endpoints y Códigos HTTP

| Módulo | Método | Endpoint | Descripción | Códigos HTTP |
| :--- | :---: | :--- | :--- | :--- |
| **JWT** | `POST` | `/api/token/` | Obtiene tokens `access` y `refresh`. | `200`, `400`, `401` |
| **JWT** | `POST` | `/api/token/refresh/` | Renueva el token `access`. | `200`, `400`, `401` |
| **Categorías** | `GET` | `/api/categorias/` | Lista todas las categorías. | `200`, `401` |
| **Categorías** | `POST` | `/api/categorias/` | Crea una categoría con nombre único (Admin). | `201`, `400`, `401`, `403` |
| **Categorías** | `GET` | `/api/categorias/<id>/` | Consulta detalle de una categoría. | `200`, `401`, `404` |
| **Categorías** | `PUT` / `PATCH` | `/api/categorias/<id>/` | Modifica una categoría existente (Admin). | `200`, `400`, `401`, `403`, `404` |
| **Categorías** | `DELETE` | `/api/categorias/<id>/` | Elimina categoría sin equipos asociados (Admin). | `204`, `401`, `403`, `404`, `409` |
| **Equipos** | `GET` | `/api/equipos/` | Lista equipos e informa `disponible` (`?disponible=`, `?activo=`, `?categoria=`). | `200`, `400`, `401` |
| **Equipos** | `POST` | `/api/equipos/` | Crea un equipo con código único (Admin). | `201`, `400`, `401`, `403` |
| **Equipos** | `GET` | `/api/equipos/<id>/` | Consulta detalle y disponibilidad de un equipo. | `200`, `401`, `404` |
| **Equipos** | `PUT` / `PATCH` | `/api/equipos/<id>/` | Edita datos o marca `{"activo": false}` (Admin). | `200`, `400`, `401`, `403`, `404` |
| **Equipos** | `DELETE` | `/api/equipos/<id>/` | Elimina equipo sin préstamos en historial (Admin). | `204`, `401`, `403`, `404`, `409` |
| **Préstamos** | `GET` | `/api/prestamos/` | Lista préstamos propios (común) o todos (Admin). Admite `?vigente=`. | `200`, `400`, `401` |
| **Préstamos** | `POST` | `/api/prestamos/` | Registra préstamo de equipo disponible al usuario autenticado. | `201`, `400`, `401` |
| **Préstamos** | `GET` | `/api/prestamos/<id>/` | Consulta detalle de un préstamo (propio o Admin). | `200`, `401`, `403`, `404` |
| **Préstamos** | `PATCH` / `PUT` | `/api/prestamos/<id>/` | Actualiza `observacion`; bloquea cambios de `equipo`/`solicitante`. | `200`, `400`, `401`, `403`, `404` |
| **Préstamos** | `DELETE` | `/api/prestamos/<id>/` | Bloqueado para conservar el historial de préstamos. | `405` |
| **Devolución** | `POST` / `PATCH` | `/api/prestamos/<id>/devolver/` | Registra automáticamente `fecha_devolucion` y libera el equipo si sigue activo. | `200`, `400`, `401`, `403`, `404` |

### 8.2 Matriz de Trazabilidad de las 8 Reglas de Negocio

| N° | Regla de Negocio Oficial | Implementación en PrestaLab |
| :-: | :--- | :--- |
| **1** | Un equipo inactivo no puede prestarse. | Validado en `PrestamoSerializer`, revalidado con `select_for_update()` en vista y en `Prestamo.clean()`. |
| **2** | Un equipo no puede tener más de un préstamo vigente. | Validado en serializador, bloqueado en transacción y respaldado con `UniqueConstraint` parcial en SQLite. |
| **3** | El usuario solicitante debe obtenerse del usuario autenticado y no desde el body. | `PrestamoSerializer` rechaza con `400` si `initial_data` incluye `solicitante`/`usuario` y asigna `request.user`. |
| **4** | La fecha de préstamo debe registrarse automáticamente. | `DateTimeField(auto_now_add=True)` + rechazo `400` ante envío manual de `fecha_prestamo`. |
| **5** | La devolución debe registrar automáticamente su fecha. | `devolver_prestamo` asigna `timezone.now()` y rechaza con `400` cualquier envío manual de `fecha_devolucion`. |
| **6** | Un préstamo ya devuelto no puede devolverse nuevamente. | `DevolucionPrestamoSerializer` rechaza con `400` si `fecha_devolucion` ya existe, conservando la fecha original. |
| **7** | No se permite cambiar el equipo ni el solicitante de un préstamo registrado. | `PrestamoSerializer` y `DevolucionPrestamoSerializer` rechazan con `400` cualquier cambio de `equipo` o `solicitante`. |
| **8** | Una solicitud rechazada no debe guardar cambios inválidos. | `is_valid(raise_exception=True)` se ejecuta siempre antes de `save()` dentro de `transaction.atomic()`. |

### 8.3 Contratos y Ejemplos JSON (Solicitudes, Respuestas y Errores)

#### Registro de Préstamo (`POST /api/prestamos/`)
```json
// Request Body
{
    "equipo": 1,
    "observacion": "Préstamo para práctica de laboratorio de redes."
}

// Response: 201 Created
{
    "id": 3,
    "equipo": 1,
    "codigo_equipo": "NB-001",
    "nombre_equipo": "Notebook Lenovo ThinkPad E14",
    "solicitante": 2,
    "username_solicitante": "usuario1",
    "fecha_prestamo": "2026-12-11T13:52:41-03:00",
    "fecha_devolucion": null,
    "vigente": true,
    "observacion": "Préstamo para práctica de laboratorio de redes."
}
```

#### Registro de Devolución (`POST /api/prestamos/3/devolver/`)
```json
// Request Body (opcional; también acepta {})
{
    "observacion": "Equipo devuelto en óptimas condiciones con su cargador."
}

// Response: 200 OK
{
    "id": 3,
    "equipo": 1,
    "codigo_equipo": "NB-001",
    "nombre_equipo": "Notebook Lenovo ThinkPad E14",
    "solicitante": 2,
    "username_solicitante": "usuario1",
    "fecha_prestamo": "2026-12-11T13:52:41-03:00",
    "fecha_devolucion": "2026-12-11T13:58:12-03:00",
    "vigente": false,
    "observacion": "Equipo devuelto en óptimas condiciones con su cargador."
}
```

---

<div style="page-break-after: always;"></div>

## 9. ASEGURAMIENTO DE CALIDAD, POSTMAN Y EVIDENCIAS DE FUNCIONAMIENTO

### 9.1 Suite Automatizada de Pruebas (`python manage.py test`)
`prestamos/tests.py` verifica de forma automatizada las **14 secciones** de seguridad JWT, permisos, CRUD, unicidad, restricciones parciales SQLite, rendimiento `O(1)` (`assertNumQueries(2)`) y errores JSON:

```text
Found 14 test(s).
test_01_jwt_credenciales_validas_invalidas_y_renovacion ... ok
test_02_solicitud_sin_autenticacion_rechazada_en_toda_la_api ... ok
test_03_permisos_usuario_comun_frente_a_categorias_y_equipos ... ok
test_04_admin_crud_completo_categorias_y_proteccion_409 ... ok
test_05_admin_crud_completo_equipos_put_vs_patch_y_unicidad ... ok
test_06_prestamo_valido_asignacion_automatica_y_cambio_disponibilidad ... ok
test_07_rechazo_manipulacion_solicitante_fechas_y_vigencia_en_creacion ... ok
test_08_rechazo_equipo_inactivo_y_segundo_prestamo_vigente ... ok
test_09_separacion_estricta_de_accesos_entre_usuarios_y_admin ... ok
test_10_inmutabilidad_equipo_solicitante_y_bloqueo_delete_prestamo ... ok
test_11_devolucion_valida_segunda_devolucion_y_equipo_inactivado_durante_prestamo ... ok
test_12_proteccion_historial_equipo_409_e_inactivacion_alternativa ... ok
test_13_optimizacion_consultas_sin_n_mas_1_y_filtros_query_params ... ok
test_14_respuestas_json_en_errores_de_formato_metodo_y_rutas_inexistentes ... ok
----------------------------------------------------------------------
Ran 14 tests in 11.9s — OK
```

### 9.2 Trazabilidad de las 13 Pruebas Obligatorias en Postman y 20 Evidencias

| N° | Situación Exigida en Pauta | Solicitud en Colección Postman | Evidencia Documentada | Código HTTP |
| :-: | :--- | :--- | :---: | :---: |
| **1** | Credenciales válidas e inválidas | `1.1`, `1.2`, `1.3` y `1.4` | `Evidencia 01A` y `01B` | `200` / `401` |
| **2** | Renovación del token | `1.5 Renovación del token JWT` | `Evidencia 02` | `200` |
| **3** | Solicitud sin autenticación | `1.6 Solicitud sin autenticación` | `Evidencia 03` | `401` |
| **4** | Usuario común intenta administrar equipos | `3.1 Usuario común intenta administrar equipos` | `Evidencia 04` | `403` |
| **5** | Creación de categoría y equipo válidos | `2.3 Crear categoría` y `3.4 Crear equipo` | `Evidencia 05A` y `05B` | `201` |
| **6** | Código de equipo repetido | `3.5 Código de equipo repetido` | `Evidencia 06` | `400` |
| **7** | Préstamo de equipo disponible | `4.1 Préstamo de equipo disponible NB-001` | `Evidencia 07` | `201` |
| **8** | Segundo préstamo del mismo equipo | `4.2 Segundo préstamo del mismo equipo` | `Evidencia 08` | `400` |
| **9** | Préstamo de equipo inactivo | `4.3 Préstamo de equipo inactivo CAM-001` | `Evidencia 09` | `400` |
| **10** | Consulta de un préstamo ajeno | `4.6 Consulta de un préstamo ajeno` | `Evidencia 10` | `403` |
| **11** | Devolución válida | `4.9 Devolución válida del préstamo` | `Evidencia 11` | `200` |
| **12** | Segunda devolución del mismo préstamo | `4.10 Segunda devolución del mismo préstamo` | `Evidencia 12` | `400` |
| **13** | Eliminación de equipo con historial | `3.7 Eliminación de equipo con historial` | `Evidencia 13` | `409` |
| **+** | *Complementarias:* Protección de categoría (`409`), Reglas 3 y 7 (`400`), bloqueo `DELETE` préstamo (`405`) e inactivación `PATCH` (`200`) | `2.6`, `3.8`, `4.4`, `4.7`, `4.8` | `Evidencias 14` a `18` | `409`/`400`/`405`/`200` |

---

<div style="page-break-after: always;"></div>

## 10. EVALUACIÓN DEL USO DE INTELIGENCIA ARTIFICIAL EN EL PROYECTO

En cumplimiento del **Apartado 9 de las instrucciones**, **Benjamín Antipa** y **Álvaro Obregon** utilizaron herramientas de inteligencia artificial como apoyo para estructurar, depurar y revisar la seguridad del código, evaluando críticamente y comprobando mediante pruebas cada recomendación recibida.

### 10.1 Matriz Resumen de Recomendaciones Analizadas

| Caso Técnico | Recomendación Recibida de la IA | Decisión Tomada | Resultado Comprobado |
| :--- | :--- | :---: | :--- |
| **Caso 1: Concurrencia e Inmutabilidad en Préstamos** | Agregar `UniqueConstraint` condicional en SQLite para préstamos vigentes y validar `initial_data` rechazando con `400` campos protegidos (`solicitante`, fechas, cambio de `equipo`). | **Adoptada con modificación** | Evita préstamos duplicados concurrentes y bloquea intentos de manipulación, adaptando `IntegrityError` a respuesta JSON `400` en español. |
| **Caso 2: Rendimiento SQL en Disponibilidad** | Sustituir la consulta por fila en `Equipo.disponible` por una anotación `Exists(OuterRef("pk"))` en `EquipoQuerySet`. | **Adoptada** | Elimina consultas `N+1`: listar todo el catálogo ejecuta siempre 2 consultas SQL constantes `O(1)`. |
| **Caso 3: Vistas y Renderizado de la API** | Reemplazar `@api_view` por `ModelViewSet` y habilitar la interfaz HTML `BrowsableAPIRenderer`. | **Descartada** | Se conservó `@api_view` + `JSONRenderer` puro para cumplir la ausencia de interfaz web y el bloqueo explícito de `DELETE` en préstamos. |

### 10.2 Análisis Crítico: Recomendaciones Adoptadas, Modificadas y Descartadas

1. **Recomendación Principal — Adoptada con Modificación (Integridad concurrente y rechazo explícito de manipulación):**
   * **Recomendación recibida:** En DRF, declarar `solicitante` o las fechas solo como `read_only=True` hace que cualquier dato enviado en el body sea ignorado silenciosamente en lugar de rechazarse. Asimismo, validar préstamos vigentes solo con `.exists()` en Python puede fallar ante solicitudes simultáneas. Se recomendó inspeccionar `self.initial_data` y añadir `models.UniqueConstraint(fields=["equipo"], condition=models.Q(fecha_devolucion__isnull=True), name="unique_prestamo_vigente_por_equipo")`.
   * **Modificación realizada:** Para evitar que una violación de `UniqueConstraint` en SQLite produjera un error `500` del servidor, adaptamos `listar_prestamos` en `prestamos/views.py` envolviendo la operación en `transaction.atomic()` con bloqueo `Equipo.objects.select_for_update()` y capturando `IntegrityError` para responder siempre `400 Bad Request` en JSON.
   * **Cómo se comprobó:** Se verificó la creación del índice parcial con `migrate`, y mediante `test_07`, `test_08` y `test_10` (`prestamos/tests.py`) y Postman (`4.2`, `4.4` y `4.7`) se comprobó que un segundo préstamo vigente devuelve `400`, que tras devolver el equipo sí se permiten nuevos préstamos conservando el historial, y que enviar `solicitante` o intentar cambiar `equipo` con `PATCH` se rechaza con `400` sin alterar `db.sqlite3`.

2. **Recomendación Secundaria — Adoptada (Optimización ORM sin consultas N+1):**
   * **Cómo se comprobó:** Mediante `self.assertNumQueries(2)` en `test_13`, confirmando que `GET /api/equipos/` con más de 15 equipos y préstamos activos ejecuta exactamente 2 consultas SQL constantes.

3. **Recomendación Evaluada — Descartada (`ModelViewSet` y `BrowsableAPIRenderer`):**
   * **Motivo y comprobación:** Las instrucciones establecen *"No se requiere una interfaz web ni templates"* e *"Intercambiar información en formato JSON"*. Mantener `@api_view` y `JSONRenderer` permitió controlar explícitamente cada método HTTP y comprobar en `test_10` y `test_14` que `DELETE /api/prestamos/<id>/` responda `405 Method Not Allowed` en JSON puro.

---

## 11. CONCLUSIONES Y PROYECCIONES FUTURAS

1. **Trazabilidad e Integridad Garantizada:** El uso combinado de `models.PROTECT`, baja lógica (`activo: false`), bloqueo de `DELETE` en préstamos (`405`) y `UniqueConstraint` parcial asegura que el laboratorio conserve intacto su historial sin préstamos vigentes duplicados.
2. **Seguridad JWT y Separación Efectiva de Roles:** La integración de `SimpleJWT` junto al atributo `is_staff` y la verificación de titularidad resguardan tanto la administración del catálogo como la privacidad de los préstamos de cada solicitante.
3. **Proyecciones Futuras:** Incorporación de fechas límite de devolución con alertas automáticas de atraso, lectura de códigos QR (`Equipo.codigo`) desde clientes móviles y filtros avanzados por rango de fechas.

---

## 12. ANEXO: PUNTOS DE ACCESO LOCALES Y CONTENIDO DEL PAQUETE DE ENTREGA

| Recurso / Endpoint | Ruta / Ubicación | Descripción Operacional |
| :--- | :--- | :--- |
| **🔑 Obtención de Token JWT** | `POST http://127.0.0.1:8000/api/token/` | Login JSON (`admin`/`admin`, `usuario1`/`usuario1`, `usuario2`/`usuario2`). |
| **🔄 Renovación de Token JWT** | `POST http://127.0.0.1:8000/api/token/refresh/` | Emisión de nuevo `access` token a partir de `refresh`. |
| **🗂️ API de Categorías** | `http://127.0.0.1:8000/api/categorias/` | CRUD de categorías con borrado protegido (`409`). |
| **💻 API de Equipos** | `http://127.0.0.1:8000/api/equipos/` | Catálogo con indicador `disponible` en tiempo real. |
| **📋 API de Préstamos** | `http://127.0.0.1:8000/api/prestamos/` | Registro y consulta de préstamos según permisos del usuario. |
| **✅ Acción de Devolución** | `POST http://127.0.0.1:8000/api/prestamos/<id>/devolver/` | Registro automático de `fecha_devolucion` y liberación del equipo. |
| **⚙️ Panel Django Admin** | `http://127.0.0.1:8000/admin/` | Gestión local de usuarios y perfiles (`admin` / `admin`). |
| **📮 Colección de Postman** | [`prestalab_api/postman/PrestaLab.postman_collection.json`](prestalab_api/postman/PrestaLab.postman_collection.json) | 33 solicitudes exportadas con captura automática de tokens. |
| **📄 Documento de Evidencias** | [`prestalab_api/docs/evidencias/Evidencias_Pruebas_PrestaLab.docx`](prestalab_api/docs/evidencias/Evidencias_Pruebas_PrestaLab.docx) | Informe de pruebas con respuestas JSON sanitizadas y 20 capturas PNG. |

---

<div align="center">

**PRESTALAB — API RESTFUL PARA EL PRÉSTAMO DE EQUIPOS (EVALUACIÓN 4)**  
*Desarrollado por Benjamín Antipa y Álvaro Obregon*  
*Ingeniería en Informática · Programación Back End — INACAP Sede La Serena — 2026*

</div>
