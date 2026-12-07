from usuarios.decorators import roles_permitidos
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction

from .models import Receta
from .forms import RecetaForm, IngredienteRecetaFormSet


@login_required
@roles_permitidos('ADMINISTRADOR')
def lista_recetas(request):
    recetas = Receta.objects.select_related(
        'producto'
    ).prefetch_related(
        'ingredientes__insumo'
    ).order_by('producto__nombre')

    return render(request, 'norteno_menu_recetas/lista.html', {
        'recetas': recetas
    })


@login_required
@transaction.atomic
@roles_permitidos('ADMINISTRADOR')
def crear_receta(request):
    if request.method == 'POST':
        form = RecetaForm(request.POST)
        formset = IngredienteRecetaFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            receta = form.save()
            formset.instance = receta
            formset.save()

            messages.success(request, 'Receta registrada correctamente.')
            return redirect('recetas:lista')
    else:
        form = RecetaForm()
        formset = IngredienteRecetaFormSet()

    return render(request, 'norteno_menu_recetas/formulario.html', {
        'form': form,
        'formset': formset,
        'titulo': 'Registrar receta'
    })


@login_required
@transaction.atomic
@roles_permitidos('ADMINISTRADOR')
def editar_receta(request, pk):
    receta = get_object_or_404(Receta, pk=pk)

    if request.method == 'POST':
        form = RecetaForm(request.POST, instance=receta)
        formset = IngredienteRecetaFormSet(request.POST, instance=receta)

        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()

            messages.success(request, 'Receta actualizada correctamente.')
            return redirect('recetas:lista')
    else:
        form = RecetaForm(instance=receta)
        formset = IngredienteRecetaFormSet(instance=receta)

    return render(request, 'norteno_menu_recetas/formulario.html', {
        'form': form,
        'formset': formset,
        'receta': receta,
        'titulo': 'Editar receta'
    })


@login_required
@roles_permitidos('ADMINISTRADOR')
def eliminar_receta(request, pk):
    receta = get_object_or_404(Receta, pk=pk)

    if request.method == 'POST':
        receta.delete()
        messages.success(request, 'Receta eliminada correctamente.')
        return redirect('recetas:lista')

    return render(request, 'norteno_menu_recetas/eliminar.html', {
        'receta': receta
    })
