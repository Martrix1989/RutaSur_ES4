"""Pruebas de autenticación, permisos y endpoints de la API del taller."""

from base64 import b64encode
from django.contrib.auth.models import Group, User
from django.core.management import call_command
from rest_framework.test import APITestCase

from .models import CategoriaServicio, Cliente, OrdenTrabajo, Vehiculo


# Create your tests here.
class TallerTests(APITestCase):
    """Verifica el comportamiento de la API para los distintos recursos."""

    @classmethod
    def setUpTestData(cls):
        """Carga los datos iniciales y crea usuarios para cada rol."""
        call_command("precargar", verbosity=0)

        usuarios_y_roles = [
            ("admin", "Administrador"),
            ("tecnico", "Tecnico"),
            ("cliente", "Cliente"),
            ("otro", "SinRol"),
        ]
        for nombre_usuario, nombre_rol in usuarios_y_roles:
            usuario = User.objects.create_user(
                username=nombre_usuario,
                password="Prueba-local-2026!",
            )
            grupo, _ = Group.objects.get_or_create(name=nombre_rol)
            usuario.groups.add(grupo)

            # Vincula el usuario de prueba al cliente precargado.
            if nombre_usuario == "cliente":
                Cliente.objects.filter(rut="12345678-5").update(usuario=usuario)

    # ------------------------------------------------------------------
    # Helpers de autenticación y operaciones CRUD
    # ------------------------------------------------------------------
    def login(self, username="admin"):
        """Configura credenciales Basic para las peticiones de prueba."""
        credenciales = b64encode(f'{username}:Prueba-local-2026!'.encode()).decode()
        self.client.credentials(HTTP_AUTHORIZATION='Basic ' + credenciales)

    def actualizar(self, recurso, pk, cambios):
        """Envía los campos completos del recurso mediante PUT."""
        url = f'/api/{recurso}/{pk}/'
        datos = dict(self.client.get(url).data)
        datos.update(cambios)
        return self.client.put(url, datos, format='json')

    def crud_crear(self, recurso, datos):
        """Prueba crear, listar, consultar y actualizar un recurso."""
        url = f"/api/{recurso}/"
        respuesta = self.client.post(url, datos, format="json")
        self.assertEqual(respuesta.status_code, 201, respuesta.data)
        pk = respuesta.data["id"]

        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.get(f"{url}{pk}/").status_code, 200)
        self.assertEqual(
            self.client.put(f"{url}{pk}/", datos, format="json").status_code,
            200,
        )
        return pk

    # ------------------------------------------------------------------
    # Pruebas de autenticación y permisos por rol
    # ------------------------------------------------------------------
    def test_autenticacion_y_roles(self):
        """Comprueba el acceso a endpoints según la autenticación y el rol."""
        self.assertEqual(self.client.get("/api/").status_code, 401)

        self.assertEqual(self.client.get("/api/ordenes/").status_code, 401)

        self.login()
        respuesta = self.client.get("/api/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            set(respuesta.data),
            {"clientes", "categorias", "vehiculos", "ordenes"},
        )
        self.assertEqual(self.client.get('/api/ordenes/').status_code, 200)

        self.login("tecnico")
        self.assertEqual(self.client.get("/api/ordenes/").status_code, 200)
        self.assertEqual(self.client.delete("/api/ordenes/1/").status_code, 403)

        self.login("otro")
        self.assertEqual(self.client.get("/api/clientes/").status_code, 403)

        self.login("cliente")
        self.assertEqual(len(self.client.get("/api/clientes/").data), 1)
        self.assertEqual(len(self.client.get("/api/vehiculos/").data), 2)
        self.assertEqual(len(self.client.get("/api/ordenes/").data), 3)

        vehiculo_ajeno = Vehiculo.objects.get(patente="EFGH34")
        self.assertEqual(
            self.client.get(f"/api/vehiculos/{vehiculo_ajeno.pk}/").status_code,
            404,
        )
        self.assertEqual(
            self.client.post("/api/ordenes/", {}, format="json").status_code,
            403,
        )

    # ------------------------------------------------------------------
    # Pruebas de operaciones CRUD
    # ------------------------------------------------------------------
    def test_crud(self):
        """Comprueba las operaciones CRUD de clientes, categorías y órdenes."""
        self.login()
        ids = []
        casos = [
            (
                "clientes",
                {
                    "rut": "9876543-3",
                    "nombre": "Prueba",
                    "correo": "prueba@example.com",
                    "telefono": "123",
                },
            ),
            (
                "categorias",
                {
                    "nombre": "Prueba",
                    "descripcion": "Prueba",
                    "activa": True,
                },
            ),
        ]
        for recurso, datos in casos:
            ids.append(self.crud_crear(recurso, datos))

        cliente_id, categoria_id = ids
        vehiculo_id = self.crud_crear(
            "vehiculos",
            {
                "patente": "zzzz99",
                "marca": "Kia",
                "modelo": "Rio",
                "anio": 2020,
                "propietario": cliente_id,
            },
        )
        orden_id = self.crud_crear(
            "ordenes",
            {
                "folio": "OT-TEST",
                "vehiculo": vehiculo_id,
                "categoria": categoria_id,
                "diagnostico": "Diagnóstico válido de prueba",
                "costo_total": "100.00",
                "estado": "INGRESADA",
            },
        )

        self.assertEqual(
            self.client.get(f"/api/vehiculos/{vehiculo_id}/").data["patente"],
            "ZZZZ99",
        )
        self.assertEqual(
            self.client.get(f"/api/ordenes/{orden_id}/").data["nombre_categoria"],
            "Prueba",
        )

        # Elimina en orden inverso para respetar las relaciones entre recursos.
        recursos = [
            ("ordenes", orden_id),
            ("vehiculos", vehiculo_id),
            ("categorias", categoria_id),
            ("clientes", cliente_id),
        ]
        for recurso, pk in recursos:
            self.assertEqual(
                self.client.delete(f"/api/{recurso}/{pk}/").status_code,
                204,
            )
            self.assertEqual(
                self.client.get(f"/api/{recurso}/{pk}/").status_code,
                404,
            )

    # ------------------------------------------------------------------
    # Pruebas de validaciones e integridad de datos
    # ------------------------------------------------------------------
    def test_validaciones(self):
        """Comprueba que los datos inválidos sean rechazados por la API."""
        self.login()
        cliente = Cliente.objects.first()
        vehiculo = Vehiculo.objects.first()
        orden = OrdenTrabajo.objects.first()
        categoria_inactiva = CategoriaServicio.objects.get(activa=False)

        casos = [
            (
                "clientes",
                cliente.pk,
                [
                    {"rut": "123456785"},
                    {"rut": "12 345678-5"},
                    {"rut": "11.111.111-1"},
                    {"correo": "mal"},
                    {"correo": "luis@example.com"},
                ],
            ),
            (
                "vehiculos",
                vehiculo.pk,
                [
                    {"anio": 1959},
                    {"anio": 2028},
                    {"patente": "ABC12"},
                    {"patente": "12345678901"},
                    {"patente": "AB-CD1"},
                    {"patente": "efgh34"},
                    {"propietario": 999999},
                ],
            ),
            (
                "ordenes",
                orden.pk,
                [
                    {"costo_total": 0},
                    {"costo_total": -1},
                    {"categoria": categoria_inactiva.pk},
                    {"estado": "FINALIZADA", "diagnostico": "Corto"},
                    {"estado": "NO_EXISTE"},
                    {"folio": "OT-002"},
                    {"vehiculo": 999999},
                ],
            ),
        ]

        for recurso, pk, datos_invalidos in casos:
            for datos in datos_invalidos:
                with self.subTest(datos=datos):
                    respuesta = self.actualizar(recurso, pk, datos)
                    self.assertEqual(respuesta.status_code, 400, respuesta.data)
                    self.assertIn("application/json", respuesta["Content-Type"])

        self.assertEqual(
            self.actualizar("ordenes", orden.pk, {"diagnostico": "Corto"}).status_code,
            200,
        )
        self.assertEqual(
            self.actualizar("ordenes", orden.pk, {"estado": "FINALIZADA"}).status_code,
            400,
        )

        orden_finalizada = OrdenTrabajo.objects.filter(
            estado="FINALIZADA"
        ).first()
        self.assertEqual(
            self.actualizar("ordenes", orden_finalizada.pk, {"diagnostico": "Corto"}).status_code,
            400,
        )

    def test_integridad_json_y_filtro(self):
        """Comprueba restricciones de borrado, respuestas y filtros."""
        self.login()

        recursos_protegidos = [
            ("clientes", Cliente.objects.first()),
            ("vehiculos", Vehiculo.objects.first()),
            ("categorias", CategoriaServicio.objects.filter(activa=True).first()),
        ]
        for recurso, objeto in recursos_protegidos:
            self.assertEqual(
                self.client.delete(f"/api/{recurso}/{objeto.pk}/").status_code,
                400,
            )
            self.assertEqual(
                self.client.get(f"/api/{recurso}/999999/").status_code,
                404,
            )

        self.assertEqual(
            len(self.client.get("/api/categorias/?activa=false").data),
            1,
        )

        # La API solo acepta JSON para solicitudes y respuestas.
        respuesta = self.client.post(
            "/api/clientes/",
            "nombre=texto",
            content_type="application/x-www-form-urlencoded",
        )
        self.assertEqual(respuesta.status_code, 415)

        respuesta = self.client.get(
            "/api/clientes/",
            HTTP_ACCEPT="text/html",
        )
        self.assertEqual(respuesta.status_code, 406)
