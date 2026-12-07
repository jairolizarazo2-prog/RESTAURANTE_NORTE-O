from django.db import models
from django.contrib.auth.models import User
from clientes.models import Cliente
from productos.models import Producto


class Pedido(models.Model):

    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('PREPARANDO', 'En preparaciÃ³n'),
        ('LISTO', 'Listo'),
        ('ENTREGADO', 'Entregado'),
        ('CANCELADO', 'Cancelado'),
    ]

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    usuario = models.ForeignKey(
        User,
        on_delete=models.PROTECT
    )

    fecha_pedido = models.DateTimeField(
        auto_now_add=True
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='PENDIENTE'
    )

    observaciones = models.TextField(
        blank=True
    )

    def __str__(self):
        return f'Pedido #{self.id}'

    @property
    def total(self):
        return sum(
            detalle.subtotal
            for detalle in self.detalles.all()
        )

    class Meta:
        db_table = 'pedidos'
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'
        ordering = ['-fecha_pedido']


class DetallePedido(models.Model):

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='detalles'
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    nombre_producto_historico = models.CharField(
        max_length=200,
        blank=True,
        default=''
    )

    cantidad = models.PositiveIntegerField(
        default=1
    )

    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario

    def __str__(self):
        nombre = self.nombre_producto_historico or (self.producto.nombre if self.producto else 'Producto eliminado')
        return f'{nombre} - {self.cantidad}'

    class Meta:
        db_table = 'detalles_pedido'
        verbose_name = 'Detalle de pedido'
        verbose_name_plural = 'Detalles de pedidos'
