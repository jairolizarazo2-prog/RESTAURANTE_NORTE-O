from django.contrib import admin
from .models import Pago


@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'venta',
        'metodo_pago',
        'valor',
        'estado',
        'fecha_pago',
    )

    search_fields = (
        'referencia',
        'venta__id',
    )

    list_filter = (
        'metodo_pago',
        'estado',
        'fecha_pago',
    )

    readonly_fields = (
        'fecha_pago',
    )