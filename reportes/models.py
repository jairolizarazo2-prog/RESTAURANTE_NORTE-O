from django.db import models
from django.contrib.auth.models import User


class Reporte(models.Model):

    TIPOS_REPORTE = [
        ('VENTAS', 'Ventas'),
        ('PEDIDOS', 'Pedidos'),
        ('PRODUCTOS', 'Productos'),
        ('INVENTARIO', 'Inventario'),
        ('PAGOS', 'Pagos'),
    ]

    nombre = models.CharField(
        max_length=100
    )

    tipo = models.CharField(
        max_length=20,
        choices=TIPOS_REPORTE
    )

    descripcion = models.TextField(
        blank=True
    )

    generado_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT
    )

    fecha_generacion = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.nombre

    class Meta:
        db_table = 'reportes'
        verbose_name = 'Reporte'
        verbose_name_plural = 'Reportes'
        ordering = ['-fecha_generacion']