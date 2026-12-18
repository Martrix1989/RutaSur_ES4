"""Comando para cargar datos ficticios de demostración sin duplicarlos."""

from django.core.management.base import BaseCommand
from django.db import transaction
from taller.models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo

# Datos de ejemplo asociados por índices entre las listas.
CLIENTES = [
    ('12345678-5', 'Ana Torres', 'ana@example.com', '+56911111111'),
    ('11111111-1', 'Luis Soto', 'luis@example.com', '+56922222222'),
    ('22222222-2', 'Camila Rojas', 'camila@example.com', '+56933333333'),
]
CATEGORIAS = [
    ('Mantención Preventiva', 'Cambio de aceite, filtros y revisión general', True),
    ('Frenos', 'Revisión y reparación de frenos', True),
    ('Diagnóstico Electrónico', 'Servicio temporalmente no disponible', False),
]
VEHICULOS = [
    ('ABCD12', 'Toyota', 'Hilux', 2020, 0), ('EFGH34', 'Hyundai', 'Accent', 2018, 1),
    ('JKLM56', 'Ford', 'Ranger', 2022, 2), ('NPQR78', 'Kia', 'Rio', 2019, 0),
]
ORDENES = [
    ('OT-001', 0, 0, 'Revisión inicial del motor', '35000.00', 'INGRESADA'),
    ('OT-002', 1, 1, 'Cambio de pastillas en proceso', '65000.00', 'EN_REPARACION'),
    ('OT-003', 2, 0, 'Cambio de aceite y filtros realizado', '45000.00', 'FINALIZADA'),
    ('OT-004', 3, 1, 'Inspección de discos de freno', '25000.00', 'INGRESADA'),
    ('OT-005', 0, 1, 'Reparación de frenos en proceso', '80000.00', 'EN_REPARACION'),
    ('OT-006', 1, 0, 'Mantención completa y prueba realizada', '90000.00', 'FINALIZADA'),
]


class Command(BaseCommand):
    """Crea el conjunto inicial de registros de demostración."""

    help = 'Crea datos ficticios de demostración sin duplicarlos.'

    @transaction.atomic
    def handle(self, *args, **options):
        """Inserta los registros faltantes dentro de una transacción."""
        clientes = [Cliente.objects.get_or_create(rut=r, defaults={'nombre': n, 'correo': c, 'telefono': t})[0]
                    for r, n, c, t in CLIENTES]
        categorias = [CategoriaServicio.objects.get_or_create(nombre=n, defaults={'descripcion': d, 'activa': a})[0]
                      for n, d, a in CATEGORIAS]
        vehiculos = [Vehiculo.objects.get_or_create(patente=p, defaults={'marca': m, 'modelo': mo, 'anio': a, 'propietario': clientes[i]})[0]
                     for p, m, mo, a, i in VEHICULOS]
        for f, v, c, d, costo, e in ORDENES:
            OrdenTrabajo.objects.get_or_create(folio=f, defaults={'vehiculo': vehiculos[v], 'categoria': categorias[c], 'diagnostico': d, 'costo_total': costo, 'estado': e})
        self.stdout.write(self.style.SUCCESS('Datos listos: 3 clientes, 3 categorías, 4 vehículos y 6 órdenes de ejemplo.'))
