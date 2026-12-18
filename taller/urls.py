"""Registro de endpoints CRUD mediante un router de Django REST Framework."""

from rest_framework.routers import DefaultRouter
from .views import ClienteViewSet, CategoriaServicioViewSet, VehiculoViewSet, OrdenTrabajoViewSet

# El router genera un índice y las rutas de colección y detalle de cada recurso.
router = DefaultRouter()
router.register('clientes', ClienteViewSet, basename='clientes')
router.register('categorias', CategoriaServicioViewSet, basename='categorias')
router.register('vehiculos', VehiculoViewSet, basename='vehiculos')
router.register('ordenes', OrdenTrabajoViewSet, basename='ordenes')
urlpatterns = router.urls
