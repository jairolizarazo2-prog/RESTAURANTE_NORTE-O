from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Cliente
from .forms import ClienteForm


def listar_clientes(request):
    clientes = Cliente.objects.all().order_by('nombres')

    return render(request, 'clientes/lista.html', {
        'clientes': clientes
    })


def crear_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente registrado correctamente.')
            return redirect('clientes:listar')
    else:
        form = ClienteForm()

    return render(request, 'clientes/crear.html', {
        'form': form
    })


def detalle_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)

    return render(request, 'clientes/detalle.html', {
        'cliente': cliente
    })


def editar_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)

    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)

        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado correctamente.')
            return redirect('clientes:listar')
    else:
        form = ClienteForm(instance=cliente)

    return render(request, 'clientes/editar.html', {
        'form': form,
        'cliente': cliente
    })


def eliminar_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)

    if request.method == 'POST':
        cliente.estado = False
        cliente.save(update_fields=['estado'])

        messages.success(request, 'Cliente desactivado correctamente.')
        return redirect('clientes:listar')

    return render(request, 'clientes/eliminar.html', {
        'cliente': cliente
    })