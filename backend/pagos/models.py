from django.db import models
from ventas.models import Venta


class Pago(models.Model):

    METODOS_PAGO = [
        ('EFECTIVO', 'Efectivo'),
        ('TRANSFERENCIA', 'Transferencia'),
        ('TARJETA', 'Tarjeta'),
        ('NEQUI', 'Nequi'),
        ('DAVIPLATA', 'Daviplata'),
    ]

    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('APROBADO', 'Aprobado'),
        ('RECHAZADO', 'Rechazado'),
    ]

    venta = models.OneToOneField(
        Venta,
        on_delete=models.PROTECT,
        related_name='pago'
    )

    metodo_pago = models.CharField(
        max_length=20,
        choices=METODOS_PAGO
    )

    valor = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    referencia = models.CharField(
        max_length=100,
        blank=True
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='PENDIENTE'
    )

    fecha_pago = models.DateTimeField(
        auto_now_add=True
    )

    observaciones = models.TextField(
        blank=True
    )

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        if self.estado == 'APROBADO' and self.valor == self.venta.total:
            Venta.objects.filter(pk=self.venta_id).update(
                estado='PAGADA'
            )
        elif self.estado != 'APROBADO':
            Venta.objects.filter(
                pk=self.venta_id,
                estado='PAGADA'
            ).update(estado='PENDIENTE')

    def __str__(self):
        return f'Pago #{self.id} - {self.metodo_pago}'

    class Meta:
        db_table = 'pagos'
        verbose_name = 'Pago'
        verbose_name_plural = 'Pagos'
        ordering = ['-fecha_pago']
