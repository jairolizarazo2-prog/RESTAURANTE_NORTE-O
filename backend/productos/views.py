from usuarios.decorators import roles_permitidos
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Producto
from .forms import ProductoForm


@roles_permitidos('ADMINISTRADOR', 'MESERO')
def listar_productos(request):
    productos = Producto.objects.select_related(
        'categoria'
    ).all().order_by('nombre')

    return render(request, 'productos/lista.html', {
        'productos': productos
    })


@roles_permitidos('ADMINISTRADOR')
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


@roles_permitidos('ADMINISTRADOR', 'MESERO')
def detalle_producto(request, id):
    producto = get_object_or_404(Producto, id=id)

    return render(request, 'productos/detalle.html', {
        'producto': producto
    })


@roles_permitidos('ADMINISTRADOR')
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


@roles_permitidos('ADMINISTRADOR')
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

def catalogo_publico(request):
    productos = Producto.objects.filter(
        estado=True
    ).select_related('categoria').order_by('nombre')

    return render(request, 'productos/catalogo.html', {
        'productos': productos
    })

def productos_por_categoria(request, categoria_id):
    from categorias.models import Categoria

    categoria = get_object_or_404(Categoria, id=categoria_id)

    productos = Producto.objects.filter(
        categoria=categoria,
        estado=True
    ).order_by('nombre')

    return render(request, 'productos/por_categoria.html', {
        'categoria': categoria,
        'productos': productos
    })
