from django.contrib import admin
from .models import Pedido, DetallePedido


class DetallePedidoInline(admin.TabularInline):

    model = DetallePedido
    extra = 1


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'cliente',
        'usuario',
        'fecha_pedido',
        'estado',
        'mostrar_total',
    )

    search_fields = (
        'cliente__nombres',
        'cliente__apellidos',
    )

    list_filter = (
        'estado',
        'fecha_pedido',
    )

    inlines = [DetallePedidoInline]

    @admin.display(description='Total')
    def mostrar_total(self, obj):
        return obj.total