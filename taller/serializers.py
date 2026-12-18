"""Serializadores y validaciones de los recursos expuestos por la API."""

import re
from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from .models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo


class ClienteSerializer(serializers.ModelSerializer):
    """Convierte clientes a JSON y valida su RUT."""

    rut = serializers.CharField(max_length=12, trim_whitespace=False)

    class Meta:
        model = Cliente
        fields = ['id', 'rut', 'nombre', 'correo', 'telefono']

    def validate_rut(self, value):
        """Normaliza el RUT y rechaza formatos inválidos o duplicados."""
        # Acepta puntos opcionales, exige guion y no acepta espacios.
        if not re.fullmatch(r'(?:[0-9]{1,8}|[0-9]{1,2}\.[0-9]{3}\.[0-9]{3})-[0-9kK]', value):
            raise serializers.ValidationError('RUT inválido: use guion y dígito verificador, sin espacios.')
        rut = value.replace('.', '').upper()
        UniqueValidator(queryset=Cliente.objects.all(), message='El RUT ya existe.')(rut, self.fields['rut'])
        return rut


class CategoriaServicioSerializer(serializers.ModelSerializer):
    """Serializa la información de las categorías de servicio."""

    class Meta:
        model = CategoriaServicio
        fields = ['id', 'nombre', 'descripcion', 'activa']


class VehiculoSerializer(serializers.ModelSerializer):
    """Convierte vehículos a JSON y valida sus datos identificadores."""

    patente = serializers.CharField(max_length=10, trim_whitespace=False)
    nombre_propietario = serializers.CharField(source='propietario.nombre', read_only=True)

    class Meta:
        model = Vehiculo
        fields = ['id', 'patente', 'marca', 'modelo', 'anio', 'propietario', 'nombre_propietario']

    def validate_patente(self, value):
        """Normaliza la patente y rechaza formatos inválidos o duplicados."""
        if not re.fullmatch(r'[A-Za-z0-9]{6,10}', value):
            raise serializers.ValidationError('La patente debe tener entre 6 y 10 caracteres alfanuméricos.')
        patente = value.upper()
        UniqueValidator(queryset=Vehiculo.objects.all(), message='La patente ya existe.')(patente, self.fields['patente'])
        return patente

    def validate_anio(self, value):
        """Limita el año del vehículo al rango admitido por el sistema."""
        if not 1960 <= value <= 2027:
            raise serializers.ValidationError('El año debe estar entre 1960 y 2027.')
        return value


class OrdenTrabajoSerializer(serializers.ModelSerializer):
    """Serializa órdenes y valida sus reglas de negocio."""

    patente_vehiculo = serializers.CharField(source='vehiculo.patente', read_only=True)
    nombre_categoria = serializers.CharField(source='categoria.nombre', read_only=True)

    class Meta:
        model = OrdenTrabajo
        fields = ['id', 'folio', 'vehiculo', 'patente_vehiculo', 'categoria', 'nombre_categoria',
                  'diagnostico', 'costo_total', 'estado', 'fecha_creacion']
        read_only_fields = ['fecha_creacion']

    def validate_costo_total(self, value):
        """Exige que el costo de la orden sea mayor que cero."""
        if value <= 0:
            raise serializers.ValidationError('El costo total debe ser mayor a 0.')
        return value

    def validate(self, attrs):
        """Valida la categoría y el diagnóstico, en creaciones y actualizaciones."""
        # Recupera valores existentes cuando un campo tiene valor predeterminado.
        def valor(campo, defecto=None):
            return attrs.get(campo, getattr(self.instance, campo, defecto))

        categoria = valor('categoria')
        if categoria is not None and not categoria.activa:
            raise serializers.ValidationError({'categoria': 'No se permite usar una categoría inactiva.'})
        if valor('estado', OrdenTrabajo.Estado.INGRESADA) == OrdenTrabajo.Estado.FINALIZADA:
            if len(valor('diagnostico', '').strip()) < 15:
                raise serializers.ValidationError({'diagnostico': 'Para finalizar se necesitan al menos 15 caracteres.'})
        return attrs
