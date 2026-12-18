from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name='Cliente', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('rut', models.CharField(max_length=12, unique=True)),
            ('nombre', models.CharField(max_length=120)),
            ('correo', models.EmailField(max_length=254, unique=True)),
            ('telefono', models.CharField(max_length=25)),
            ('usuario', models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='cliente_taller', to=settings.AUTH_USER_MODEL)),
        ]),
        migrations.CreateModel(name='CategoriaServicio', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('nombre', models.CharField(max_length=100, unique=True)),
            ('descripcion', models.TextField()),
            ('activa', models.BooleanField(default=True)),
        ]),
        migrations.CreateModel(name='Vehiculo', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('patente', models.CharField(max_length=10, unique=True)),
            ('marca', models.CharField(max_length=60)),
            ('modelo', models.CharField(max_length=60)),
            ('anio', models.IntegerField()),
            ('propietario', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='vehiculos', to='taller.cliente')),
        ]),
        migrations.CreateModel(name='OrdenTrabajo', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('folio', models.CharField(max_length=30, unique=True)),
            ('diagnostico', models.TextField()),
            ('costo_total', models.DecimalField(decimal_places=2, max_digits=12)),
            ('estado', models.CharField(choices=[('INGRESADA','Ingresada'),('EN_REPARACION','En reparación'),('FINALIZADA','Finalizada')], default='INGRESADA', max_length=15)),
            ('fecha_creacion', models.DateTimeField(auto_now_add=True)),
            ('categoria', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='ordenes', to='taller.categoriaservicio')),
            ('vehiculo', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='ordenes', to='taller.vehiculo')),
        ]),
    ]
