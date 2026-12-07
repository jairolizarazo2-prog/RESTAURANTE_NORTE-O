from usuarios.decorators import roles_permitidos
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction

from .models import Pago
from .forms import PagoForm
from ventas.models import Venta


def actualizar_estado_venta(venta_id):

    venta = Venta.objects.get(pk=venta_id)

    # No modificar las ventas anuladas
    if venta.estado == 'ANULADA':
        return

    pago_aprobado = Pago.objects.filter(
        venta_id=venta_id,
        estado='APROBADO'
    ).exists()

    if pago_aprobado:
        venta.estado = 'PAGADA'
    else:
        venta.estado = 'PENDIENTE'

    venta.save(update_fields=['estado'])


@login_required
@roles_permitidos('ADMINISTRADOR')
def lista_pagos(request):

    pagos = Pago.objects.select_related(
        'venta',
        'venta__pedido'
    ).all()

    return render(
        request,
        'pagos/lista.html',
        {'pagos': pagos}
    )


@login_required
@roles_permitidos('ADMINISTRADOR')
def crear_pago(request):

    if request.method == 'POST':
        form = PagoForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                pago = form.save()

                actualizar_estado_venta(pago.venta_id)

            messages.success(
                request,
                'Pago registrado correctamente.'
            )

            return redirect('pagos:lista')

    else:
        form = PagoForm()

    return render(
        request,
        'pagos/crear.html',
        {'form': form}
    )


@login_required
@roles_permitidos('ADMINISTRADOR')
def editar_pago(request, pk):

    pago = get_object_or_404(Pago, pk=pk)

    if request.method == 'POST':
        form = PagoForm(request.POST, instance=pago)

        if form.is_valid():

            with transaction.atomic():

                venta_anterior_id = pago.venta_id

                pago = form.save()

                actualizar_estado_venta(venta_anterior_id)

                if pago.venta_id != venta_anterior_id:
                    actualizar_estado_venta(pago.venta_id)

            messages.success(
                request,
                'Pago actualizado correctamente.'
            )

            return redirect('pagos:lista')

    else:
        form = PagoForm(instance=pago)

    return render(
        request,
        'pagos/editar.html',
        {
            'form': form,
            'pago': pago
        }
    )


@login_required
@roles_permitidos('ADMINISTRADOR')
def eliminar_pago(request, pk):

    pago = get_object_or_404(Pago, pk=pk)

    if request.method == 'POST':

        with transaction.atomic():

            pago.estado = 'RECHAZADO'
            pago.save(update_fields=['estado'])

            actualizar_estado_venta(pago.venta_id)

        messages.success(
            request,
            'Pago rechazado correctamente.'
        )

        return redirect('pagos:lista')

    return render(
        request,
        'pagos/eliminar.html',
        {'pago': pago}
    )

@login_required
@roles_permitidos('ADMINISTRADOR')
def panel_pagos(request):
    from django.db.models import Sum
    pagos = Pago.objects.select_related(
        'venta', 'venta__pedido', 'venta__pedido__cliente'
    ).all()

    contexto = {
        'pagos': pagos,
        'total_pagos': pagos.count(),
        'pendientes': pagos.filter(estado='PENDIENTE').count(),
        'aprobados': pagos.filter(estado='APROBADO').count(),
        'rechazados': pagos.filter(estado='RECHAZADO').count(),
        'total_recaudado': pagos.filter(estado='APROBADO').aggregate(
            total=Sum('valor')
        )['total'] or 0,
    }
    return render(request, 'pagos/panel.html', contexto)


@login_required
@roles_permitidos('ADMINISTRADOR')
def cambiar_estado_pago(request, pk, estado):
    from django.contrib.auth.decorators import user_passes_test

    if request.method != 'POST':
        return redirect('pagos:panel')

    if not hasattr(request.user, 'perfil') or request.user.perfil.rol != 'ADMINISTRADOR':
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied

    if estado not in ['APROBADO', 'RECHAZADO']:
        return redirect('pagos:panel')

    pago = get_object_or_404(Pago, pk=pk)

    with transaction.atomic():
        pago.estado = estado
        pago.save(update_fields=['estado'])
        actualizar_estado_venta(pago.venta_id)

    messages.success(request, f'Pago #{pago.id} actualizado: {estado}.')
    return redirect('pagos:panel')


@login_required
@roles_permitidos('CLIENTE')
def mis_pagos(request):
    if not hasattr(request.user, 'perfil') or request.user.perfil.rol != 'CLIENTE':
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied

    pagos = Pago.objects.filter(
        venta__pedido__cliente__usuario=request.user
    ).select_related('venta', 'venta__pedido').order_by('-fecha_pago')

    return render(request, 'pagos/mis_pagos.html', {'pagos': pagos})


@login_required
@roles_permitidos('CLIENTE')
def pagar_pedido_cliente(request, pedido_id):
    from django.core.exceptions import PermissionDenied
    from ventas.models import Venta
    from pedidos.models import Pedido

    if not hasattr(request.user, 'perfil') or request.user.perfil.rol != 'CLIENTE':
        raise PermissionDenied

    pedido = get_object_or_404(
        Pedido,
        pk=pedido_id,
        cliente__usuario=request.user,
        estado='ENTREGADO'
    )

    venta = get_object_or_404(Venta, pedido=pedido)

    if venta.estado != 'PENDIENTE':
        messages.error(request, 'Esta venta no tiene un saldo pendiente.')
        return redirect('pedidos:mis_pedidos')

    if request.method == 'POST':
        if Pago.objects.filter(venta=venta).exists():
            messages.error(request, 'Esta venta ya tiene un pago registrado.')
            return redirect('pagos:mis_pagos')

        metodo = request.POST.get('metodo_pago')
        referencia = request.POST.get('referencia', '').strip()
        observaciones = request.POST.get('observaciones', '')

        metodos = dict(Pago.METODOS_PAGO)

        if metodo not in metodos:
            messages.error(request, 'Selecciona un método de pago válido.')
        elif metodo in ['TRANSFERENCIA', 'NEQUI', 'DAVIPLATA'] and not referencia:
            messages.error(request, 'Debes ingresar la referencia del pago.')
        else:
            Pago.objects.create(
                venta=venta,
                metodo_pago=metodo,
                valor=venta.total,
                referencia=referencia,
                estado='PENDIENTE',
                observaciones=observaciones
            )
            messages.success(request, 'Solicitud de pago registrada. Está pendiente de verificación.')
            return redirect('pagos:mis_pagos')

    return render(request, 'pagos/pagar_pedido.html', {
        'pedido': pedido,
        'venta': venta,
        'metodos': Pago.METODOS_PAGO
    })
