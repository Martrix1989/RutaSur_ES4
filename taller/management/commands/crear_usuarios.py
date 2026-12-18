"""Comando para crear usuarios de demostración con contraseñas interactivas."""

from getpass import getpass
from django.contrib.auth.models import User, Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from taller.models import Cliente


class Command(BaseCommand):
    """Crea las cuentas de prueba y les asigna sus roles."""

    help = 'Crea tres cuentas de prueba con contraseñas ingresadas por el operador.'

    def handle(self, *args, **options):
        """Solicita las contraseñas y guarda usuarios y roles en una transacción."""
        cliente = Cliente.objects.filter(rut='12345678-5').first()
        if not cliente:
            raise CommandError('Ejecute primero python manage.py precargar.')
        cuentas = [('admin_demo', 'Administrador'), ('tecnico_demo', 'Tecnico'), ('cliente_demo', 'Cliente')]
        claves = {}
        for username, rol in cuentas:
            clave = getpass(f'Contraseña para {username} (mínimo 10 caracteres): ')
            if len(clave) < 10:
                raise CommandError('La contraseña debe tener al menos 10 caracteres.')
            claves[username] = clave
        with transaction.atomic():
            for username, rol in cuentas:
                grupo, _ = Group.objects.get_or_create(name=rol)
                user, _ = User.objects.get_or_create(username=username)
                user.set_password(claves[username])
                user.is_active = True
                user.is_staff = rol == 'Administrador'
                user.is_superuser = False
                user.save()
                user.groups.set([grupo])
                if rol == 'Cliente':
                    cliente.usuario = user
                    cliente.save(update_fields=['usuario'])
        self.stdout.write(self.style.SUCCESS('Usuarios y roles configurados. No se guardaron contraseñas en archivos.'))
