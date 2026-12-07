from django.db import models
from categorias.models import Categoria
from .storage import FrontendImageStorage


class Producto(models.Model):

    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True, null=True)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='productos'
    )
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    imagen = models.ImageField(
        upload_to='',
        storage=FrontendImageStorage(),
        blank=True,
        null=True
    )
    estado = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    @property
    def imagen_frontend(self):
        if not self.imagen:
            return ''
        return f'/static/img/productos/{self.imagen.name.split('/')[-1]}'
    class Meta:
        db_table = 'productos'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre




