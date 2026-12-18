from django.contrib import admin

# Register your models here.

from .models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo

admin.site.register(Cliente)
admin.site.register(CategoriaServicio)
admin.site.register(Vehiculo)
admin.site.register(OrdenTrabajo)
