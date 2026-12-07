from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q
from productos.models import Producto
from categorias.models import Categoria


def inicio(request):
    condiciones_venta = Q(
        detallepedido__pedido__estado='ENTREGADO',
        detallepedido__pedido__venta__estado='PAGADA'
    )

    productos_mas_vendidos = Producto.objects.filter(
        estado=True
    ).annotate(
        total_vendido=Sum(
            'detallepedido__cantidad',
            filter=condiciones_venta
        )
    ).filter(
        total_vendido__gt=0
    ).order_by('-total_vendido')[:6]

    categorias = Categoria.objects.filter(
        estado=True
    ).order_by('id')

    categorias_destacadas = []

    for categoria in categorias:
        producto = Producto.objects.filter(
            categoria=categoria,
            estado=True
        ).annotate(
            total_vendido=Sum(
                'detallepedido__cantidad',
                filter=condiciones_venta
            )
        ).order_by('-total_vendido', 'nombre').first()

        categorias_destacadas.append({
            'categoria': categoria,
            'producto': producto,
        })

    return render(request, 'inicio.html', {
        'productos_mas_vendidos': productos_mas_vendidos,
        'categorias_destacadas': categorias_destacadas,
    })


@login_required
def panel_administrativo(request):
    from django.core.exceptions import PermissionDenied
    from django.db.models import Sum, F
    from pedidos.models import Pedido
    from productos.models import Producto
    from clientes.models import Cliente
    from inventario.models import Inventario
    from ventas.models import Venta
    from pagos.models import Pago
    from django.utils import timezone

    if not hasattr(request.user, 'perfil') or request.user.perfil.rol != 'ADMINISTRADOR':
        raise PermissionDenied

    hoy = timezone.localdate()

    contexto = {
        'total_productos': Producto.objects.count(),
        'total_clientes': Cliente.objects.count(),
        'total_pedidos': Pedido.objects.count(),
        'pedidos_pendientes': Pedido.objects.filter(estado='PENDIENTE').count(),
        'pedidos_preparando': Pedido.objects.filter(estado='PREPARANDO').count(),
        'pedidos_entregados': Pedido.objects.filter(estado='ENTREGADO').count(),
        'total_insumos': Inventario.objects.count(),
        'stock_bajo': Inventario.objects.filter(
            cantidad__lte=F('stock_minimo')
        ).count(),
        'ventas_pagadas': Venta.objects.filter(estado='PAGADA').count(),
        'ingresos': Venta.objects.filter(
            estado='PAGADA'
        ).aggregate(total=Sum('total'))['total'] or 0,
        'pagos_pendientes': Pago.objects.filter(estado='PENDIENTE').count(),
        'pedidos_recientes': Pedido.objects.select_related(
            'cliente', 'usuario'
        ).order_by('-fecha_pedido')[:8],
        'fecha_actual': hoy,
    }

    return render(request, 'panel_administrativo.html', contexto)
