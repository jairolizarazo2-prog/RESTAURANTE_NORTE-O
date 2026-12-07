from django.contrib import messages
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404

from usuarios.decorators import roles_permitidos
from .models import Cliente
from .forms import ClienteForm


@roles_permitidos('ADMINISTRADOR', 'MESERO')
def listar_clientes(request):
    clientes = Cliente.objects.select_related('usuario').all().order_by('nombres')

    return render(request, 'clientes/lista.html', {
        'clientes': clientes
    })


@roles_permitidos('ADMINISTRADOR', 'MESERO')
def crear_cliente(request):

    if request.method == 'POST':
        form = ClienteForm(request.POST, request_user=request.user)

        if form.is_valid():
            try:
                with transaction.atomic():
                    cliente = form.save(commit=False)
                    usuario = None

                    crear_cuenta = form.cleaned_data.get('crear_cuenta', False)

                    if crear_cuenta:
                        usuario = User.objects.create_user(
                            username=form.cleaned_data['username'],
                            password=form.cleaned_data['password'],
                            first_name=cliente.nombres,
                            last_name=cliente.apellidos,
                            email=cliente.correo or ''
                        )

                        perfil = usuario.perfil
                        perfil.rol = form.cleaned_data['rol']
                        perfil.telefono = cliente.telefono
                        perfil.save()

                        cliente.usuario = usuario

                    cliente.save()

                mensaje = 'Cliente registrado correctamente.'

                if usuario:
                    mensaje += ' También se creó su cuenta de acceso.'

                messages.success(request, mensaje)
                return redirect('clientes:listar')

            except Exception:
                messages.error(
                    request,
                    'No fue posible registrar el cliente. Verifica los datos e inténtalo nuevamente.'
                )

    else:
        form = ClienteForm(request_user=request.user)

    return render(request, 'clientes/crear.html', {
        'form': form
    })


@roles_permitidos('ADMINISTRADOR', 'MESERO')
def detalle_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)

    return render(request, 'clientes/detalle.html', {
        'cliente': cliente
    })


@roles_permitidos('ADMINISTRADOR', 'MESERO')
def editar_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)

    if request.method == 'POST':
        form = ClienteForm(
            request.POST,
            instance=cliente,
            request_user=request.user
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado correctamente.')
            return redirect('clientes:listar')

    else:
        form = ClienteForm(
            instance=cliente,
            request_user=request.user
        )

    return render(request, 'clientes/editar.html', {
        'form': form,
        'cliente': cliente
    })


@roles_permitidos('ADMINISTRADOR')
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
