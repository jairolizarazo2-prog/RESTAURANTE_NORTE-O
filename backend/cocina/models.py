from django.db import models
from pedidos.models import Pedido


class Preparacion(models.Model):

    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('PREPARANDO', 'Preparando'),
        ('LISTO', 'Listo'),
        ('ENTREGADO', 'Entregado'),
    ]

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='preparaciones'
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='PENDIENTE'
    )

    observaciones = models.TextField(
        blank=True
    )

    fecha_inicio = models.DateTimeField(
        null=True,
        blank=True
    )

    fecha_finalizacion = models.DateTimeField(
        null=True,
        blank=True
    )

    inventario_descontado = models.BooleanField(default=False)

    def __str__(self):
        return f'PreparaciÃ³n del pedido #{self.pedido.id}'

    class Meta:
        db_table = 'preparaciones'
        verbose_name = 'PreparaciÃ³n'
        verbose_name_plural = 'Preparaciones'

