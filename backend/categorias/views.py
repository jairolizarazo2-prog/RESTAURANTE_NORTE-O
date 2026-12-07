from usuarios.decorators import roles_permitidos
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .models import Categoria
from .forms import CategoriaForm


# ==================================
# LISTAR CATEGORIAS
# ==================================

@roles_permitidos('ADMINISTRADOR', 'MESERO')
def listar_categorias(request):

    categorias = Categoria.objects.all().order_by('nombre')

    return render(request, 'categorias/lista.html', {
        'categorias': categorias
    })


# ==================================
# CREAR CATEGORIA
# ==================================

@roles_permitidos('ADMINISTRADOR')
def crear_categoria(request):

    if request.method == 'POST':

        form = CategoriaForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Categoría registrada correctamente.'
            )

            return redirect('categorias:listar')

    else:
        form = CategoriaForm()

    return render(request, 'categorias/crear.html', {
        'form': form
    })


# ==================================
# VER DETALLES
# ==================================

@roles_permitidos('ADMINISTRADOR', 'MESERO')
def detalle_categoria(request, id):

    categoria = get_object_or_404(Categoria, id=id)

    return render(request, 'categorias/detalle.html', {
        'categoria': categoria
    })


# ==================================
# EDITAR CATEGORIA
# ==================================

@roles_permitidos('ADMINISTRADOR')
def editar_categoria(request, id):

    categoria = get_object_or_404(Categoria, id=id)

    if request.method == 'POST':

        form = CategoriaForm(
            request.POST,
            instance=categoria
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Categoría actualizada correctamente.'
            )

            return redirect('categorias:listar')

    else:
        form = CategoriaForm(instance=categoria)

    return render(request, 'categorias/editar.html', {
        'form': form,
        'categoria': categoria
    })


# ==================================
# ELIMINAR (DESACTIVAR) CATEGORIA
# ==================================

@roles_permitidos('ADMINISTRADOR')
def eliminar_categoria(request, id):

    categoria = get_object_or_404(Categoria, id=id)

    if request.method == 'POST':

        categoria.estado = False
        categoria.save(update_fields=['estado'])

        messages.success(
            request,
            'Categoría desactivada correctamente.'
        )

        return redirect('categorias:listar')

    return render(request, 'categorias/eliminar.html', {
        'categoria': categoria
    })