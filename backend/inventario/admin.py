from django.contrib import admin
from .models import Inventario, MovimientoInventario


@admin.register(Inventario)
class InventarioAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'nombre',
        'unidad_medida',
        'cantidad',
        'stock_minimo',
        'stock_bajo',
        'estado',
    )

    search_fields = ('nombre',)

    list_filter = ('estado',)

    list_editable = ('estado',)


@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'producto',
        'tipo',
        'cantidad',
        'fecha',
    )

    list_filter = ('tipo', 'fecha')