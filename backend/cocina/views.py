from usuarios.decorators import roles_permitidos
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.db import transaction
from ventas.models import Venta
from django.contrib import messages
from decimal import Decimal

from .models import Preparacion
from pedidos.models import Pedido
from inventario.models import Inventario, MovimientoInventario
from norteno_menu_recetas.models import Receta


@roles_permitidos('ADMINISTRADOR', 'COCINA')
def panel_cocina(request):

    preparaciones = Preparacion.objects.select_related(
        'pedido',
        'pedido__cliente',
        'pedido__usuario'
    ).prefetch_related(
        'pedido__detalles__producto'
    ).exclude(
        estado='ENTREGADO'
    ).order_by('id')

    pendientes = Preparacion.objects.filter(
        estado='PENDIENTE'
    ).count()

    preparando = Preparacion.objects.filter(
        estado='PREPARANDO'
    ).count()

    listos = Preparacion.objects.filter(
        estado='LISTO'
    ).count()

    return render(request, 'cocina/panel.html', {
        'preparaciones': preparaciones,
        'pendientes': pendientes,
        'preparando': preparando,
        'listos': listos,
    })


@transaction.atomic
@roles_permitidos('ADMINISTRADOR', 'COCINA')
def iniciar_preparacion(request, pk):

    if request.method == 'POST':

        preparacion = get_object_or_404(
            Preparacion.objects.select_for_update(),
            pk=pk
        )

        if preparacion.estado != 'PENDIENTE':
            return redirect('panel_cocina')

        if preparacion.inventario_descontado:
            messages.error(
                request,
                'El inventario de este pedido ya fue descontado.'
            )
            return redirect('panel_cocina')

        detalles = list(
            preparacion.pedido.detalles.select_related(
                'producto'
            ).all()
        )

        if not detalles:
            messages.error(
                request,
                'El pedido no tiene productos registrados.'
            )
            return redirect('panel_cocina')

        producto_ids = set()

        for detalle in detalles:
            if not detalle.producto_id:
                messages.error(
                    request,
                    'Hay un producto eliminado en el pedido. No se puede descontar inventario.'
                )
                return redirect('panel_cocina')

            producto_ids.add(detalle.producto_id)

        recetas = Receta.objects.filter(
            producto_id__in=producto_ids,
            activa=True
        ).prefetch_related(
            'ingredientes__insumo'
        )

        recetas_por_producto = {
            receta.producto_id: receta
            for receta in recetas
        }

        consumo = {}

        for detalle in detalles:

            receta = recetas_por_producto.get(detalle.producto_id)

            if receta is None:
                messages.error(
                    request,
                    f'El producto {detalle.producto.nombre} no tiene una receta activa.'
                )
                return redirect('panel_cocina')

            ingredientes = list(receta.ingredientes.all())

            if not ingredientes:
                messages.error(
                    request,
                    f'La receta de {detalle.producto.nombre} no tiene ingredientes.'
                )
                return redirect('panel_cocina')

            for ingrediente in ingredientes:

                insumo_id = ingrediente.insumo_id

                cantidad_necesaria = (
                    ingrediente.cantidad * detalle.cantidad
                )

                if insumo_id not in consumo:
                    consumo[insumo_id] = {
                        'cantidad': Decimal('0'),
                        'nombre': ingrediente.insumo.nombre,
                    }

                consumo[insumo_id]['cantidad'] += cantidad_necesaria

        inventarios = Inventario.objects.select_for_update().filter(
            pk__in=consumo.keys()
        ).order_by('pk')

        inventarios_por_id = {
            insumo.pk: insumo
            for insumo in inventarios
        }

        # Verificar todos los ingredientes antes de descontar.
        for insumo_id, datos in consumo.items():

            insumo = inventarios_por_id.get(insumo_id)

            if insumo is None or not insumo.estado:
                messages.error(
                    request,
                    f'El ingrediente {datos["nombre"]} no está disponible.'
                )
                return redirect('panel_cocina')

            if insumo.cantidad < datos['cantidad']:
                messages.error(
                    request,
                    f'Stock insuficiente de {insumo.nombre}. '
                    f'Disponible: {insumo.cantidad}. '
                    f'Necesario: {datos["cantidad"]}.'
                )
                return redirect('panel_cocina')

        # Descontar y registrar los movimientos.
        for insumo_id, datos in consumo.items():

            insumo = inventarios_por_id[insumo_id]

            insumo.cantidad -= datos['cantidad']

            insumo.save(update_fields=[
                'cantidad',
                'fecha_actualizacion'
            ])

            MovimientoInventario.objects.create(
                producto=insumo,
                tipo='SALIDA',
                cantidad=datos['cantidad'],
                observacion=(
                    f'Consumo automático por preparación del pedido '
                    f'#{preparacion.pedido_id}'
                )
            )

        preparacion.inventario_descontado = True
        preparacion.estado = 'PREPARANDO'
        preparacion.fecha_inicio = timezone.now()
        preparacion.save()

        preparacion.pedido.estado = 'PREPARANDO'
        preparacion.pedido.save(update_fields=['estado'])

        messages.success(
            request,
            'Preparación iniciada. Ingredientes descontados correctamente.'
        )

    return redirect('panel_cocina')


@transaction.atomic
@roles_permitidos('ADMINISTRADOR', 'COCINA')
def marcar_listo(request, pk):

    if request.method == 'POST':

        preparacion = get_object_or_404(
            Preparacion,
            pk=pk
        )

        if preparacion.estado == 'PREPARANDO':

            preparacion.estado = 'LISTO'
            preparacion.fecha_finalizacion = timezone.now()
            preparacion.save()

            preparacion.pedido.estado = 'LISTO'
            preparacion.pedido.save(update_fields=['estado'])

    return redirect('panel_cocina')


@transaction.atomic
@roles_permitidos('ADMINISTRADOR', 'COCINA')
def marcar_entregado(request, pk):

    if request.method == 'POST':

        preparacion = get_object_or_404(
            Preparacion,
            pk=pk
        )

        if preparacion.estado == 'LISTO':

            preparacion.estado = 'ENTREGADO'
            preparacion.save()

            preparacion.pedido.estado = 'ENTREGADO'
            preparacion.pedido.save(update_fields=['estado'])
            Venta.objects.get_or_create(pedido=preparacion.pedido)

    return redirect('panel_cocina')


@roles_permitidos('ADMINISTRADOR', 'COCINA')
def historial_cocina(request):

    historial = Preparacion.objects.select_related(
        'pedido',
        'pedido__cliente',
        'pedido__usuario'
    ).prefetch_related(
        'pedido__detalles__producto'
    ).filter(
        estado='ENTREGADO'
    ).order_by('-fecha_finalizacion', '-id')

    return render(request, 'cocina/historial.html', {
        'historial': historial
    })
