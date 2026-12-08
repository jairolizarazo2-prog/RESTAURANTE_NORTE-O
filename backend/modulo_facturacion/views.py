from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

from ventas.models import Venta
from pagos.models import Pago


def es_administrador(user):
    return user.is_superuser or (
        user.is_authenticated
        and hasattr(user, 'perfil')
        and user.perfil.rol == 'ADMINISTRADOR'
    )


@login_required
def panel_facturacion(request):

    if not es_administrador(request.user):
        raise PermissionDenied

    ventas_pendientes = Venta.objects.filter(
        estado='PENDIENTE',
        pedido__estado='ENTREGADO',
        pago__isnull=True
    ).select_related(
        'pedido',
        'pedido__cliente'
    ).order_by('-fecha_venta')

    pagos_realizados = Pago.objects.filter(
        estado='APROBADO'
    ).select_related(
        'venta',
        'venta__pedido',
        'venta__pedido__cliente'
    ).order_by('-fecha_pago')[:30]

    contexto = {
        'ventas_pendientes': ventas_pendientes,
        'pagos_realizados': pagos_realizados,
        'metodos_pago': Pago.METODOS_PAGO,
    }

    return render(
        request,
        'facturacion/panel.html',
        contexto
    )


@login_required
@require_POST
def confirmar_facturacion(request):

    if not es_administrador(request.user):
        raise PermissionDenied

    try:
        venta_id = request.POST.get('venta_id')
        descuento = Decimal(
            request.POST.get('descuento', '0').replace(',', '.')
        )

        metodo_pago = request.POST.get('metodo_pago')
        referencia = request.POST.get('referencia', '').strip()

        if descuento < 0:
            raise ValueError('El descuento no puede ser negativo.')

        if metodo_pago not in dict(Pago.METODOS_PAGO):
            raise ValueError('Selecciona un mÃƒÂ©todo de pago vÃƒÂ¡lido.')

        if metodo_pago in ['TRANSFERENCIA', 'NEQUI', 'DAVIPLATA']:
            if not referencia:
                raise ValueError(
                    'Debes ingresar la referencia del pago digital.'
                )

        with transaction.atomic():

            venta = Venta.objects.select_for_update().select_related(
                'pedido'
            ).get(pk=venta_id)

            if venta.estado != 'PENDIENTE':
                raise ValueError('Esta venta ya fue procesada.')

            if venta.pedido.estado != 'ENTREGADO':
                raise ValueError(
                    'Solo se pueden facturar pedidos entregados.'
                )

            if Pago.objects.filter(venta=venta).exists():
                raise ValueError(
                    'Esta venta ya tiene un pago registrado.'
                )

            subtotal = venta.pedido.total

            if descuento > subtotal:
                raise ValueError(
                    'El descuento no puede superar el subtotal.'
                )

            total = subtotal - descuento

            if total <= 0:
                raise ValueError(
                    'El total debe ser mayor que cero.'
                )

            venta.descuento = descuento
            venta.save()

            Pago.objects.create(
                venta=venta,
                metodo_pago=metodo_pago,
                valor=venta.total,
                referencia=referencia,
                estado='APROBADO',
                observaciones='Pago registrado desde FacturaciÃƒÂ³n.'
            )

        messages.success(
            request,
            f'FacturaciÃƒÂ³n completada. Total: ${total:,.2f}'
        )

    except Venta.DoesNotExist:
        messages.error(request, 'La venta seleccionada no existe.')

    except (InvalidOperation, ValueError) as error:
        messages.error(request, str(error))

    except Exception:
        messages.error(
            request,
            'No fue posible completar la facturaciÃƒÂ³n. '
            'Verifica los datos e intenta nuevamente.'
        )

    return redirect('panel_facturacion')

