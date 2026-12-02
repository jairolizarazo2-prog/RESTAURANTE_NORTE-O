from django.contrib import admin
from .models import Preparacion


@admin.register(Preparacion)
class PreparacionAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'pedido',
        'estado',
        'fecha_inicio',
        'fecha_finalizacion',
    )

    list_filter = (
        'estado',
    )