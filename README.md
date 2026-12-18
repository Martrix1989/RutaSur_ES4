# RutaSur ES4 — API de gestión de taller

API REST para administrar clientes, categorías de servicio, vehículos y órdenes de trabajo. El proyecto está desarrollado con Python, Django, Django REST Framework y MySQL.

## Requisitos

- Python 3
- MySQL Server
- PowerShell en Windows (para los comandos de esta guía)

## Instalación y configuración

1. Abre una terminal en la carpeta del proyecto e instala las dependencias:

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. Crea la base de datos en MySQL:

   ```sql
   CREATE DATABASE IF NOT EXISTS rutasur_db
   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

3. Revisa la conexión a MySQL en [`rutaSurAPI/settings.py`](./rutaSurAPI/settings.py). El nombre de la base de datos, el usuario, la contraseña, el host y el puerto se configuran directamente ahí; no se requieren variables de entorno ni un archivo `.env`. Ajusta esos valores a tu instalación local antes de continuar.

4. Comprueba el proyecto y aplica las migraciones:

   ```powershell
   python manage.py check
   python manage.py makemigrations 
   python manage.py migrate
   ```

La `SECRET_KEY` y las credenciales se encuentran directamente en `settings.py` para este entorno de desarrollo. No uses esos valores en producción ni publiques credenciales reales.

## Datos y cuentas de demostración

Los siguientes comandos son opcionales. Cargan datos ficticios y crean usuarios de prueba:

```powershell
python manage.py precargar
python manage.py crear_usuarios
```

`precargar` agrega 3 clientes, 3 categorías, 4 vehículos y 6 órdenes de ejemplo sin duplicar registros existentes. `crear_usuarios` solicita contraseñas de al menos 10 caracteres y crea tres cuentas, asignándoles sus roles. No hay contraseñas de demostración predeterminadas.

| Usuario | Rol | Permisos principales |
|---|---|---|
| `admin_demo` | Administrador | Lectura, creación, actualización y eliminación de todos los recursos |
| `tecnico_demo` | Técnico | Lectura de recursos y creación/actualización de órdenes |
| `cliente_demo` | Cliente | Lectura limitada a sus propios datos y a categorías activas |

El usuario `cliente_demo` queda vinculado al primer cliente de los datos de ejemplo. Las cuentas creadas no son superusuarios. Para crear una cuenta de administración de Django, usa `python manage.py createsuperuser`; el panel está disponible en `/admin/`.

## Iniciar la API

```powershell
python manage.py runserver
```

La API local queda disponible en `http://127.0.0.1:8000/api/`. Esa ruta muestra el índice de recursos después de autenticarte. El panel administrativo de Django está en `http://127.0.0.1:8000/admin/`.

Los endpoints requieren autenticación. La API admite Basic Auth y autenticación por sesión; para probar con Postman, selecciona **Authorization → Basic Auth** e ingresa una cuenta creada con `crear_usuarios`. Basic Auth debe usarse solo en desarrollo local o detrás de HTTPS. No expongas el servidor de desarrollo a Internet.

## Autenticar solicitudes con Thunder Client

Si todavía no creaste las cuentas de prueba, ejecuta estos comandos desde la carpeta del proyecto:

```powershell
python manage.py precargar
python manage.py crear_usuarios
```

`crear_usuarios` solicita una contraseña de al menos 10 caracteres para cada cuenta. No hay contraseñas predeterminadas; utiliza la contraseña que ingresaste.

En Thunder Client, dentro de VS Code:

1. Crea una solicitud **GET** a `http://127.0.0.1:8000/api/`.
2. Abre la pestaña **Auth** y selecciona **Basic**.
3. Ingresa el usuario, por ejemplo `admin_demo`, y la contraseña que definiste.
4. Presiona **Send**. La respuesta debe mostrar los enlaces a los recursos de la API.

Sin credenciales válidas, la API responde `401 Unauthorized`.

## Endpoints

| Recurso | Colección | Detalle |
|---|---|---|
| Clientes | `GET/POST /api/clientes/` | `GET/PUT/DELETE /api/clientes/{id}/` |
| Categorías | `GET/POST /api/categorias/` | `GET/PUT/DELETE /api/categorias/{id}/` |
| Vehículos | `GET/POST /api/vehiculos/` | `GET/PUT/DELETE /api/vehiculos/{id}/` |
| Órdenes | `GET/POST /api/ordenes/` | `GET/PUT/DELETE /api/ordenes/{id}/` |

Los métodos disponibles dependen del rol. Los técnicos no pueden eliminar registros; solo pueden crear y actualizar órdenes. Los clientes solo tienen acceso de lectura, y sus consultas se filtran por los datos asociados a su cuenta. Las actualizaciones usan `PUT` con el contenido completo del recurso; `PATCH` no está habilitado. Las solicitudes y respuestas de la API usan JSON.

El endpoint de categorías admite el filtro `activa=true` o `activa=false`, por ejemplo: `GET /api/categorias/?activa=false`. Las cuentas de cliente solo pueden consultar categorías activas.

## Modelos y validaciones

- **Cliente:** RUT con guion y dígito verificador, correo único y datos de contacto. El vínculo entre cliente y usuario es opcional y se administra fuera de la API.
- **Categoría de servicio:** nombre único, descripción y estado activo/inactivo.
- **Vehículo:** patente alfanumérica única de 6 a 10 caracteres, marca, modelo, año entre 1960 y 2027 y cliente propietario.
- **Orden de trabajo:** folio único, vehículo, categoría activa, diagnóstico, costo positivo, estado y fecha de creación. Los estados permitidos son `INGRESADA`, `EN_REPARACION` y `FINALIZADA`. Para finalizar una orden, el diagnóstico debe tener al menos 15 caracteres.

Las respuestas de vehículos y órdenes incluyen también el nombre del propietario, la patente del vehículo o el nombre de la categoría, según corresponda. No se puede eliminar un vehículo o una categoría que tenga órdenes asociadas.

## Probar con Postman y ejecutar pruebas

Importa [`postman/RutaSur.postman_collection.json`](./postman/RutaSur.postman_collection.json) en Postman. Configura las variables `base_url`, `admin_password`, `tecnico_password` y `cliente_password` con la dirección local y las contraseñas que definiste al crear las cuentas. Ejecuta las solicitudes sobre una base de datos de prueba con los datos preparados.

Para ejecutar las pruebas automatizadas:

```powershell
python manage.py test
```

Las pruebas usan la base de datos de pruebas de Django; el usuario de MySQL debe tener permisos para crearla y eliminarla.

## Datos SQL y respaldos
Para generar un respaldo real, usa MySQL Workbench (**Server → Data Export**) y guarda estructura y datos en un archivo local. Los respaldos pueden contener datos personales y hashes de contraseñas: mantenlos privados y no los publiques.

## Estructura principal

```text
manage.py
rutaSurAPI/                 Configuración y URLs de Django
taller/                     Modelos, API, permisos, pruebas y comandos de gestión
postman/                    Colección de solicitudes para Postman
rutaSurDB.sql               Datos SQL 
requirements.txt            Dependencias de Python
```
