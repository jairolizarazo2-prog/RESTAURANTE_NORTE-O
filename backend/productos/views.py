from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Producto
from .forms import ProductoForm


def listar_productos(request):
    productos = Producto.objects.select_related(
        'categoria'
    ).all().order_by('nombre')

    return render(request, 'productos/lista.html', {
        'productos': productos
    })


def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            messages.success(request, 'Producto registrado correctamente.')
            return redirect('productos:listar')
    else:
        form = ProductoForm()

    return render(request, 'productos/crear.html', {
        'form': form
    })


def detalle_producto(request, id):
    producto = get_object_or_404(Producto, id=id)

    return render(request, 'productos/detalle.html', {
        'producto': producto
    })


def editar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)

    if request.method == 'POST':
        form = ProductoForm(
            request.POST,
            request.FILES,
            instance=producto
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado correctamente.')
            return redirect('productos:listar')
    else:
        form = ProductoForm(instance=producto)

    return render(request, 'productos/editar.html', {
        'form': form,
        'producto': producto
    })


def eliminar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)

    if request.method == 'POST':
        producto.estado = False
        producto.save(update_fields=['estado'])

        messages.success(request, 'Producto desactivado correctamente.')
        return redirect('productos:listar')

    return render(request, 'productos/eliminar.html', {
        'producto': producto
    })