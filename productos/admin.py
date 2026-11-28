from django.contrib import admin
from .models import Producto


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'codigo',
        'nombre',
        'categoria',
        'precio',
        'estado',
    )

    search_fields = (
        'codigo',
        'nombre',
    )

    list_filter = (
        'categoria',
        'estado',
    )
