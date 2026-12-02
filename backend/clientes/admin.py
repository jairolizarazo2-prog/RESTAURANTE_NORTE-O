from django.contrib import admin
from .models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'tipo_documento',
        'numero_documento',
        'nombres',
        'apellidos',
        'telefono',
        'correo',
        'estado',
        'fecha_registro',
    )

    search_fields = (
        'numero_documento',
        'nombres',
        'apellidos',
    )

    list_filter = (
        'tipo_documento',
        'estado',
    )

    list_per_page = 20