from django.contrib import admin
from .models import Venta


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'pedido',
        'subtotal',
        'descuento',
        'total',
        'estado',
        'fecha_venta',
    )

    search_fields = (
        'id',
        'pedido__id',
    )

    list_filter = (
        'estado',
        'fecha_venta',
    )

    readonly_fields = (
        'fecha_venta',
    )