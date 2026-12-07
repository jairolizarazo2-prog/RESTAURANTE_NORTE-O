from usuarios.decorators import roles_permitidos
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction, models

from .models import Inventario, MovimientoInventario
from .forms import InventarioForm, MovimientoInventarioForm


@login_required
@roles_permitidos('ADMINISTRADOR')
def lista_inventario(request):

    inventarios = Inventario.objects.all()

    alertas = Inventario.objects.filter(
        estado=True,
        cantidad__lte=models.F('stock_minimo')
    )

    return render(request, 'inventario/lista.html', {
        'inventarios': inventarios,
        'alertas': alertas,
        'total_alertas': alertas.count(),
    })


@login_required
@roles_permitidos('ADMINISTRADOR')
def crear_inventario(request):

    if request.method == 'POST':
        form = InventarioForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Insumo registrado correctamente.')
            return redirect('inventario:lista')
    else:
        form = InventarioForm()

    return render(request, 'inventario/crear.html', {
        'form': form
    })


@login_required
@roles_permitidos('ADMINISTRADOR')
def editar_inventario(request, pk):

    inventario = get_object_or_404(Inventario, pk=pk)

    if request.method == 'POST':
        form = InventarioForm(request.POST, instance=inventario)

        if form.is_valid():
            form.save()
            messages.success(request, 'Insumo actualizado correctamente.')
            return redirect('inventario:lista')
    else:
        form = InventarioForm(instance=inventario)

    return render(request, 'inventario/editar.html', {
        'form': form,
        'inventario': inventario
    })


@login_required
@roles_permitidos('ADMINISTRADOR')
def eliminar_inventario(request, pk):

    inventario = get_object_or_404(Inventario, pk=pk)

    if request.method == 'POST':
        inventario.estado = False
        inventario.save()

        messages.success(request, 'Insumo desactivado correctamente.')
        return redirect('inventario:lista')

    return render(request, 'inventario/eliminar.html', {
        'inventario': inventario
    })


@login_required
@roles_permitidos('ADMINISTRADOR')
def lista_movimientos(request):

    movimientos = MovimientoInventario.objects.select_related(
        'producto'
    ).all()

    return render(request, 'inventario/movimientos.html', {
        'movimientos': movimientos
    })


@login_required
@transaction.atomic
@roles_permitidos('ADMINISTRADOR')
def crear_movimiento(request):

    if request.method == 'POST':

        form = MovimientoInventarioForm(request.POST)

        if form.is_valid():

            movimiento = form.save(commit=False)

            producto = Inventario.objects.select_for_update().get(
                pk=movimiento.producto.pk
            )

            if not producto.estado:
                messages.error(request, 'El insumo está inactivo.')

            elif movimiento.tipo == 'SALIDA' and movimiento.cantidad > producto.cantidad:
                messages.error(request, 'No hay existencias suficientes.')

            else:

                if movimiento.tipo == 'ENTRADA':
                    producto.cantidad += movimiento.cantidad

                elif movimiento.tipo == 'SALIDA':
                    producto.cantidad -= movimiento.cantidad

                producto.save()

                movimiento.producto = producto
                movimiento.save()

                messages.success(
                    request,
                    'Movimiento registrado y existencias actualizadas.'
                )

                return redirect('inventario:movimientos')

    else:
        form = MovimientoInventarioForm()

    return render(request, 'inventario/crear_movimiento.html', {
        'form': form
    })
