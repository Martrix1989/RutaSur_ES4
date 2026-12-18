"""Modelos de datos para clientes, vehículos, servicios y órdenes de trabajo."""

from django.conf import settings
from django.db import models


# Create your models here.
class Cliente(models.Model):
    """Representa a una persona cliente del taller."""

    rut = models.CharField(max_length=12, unique=True)
    nombre = models.CharField(max_length=120)
    correo = models.EmailField(unique=True)
    telefono = models.CharField(max_length=25)
    # Vínculo opcional, administrado fuera de la API, para autorizar al cliente.
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name='cliente_taller')

    def __str__(self):
        """Identifica al cliente por su nombre."""
        return self.nombre


class CategoriaServicio(models.Model):
    """Categoría disponible para clasificar el trabajo de una orden."""

    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField()
    activa = models.BooleanField(default=True)

    def __str__(self):
        """Identifica la categoría por su nombre."""
        return self.nombre


class Vehiculo(models.Model):
    """Vehículo registrado y asociado a un cliente propietario."""

    patente = models.CharField(max_length=10, unique=True)
    marca = models.CharField(max_length=60)
    modelo = models.CharField(max_length=60)
    anio = models.IntegerField()
    propietario = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='vehiculos')

    def __str__(self):
        """Identifica el vehículo por su patente."""
        return self.patente


class OrdenTrabajo(models.Model):
    """Trabajo solicitado para un vehículo y una categoría de servicio."""

    class Estado(models.TextChoices):
        """Estados posibles durante la atención de una orden."""

        INGRESADA = 'INGRESADA', 'Ingresada'
        EN_REPARACION = 'EN_REPARACION', 'En reparación'
        FINALIZADA = 'FINALIZADA', 'Finalizada'

    folio = models.CharField(max_length=30, unique=True)
    vehiculo = models.ForeignKey(Vehiculo, on_delete=models.PROTECT, related_name='ordenes')
    categoria = models.ForeignKey(CategoriaServicio, on_delete=models.PROTECT, related_name='ordenes')
    diagnostico = models.TextField()
    costo_total = models.DecimalField(max_digits=12, decimal_places=2)
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.INGRESADA)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Identifica la orden por su folio."""
        return self.folio
