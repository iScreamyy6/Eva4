# Guía Rápida de Uso en Postman — PrestaLab

## 1. Importación

1. Abra **Postman**.
2. Haga clic en **Import** (esquina superior izquierda).
3. Seleccione el archivo `PrestaLab.postman_collection.json` ubicado en esta misma carpeta (`postman/`).

---

## 2. Obtención automática de tokens JWT

Abra la carpeta **`01. Autenticación JWT y Seguridad`** y ejecute con **Send**:

| Solicitud | Usuario | Contraseña | Variable donde se guarda el token |
|---|---|---|---|
| `1.1 Login Administrador` | `admin` | `admin` | `{{admin_access_token}}` y `{{admin_refresh_token}}` |
| `1.2 Login Usuario de Prueba 1` | `usuario1` | `usuario1` | `{{user1_access_token}}` y `{{user1_refresh_token}}` |
| `1.3 Login Usuario de Prueba 2` | `usuario2` | `usuario2` | `{{user2_access_token}}` |

> **Seguridad:** El archivo JSON exportado no almacena ningún token vigente; los scripts de la pestaña *Tests* los asignan dinámicamente en su sesión local de Postman al iniciar sesión.

---

## 3. Ejecución completa (Collection Runner)

Con el servidor encendido (`python manage.py runserver`) y los datos iniciales limpios (`python manage.py cargar_datos_prueba --reiniciar`), puede hacer clic derecho sobre la colección **PrestaLab - Evaluación 4 (API RESTful Completa)** -> **Run collection** para comprobar las **33 solicitudes** de extremo a extremo.
