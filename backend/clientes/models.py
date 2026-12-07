from django.contrib.auth.models import User
from django.db import models


class Cliente(models.Model):

    TIPO_DOCUMENTO = [
        ('CC', 'Cédula de ciudadanía'),
        ('CE', 'Cédula de extranjería'),
        ('NIT', 'NIT'),
        ('PAS', 'Pasaporte'),
    ]

    tipo_documento = models.CharField(
        max_length=3,
        choices=TIPO_DOCUMENTO,
        default='CC'
    )

    numero_documento = models.CharField(
        max_length=20,
        unique=True
    )

    nombres = models.CharField(
        max_length=100
    )

    apellidos = models.CharField(
        max_length=100
    )

    telefono = models.CharField(
        max_length=20
    )

    correo = models.EmailField(
        blank=True
    )

    direccion = models.CharField(
        max_length=200,
        blank=True
    )

    estado = models.BooleanField(
        default=True
    )

    fecha_registro = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f'{self.nombres} {self.apellidos}'

    class Meta:
        db_table = 'clientes'
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['nombres']

    usuario = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cliente'
    )
