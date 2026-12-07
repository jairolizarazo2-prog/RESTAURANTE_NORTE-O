from usuarios.decorators import roles_permitidos
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Pedido, DetallePedido
from cocina.models import Preparacion
from norteno_menu_recetas.models import Receta
from .forms import PedidoForm, DetallePedidoFormSet


@login_required
@roles_permitidos('ADMINISTRADOR', 'MESERO')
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
@roles_permitidos('ADMINISTRADOR', 'MESERO')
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
                    detalle.nombre_producto_historico = detalle.producto.nombre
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
@roles_permitidos('ADMINISTRADOR', 'MESERO')
def detalle_pedido(request, pk):

    pedido = get_object_or_404(
        Pedido.objects.select_related(
            'cliente', 'usuario'
        ),
        pk=pk
    )

    detalles = list(
        pedido.detalles.select_related('producto').all()
    )

    recetas = Receta.objects.filter(
        activa=True
    ).prefetch_related(
        'ingredientes__insumo'
    )

    recetas_por_producto = {
        receta.producto_id: receta
        for receta in recetas
    }

    for detalle in detalles:

        detalle.receta = recetas_por_producto.get(
            detalle.producto_id
        )

        if detalle.receta:
            for ingrediente in detalle.receta.ingredientes.all():
                ingrediente.total_consumo = (
                    ingrediente.cantidad * detalle.cantidad
                )

    return render(request, 'pedidos/detalle.html', {
        'pedido': pedido,
        'detalles': detalles
    })

@login_required
@roles_permitidos('ADMINISTRADOR', 'MESERO')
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

                if detalle.pk is None:
                    detalle.precio_unitario = detalle.producto.precio
                    detalle.nombre_producto_historico = detalle.producto.nombre
                else:
                    detalle_anterior = DetallePedido.objects.get(pk=detalle.pk)

                    if detalle_anterior.producto_id != detalle.producto_id:
                        detalle.precio_unitario = detalle.producto.precio
                        detalle.nombre_producto_historico = detalle.producto.nombre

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
@roles_permitidos('ADMINISTRADOR', 'MESERO')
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
@roles_permitidos('ADMINISTRADOR', 'MESERO')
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

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from productos.models import Producto
from clientes.models import Cliente
from pedidos.models import Pedido, DetallePedido
from cocina.models import Preparacion


def verificar_cliente(request):
    if not hasattr(request.user, 'perfil') or request.user.perfil.rol != 'CLIENTE':
        raise PermissionDenied
    if not hasattr(request.user, 'cliente'):
        raise PermissionDenied


@login_required
@roles_permitidos('CLIENTE')
def menu_cliente(request):
    verificar_cliente(request)
    productos = Producto.objects.filter(estado=True).select_related('categoria').order_by('nombre')
    carrito = request.session.get('carrito', {})
    return render(request, 'pedidos/menu_cliente.html', {
        'productos': productos,
        'carrito_total': sum(int(v) for v in carrito.values())
    })


@login_required
@roles_permitidos('CLIENTE')
def agregar_carrito(request, producto_id):
    verificar_cliente(request)
    if request.method != 'POST':
        return redirect('pedidos:menu_cliente')

    producto = get_object_or_404(Producto, pk=producto_id, estado=True)
    carrito = request.session.get('carrito', {})
    clave = str(producto.id)
    carrito[clave] = int(carrito.get(clave, 0)) + 1
    request.session['carrito'] = carrito
    messages.success(request, f'{producto.nombre} agregado al carrito.')
    return redirect('pedidos:menu_cliente')


@login_required
@roles_permitidos('CLIENTE')
def ver_carrito(request):
    verificar_cliente(request)
    carrito = request.session.get('carrito', {})
    productos = Producto.objects.filter(id__in=carrito.keys(), estado=True)

    items = []
    total = 0

    for producto in productos:
        cantidad = int(carrito.get(str(producto.id), 0))
        subtotal = producto.precio * cantidad
        total += subtotal
        items.append({
            'producto': producto,
            'cantidad': cantidad,
            'subtotal': subtotal
        })

    return render(request, 'pedidos/carrito_cliente.html', {
        'items': items,
        'total': total
    })


@login_required
@roles_permitidos('CLIENTE')
def actualizar_carrito(request, producto_id):
    verificar_cliente(request)
    if request.method == 'POST':
        carrito = request.session.get('carrito', {})
        cantidad = int(request.POST.get('cantidad', 1))
        if cantidad <= 0:
            carrito.pop(str(producto_id), None)
        else:
            carrito[str(producto_id)] = min(cantidad, 99)
        request.session['carrito'] = carrito
    return redirect('pedidos:ver_carrito')


@login_required
@roles_permitidos('CLIENTE')
def quitar_carrito(request, producto_id):
    verificar_cliente(request)
    if request.method == 'POST':
        carrito = request.session.get('carrito', {})
        carrito.pop(str(producto_id), None)
        request.session['carrito'] = carrito
    return redirect('pedidos:ver_carrito')


@login_required
@roles_permitidos('CLIENTE')
def confirmar_pedido_cliente(request):
    verificar_cliente(request)

    if request.method != 'POST':
        return redirect('pedidos:ver_carrito')

    carrito = request.session.get('carrito', {})
    if not carrito:
        messages.error(request, 'El carrito está vacío.')
        return redirect('pedidos:menu_cliente')

    with transaction.atomic():
        productos = Producto.objects.select_for_update().filter(
            id__in=carrito.keys(), estado=True
        )
        productos_por_id = {str(p.id): p for p in productos}

        if len(productos_por_id) != len(carrito):
            messages.error(request, 'Uno o más productos ya no están disponibles.')
            return redirect('pedidos:ver_carrito')

        cliente = request.user.cliente
        pedido = Pedido.objects.create(
            cliente=cliente,
            usuario=request.user,
            estado='PENDIENTE',
            observaciones=request.POST.get('observaciones', '')
        )

        for producto_id, cantidad in carrito.items():
            producto = productos_por_id[producto_id]
            cantidad = int(cantidad)
            if cantidad < 1 or cantidad > 99:
                raise ValueError('Cantidad de producto no válida.')

            DetallePedido.objects.create(
                pedido=pedido,
                producto=producto,
                cantidad=cantidad,
                precio_unitario=producto.precio,
                nombre_producto_historico=producto.nombre
            )

        Preparacion.objects.get_or_create(
            pedido=pedido,
            defaults={
                'estado': 'PENDIENTE',
                'observaciones': pedido.observaciones
            }
        )

    request.session['carrito'] = {}
    messages.success(request, f'¡Pedido #{pedido.id} registrado correctamente!')
    return redirect('pedidos:mis_pedidos')


@login_required
@roles_permitidos('CLIENTE')
def mis_pedidos(request):
    verificar_cliente(request)
    pedidos = Pedido.objects.filter(
        cliente__usuario=request.user
    ).prefetch_related('detalles__producto').order_by('-fecha_pedido')

    return render(request, 'pedidos/mis_pedidos.html', {
        'pedidos': pedidos
    })


@login_required
@roles_permitidos('CLIENTE')
def detalle_mi_pedido(request, pk):
    verificar_cliente(request)
    pedido = get_object_or_404(
        Pedido.objects.prefetch_related('detalles__producto'),
        pk=pk,
        cliente__usuario=request.user
    )
    return render(request, 'pedidos/detalle_mi_pedido.html', {
        'pedido': pedido
    })
