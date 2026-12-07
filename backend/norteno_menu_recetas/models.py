from django.db import models
from productos.models import Producto
from inventario.models import Inventario


class Receta(models.Model):

    producto = models.OneToOneField(
        Producto,
        on_delete=models.PROTECT,
        related_name='receta'
    )

    instrucciones = models.TextField(
        blank=True,
        verbose_name='Instrucciones de preparación'
    )

    activa = models.BooleanField(default=True)

    fecha_creacion = models.DateTimeField(auto_now_add=True)

    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'recetas'
        verbose_name = 'Receta'
        verbose_name_plural = 'Recetas'
        ordering = ['producto__nombre']

    def __str__(self):
        return f'Receta de {self.producto.nombre}'


class IngredienteReceta(models.Model):

    receta = models.ForeignKey(
        Receta,
        on_delete=models.CASCADE,
        related_name='ingredientes'
    )

    insumo = models.ForeignKey(
        Inventario,
        on_delete=models.PROTECT,
        related_name='recetas'
    )

    cantidad = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        verbose_name='Cantidad por porcion'
    )

    class Meta:
        db_table = 'ingredientes_receta'
        verbose_name = 'Ingrediente de receta'
        verbose_name_plural = 'Ingredientes de recetas'
        ordering = ['insumo__nombre']

        constraints = [
            models.UniqueConstraint(
                fields=['receta', 'insumo'],
                name='ingrediente_unico_por_receta'
            ),
            models.CheckConstraint(
                condition=models.Q(cantidad__gt=0),
                name='cantidad_ingrediente_mayor_cero'
            ),
        ]

    def __str__(self):
        return f'{self.insumo.nombre} - {self.cantidad}'
