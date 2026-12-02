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