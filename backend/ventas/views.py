from usuarios.decorators import roles_permitidos
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Venta
from .forms import VentaForm


@login_required
@roles_permitidos('ADMINISTRADOR', 'MESERO')
def lista_ventas(request):
    ventas = Venta.objects.select_related(
        'pedido',
        'pedido__cliente'
    ).all()

    return render(
        request,
        'ventas/lista.html',
        {'ventas': ventas}
    )


@login_required
@roles_permitidos('ADMINISTRADOR')
def crear_venta(request):
    if request.method == 'POST':
        form = VentaForm(request.POST)

        if form.is_valid():
            venta = form.save(commit=False)

            venta.subtotal = venta.pedido.total
            descuento = form.cleaned_data['descuento']

            if descuento < 0 or descuento > venta.subtotal:
                form.add_error(
                    'descuento',
                    'El descuento no puede ser negativo ni superar el subtotal.'
                )
            else:
                venta.total = venta.subtotal - descuento
                venta.save()

                messages.success(
                    request,
                    'Venta registrada correctamente.'
                )

                return redirect('ventas:lista')

    else:
        form = VentaForm()

    pedidos_data = [
        {
            'id': pedido.id,
            'total': float(pedido.total),
            'cliente': str(pedido.cliente) if pedido.cliente else 'Cliente no registrado'
        }
        for pedido in form.fields['pedido'].queryset.select_related('cliente')
    ]

    return render(
        request,
        'ventas/crear.html',
        {
            'form': form,
            'pedidos_data': pedidos_data
        }
    )


@login_required
@roles_permitidos('ADMINISTRADOR')
def editar_venta(request, pk):
    venta = get_object_or_404(Venta, pk=pk)

    if request.method == 'POST':
        form = VentaForm(request.POST, instance=venta)

        if form.is_valid():
            venta = form.save(commit=False)

            venta.subtotal = venta.pedido.total
            descuento = form.cleaned_data['descuento']

            if descuento < 0 or descuento > venta.subtotal:
                form.add_error(
                    'descuento',
                    'El descuento no puede ser negativo ni superar el subtotal.'
                )
            else:
                venta.total = venta.subtotal - descuento
                venta.save()

                messages.success(
                    request,
                    'Venta actualizada correctamente.'
                )

                return redirect('ventas:lista')

    else:
        form = VentaForm(instance=venta)

    return render(
        request,
        'ventas/editar.html',
        {
            'form': form,
            'venta': venta
        }
    )


@login_required
@roles_permitidos('ADMINISTRADOR')
def eliminar_venta(request, pk):
    venta = get_object_or_404(Venta, pk=pk)

    if request.method == 'POST':
        venta.estado = 'ANULADA'
        venta.save(update_fields=['estado'])

        messages.success(
            request,
            'Venta anulada correctamente.'
        )

        return redirect('ventas:lista')

    return render(
        request,
        'ventas/eliminar.html',
        {'venta': venta}
    )
