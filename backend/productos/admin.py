from django.contrib import admin
from .models import Producto


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'nombre',
        'categoria',
        'precio',
        'estado',
        'fecha_creacion',
    )

    search_fields = ('nombre',)

    list_filter = ('categoria', 'estado')

    list_per_page = 20