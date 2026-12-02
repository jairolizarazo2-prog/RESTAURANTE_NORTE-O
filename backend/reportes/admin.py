from django.contrib import admin
from .models import Reporte


@admin.register(Reporte)
class ReporteAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'nombre',
        'tipo',
        'generado_por',
        'fecha_generacion',
    )

    search_fields = (
        'nombre',
        'generado_por__username',
    )

    list_filter = (
        'tipo',
        'fecha_generacion',
    )

    readonly_fields = (
        'fecha_generacion',
    )