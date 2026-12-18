"""ViewSets de la API y reglas de acceso a los recursos del taller."""

from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from rest_framework import viewsets, serializers
from .models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo
from .serializers import ClienteSerializer, CategoriaServicioSerializer, VehiculoSerializer, OrdenTrabajoSerializer
from .permissions import PermisoTaller, rol_usuario


# Create your views here.
class TallerViewSet(viewsets.ModelViewSet):
    """Comportamiento común de escritura y manejo de integridad."""

    permission_classes = [PermisoTaller]
    http_method_names = ['get', 'post', 'put', 'delete', 'head', 'options']

    def perform_create(self, serializer):
        """Guarda el recurso dentro de una transacción atómica."""
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError:
            raise serializers.ValidationError({'detail': 'Conflicto de integridad de datos.'})

    def perform_update(self, serializer):
        """Reutiliza el guardado transaccional para las actualizaciones."""
        self.perform_create(serializer)

    def perform_destroy(self, instance):
        """Elimina el recurso y convierte errores de integridad en validaciones."""
        try:
            with transaction.atomic():
                instance.delete()
        except ProtectedError:
            raise serializers.ValidationError({'detail': 'No se puede eliminar: existen órdenes asociadas.'})
        except IntegrityError:
            raise serializers.ValidationError({'detail': 'No se puede eliminar por integridad referencial.'})


class ClienteViewSet(TallerViewSet):
    """Expone clientes y limita su consulta al cliente autenticado."""

    serializer_class = ClienteSerializer
    queryset = Cliente.objects.all().order_by('id')

    def get_queryset(self):
        """Filtra los resultados cuando quien consulta tiene rol de cliente."""
        qs = super().get_queryset()
        if rol_usuario(self.request.user) == 'Cliente':
            qs = qs.filter(usuario=self.request.user)
        return qs


class CategoriaServicioViewSet(TallerViewSet):
    """Expone categorías y permite filtrar por su estado de actividad."""

    serializer_class = CategoriaServicioSerializer
    queryset = CategoriaServicio.objects.all().order_by('id')

    def get_queryset(self):
        """Aplica el alcance por rol y valida el filtro opcional `activa`."""
        qs = super().get_queryset()
        if rol_usuario(self.request.user) == 'Cliente':
            qs = qs.filter(activa=True)
        activa = self.request.query_params.get('activa')
        if activa is not None:
            if activa.lower() not in ('true', 'false'):
                raise serializers.ValidationError({'activa': 'Use true o false.'})
            qs = qs.filter(activa=activa.lower() == 'true')
        return qs


class VehiculoViewSet(TallerViewSet):
    """Expone vehículos y restringe los resultados de clientes a los propios."""

    serializer_class = VehiculoSerializer
    queryset = Vehiculo.objects.select_related('propietario').order_by('id')

    def get_queryset(self):
        """Filtra vehículos por propietario para las cuentas de cliente."""
        qs = super().get_queryset()
        if rol_usuario(self.request.user) == 'Cliente':
            qs = qs.filter(propietario__usuario=self.request.user)
        return qs


class OrdenTrabajoViewSet(TallerViewSet):
    """Expone órdenes de trabajo y las limita según el rol del usuario."""

    serializer_class = OrdenTrabajoSerializer
    queryset = OrdenTrabajo.objects.select_related('vehiculo', 'categoria').order_by('id')

    def get_queryset(self):
        """Filtra las órdenes asociadas al cliente autenticado."""
        qs = super().get_queryset()
        if rol_usuario(self.request.user) == 'Cliente':
            qs = qs.filter(vehiculo__propietario__usuario=self.request.user)
        return qs
