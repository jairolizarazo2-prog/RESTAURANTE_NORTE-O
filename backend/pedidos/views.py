from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Pedido, DetallePedido
from cocina.models import Preparacion
from .forms import PedidoForm, DetallePedidoFormSet


@login_required
def lista_pedidos(request):

    pedidos = Pedido.objects.select_related(
        'cliente', 'usuario'
    ).prefetch_related(
        'detalles__producto'
    ).order_by('-fecha_pedido')

    return render(request, 'pedidos/lista.html', {
        'pedidos': pedidos
    })

@login_required
def crear_pedido(request):

    if request.method == 'POST':

        form = PedidoForm(request.POST)

        if form.is_valid():

            pedido = form.save(commit=False)
            pedido.usuario = request.user

            formset = DetallePedidoFormSet(
                request.POST,
                instance=pedido
            )

            if formset.is_valid() and formset.has_changed():

                pedido.save()

                detalles = formset.save(commit=False)

                for detalle in detalles:
                    detalle.precio_unitario = detalle.producto.precio
                    detalle.save()

                for detalle in formset.deleted_objects:
                    detalle.delete()

                # Crear preparacion automaticamente en Cocina
                Preparacion.objects.get_or_create(
                    pedido=pedido,
                    defaults={
                        'estado': 'PENDIENTE',
                        'observaciones': pedido.observaciones
                    }
                )

                messages.success(
                    request,
                    'Pedido registrado correctamente.'
                )

                return redirect('pedidos:lista')

            elif not formset.has_changed():

                messages.error(
                    request,
                    'Debes agregar al menos un producto.'
                )

        else:
            formset = DetallePedidoFormSet(request.POST)

    else:
        form = PedidoForm()
        formset = DetallePedidoFormSet()

    return render(request, 'pedidos/crear.html', {
        'form': form,
        'formset': formset
    })



@login_required
def detalle_pedido(request, pk):

    pedido = get_object_or_404(
        Pedido.objects.select_related(
            'cliente', 'usuario'
        ).prefetch_related(
            'detalles__producto'
        ),
        pk=pk
    )

    return render(request, 'pedidos/detalle.html', {
        'pedido': pedido
    })


@login_required
def editar_pedido(request, pk):

    pedido = get_object_or_404(Pedido, pk=pk)

    if pedido.estado in ['ENTREGADO', 'CANCELADO']:
        messages.error(
            request,
            'No se pueden modificar pedidos entregados o cancelados.'
        )
        return redirect('pedidos:lista')

    if request.method == 'POST':

        form = PedidoForm(request.POST, instance=pedido)

        formset = DetallePedidoFormSet(
            request.POST,
            instance=pedido
        )

        if form.is_valid() and formset.is_valid():

            pedido = form.save()
            detalles = formset.save(commit=False)

            for detalle in detalles:

                if not detalle.producto_id:
                    continue

                if detalle.pk is None or detalle.producto_id:
                    detalle.precio_unitario = detalle.producto.precio

                detalle.save()

            for detalle in formset.deleted_objects:
                detalle.delete()

            messages.success(
                request,
                'Pedido actualizado correctamente.'
            )

            return redirect('pedidos:lista')

    else:

        form = PedidoForm(instance=pedido)
        formset = DetallePedidoFormSet(instance=pedido)

    return render(request, 'pedidos/editar.html', {
        'form': form,
        'formset': formset,
        'pedido': pedido
    })


@login_required
def cancelar_pedido(request, pk):

    pedido = get_object_or_404(Pedido, pk=pk)

    if request.method == 'POST':

        if pedido.estado != 'ENTREGADO':
            pedido.estado = 'CANCELADO'
            pedido.save()

            messages.success(
                request,
                'Pedido cancelado correctamente.'
            )
        else:
            messages.error(
                request,
                'No se puede cancelar un pedido entregado.'
            )

        return redirect('pedidos:lista')

    return render(request, 'pedidos/eliminar.html', {
        'pedido': pedido
    })


@login_required
def cambiar_estado(request, pk):

    pedido = get_object_or_404(Pedido, pk=pk)

    if request.method == 'POST':

        nuevo_estado = request.POST.get('estado')

        estados_validos = dict(Pedido.ESTADOS)

        if nuevo_estado in estados_validos:

            if pedido.estado not in ['ENTREGADO', 'CANCELADO']:
                pedido.estado = nuevo_estado
                pedido.save()

                messages.success(
                    request,
                    'Estado del pedido actualizado.'
                )

        return redirect('pedidos:lista')

    return redirect('pedidos:detalle', pk=pk)
