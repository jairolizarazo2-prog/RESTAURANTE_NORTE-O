from django.db import models
from django.contrib.auth.models import User


class PerfilUsuario(models.Model):

    ROLES = [
        ('ADMINISTRADOR', 'Administrador'),
        ('MESERO', 'Mesero'),
        ('COCINA', 'Cocina'),
        ('CLIENTE', 'Cliente'),
    ]

    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='perfil'
    )

    rol = models.CharField(
        max_length=20,
        choices=ROLES,
        default='MESERO'
    )

    telefono = models.CharField(
        max_length=20,
        blank=True
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f'{self.usuario.username} - {self.rol}'

    class Meta:
        db_table = 'perfiles_usuarios'
        verbose_name = 'Perfil de usuario'
        verbose_name_plural = 'Perfiles de usuarios'
