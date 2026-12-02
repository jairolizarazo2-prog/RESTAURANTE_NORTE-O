from datetime import datetime, time, timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import (
    Sum, Count, F, DecimalField, ExpressionWrapper
)
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone

from .models import Reporte
from .forms import ReporteForm

from ventas.models import Venta
from pedidos.models import DetallePedido
from pagos.models import Pago
from inventario.models import Inventario


# =====================================================
# PANEL DE ESTADISTICAS
# =====================================================

@login_required
def panel_reportes(request):

    hoy = timezone.localdate()
    inicio_mes = hoy.replace(day=1)

    # Crear limites de fechas respetando America/Bogota
    inicio_hoy = timezone.make_aware(
        datetime.combine(hoy, time.min)
    )

    fin_hoy = timezone.make_aware(
        datetime.combine(hoy + timedelta(days=1), time.min)
    )

    inicio_mes_fecha = timezone.make_aware(
        datetime.combine(inicio_mes, time.min)
    )

    inicio_mes_siguiente = (
        inicio_mes.replace(day=28) + timedelta(days=4)
    ).replace(day=1)

    fin_mes = timezone.make_aware(
        datetime.combine(inicio_mes_siguiente, time.min)
    )

    # Solo ventas pagadas
    ventas_pagadas = Venta.objects.filter(estado='PAGADA')

    # Indicadores generales
    total_ingresos = (
        ventas_pagadas.aggregate(total=Sum('total'))['total'] or 0
    )

    cantidad_ventas = ventas_pagadas.count()

    ventas_pendientes = Venta.objects.filter(
        estado='PENDIENTE'
    ).count()

    ventas_anuladas = Venta.objects.filter(
        estado='ANULADA'
    ).count()

    # Ingresos de hoy
    ingresos_hoy = ventas_pagadas.filter(
        fecha_venta__gte=inicio_hoy,
        fecha_venta__lt=fin_hoy
    ).aggregate(total=Sum('total'))['total'] or 0

    # Ingresos del mes
    ingresos_mes = ventas_pagadas.filter(
        fecha_venta__gte=inicio_mes_fecha,
        fecha_venta__lt=fin_mes
    ).aggregate(total=Sum('total'))['total'] or 0

    # Ventas de los ultimos siete dias
    fecha_inicio = hoy - timedelta(days=6)

    inicio_siete_dias = timezone.make_aware(
        datetime.combine(fecha_inicio, time.min)
    )

    ventas_diarias = (
        ventas_pagadas.filter(
            fecha_venta__gte=inicio_siete_dias,
            fecha_venta__lt=fin_hoy
        )
        .annotate(dia=TruncDate('fecha_venta'))
        .values('dia')
        .annotate(
            cantidad=Count('id'),
            ingresos=Sum('total')
        )
        .order_by('dia')
    )
    # Ventas mensuales de los últimos doce meses
    fecha_inicio_mes = hoy - timedelta(days=365)

    inicio_doce_meses = timezone.make_aware(
        datetime.combine(
            fecha_inicio_mes.replace(day=1),
            time.min
        )
    )

    registros_mensuales = ventas_pagadas.filter(
        fecha_venta__gte=inicio_doce_meses,
        fecha_venta__lt=fin_hoy
    ).values('fecha_venta', 'total').order_by('fecha_venta')

    resumen_mensual = {}

    for registro in registros_mensuales:
        fecha_local = timezone.localtime(registro['fecha_venta'])
        clave = fecha_local.strftime('%m/%Y')

        if clave not in resumen_mensual:
            resumen_mensual[clave] = {
                'mes': clave,
                'cantidad': 0,
                'ingresos': 0
            }

        resumen_mensual[clave]['cantidad'] += 1
        resumen_mensual[clave]['ingresos'] += registro['total']

    ventas_mensuales = list(resumen_mensual.values())
    
    # Productos mas vendidos
    productos_mas_vendidos = (
        DetallePedido.objects.filter(
            pedido__venta__estado='PAGADA'
        )
        .values('producto__nombre')
        .annotate(
            cantidad_vendida=Sum('cantidad'),
            ingresos=Sum(
                ExpressionWrapper(
                    F('cantidad') * F('precio_unitario'),
                    output_field=DecimalField(
                        max_digits=12,
                        decimal_places=2
                    )
                )
            )
        )
        .order_by('-cantidad_vendida')[:10]
    )

    # Metodos de pago
    metodos_pago = (
        Pago.objects.filter(
            estado='APROBADO',
            venta__estado='PAGADA'
        )
        .values('metodo_pago')
        .annotate(
            cantidad=Count('id'),
            total=Sum('valor')
        )
        .order_by('-total')
    )

    # Estado de las ventas
    estados_ventas = (
        Venta.objects.values('estado')
        .annotate(cantidad=Count('id'))
        .order_by('estado')
    )

    # Inventario
    inventarios = Inventario.objects.filter(
        estado=True
    ).order_by('nombre')

    productos_stock_bajo = inventarios.filter(
        cantidad__lte=F('stock_minimo')
    ).count()

    # Datos para el panel
    context = {
        'total_ingresos': total_ingresos,
        'cantidad_ventas': cantidad_ventas,
        'ventas_pendientes': ventas_pendientes,
        'ventas_anuladas': ventas_anuladas,
        'ingresos_hoy': ingresos_hoy,
        'ingresos_mes': ingresos_mes,
        'ventas_diarias': ventas_diarias,
        'ventas_mensuales': ventas_mensuales,
        'productos_mas_vendidos': productos_mas_vendidos,
        'metodos_pago': metodos_pago,
        'estados_ventas': estados_ventas,
        'inventarios': inventarios,
        'productos_stock_bajo': productos_stock_bajo,
    }

    return render(
        request,
        'reportes/panel.html',
        context
    )


# =====================================================
# LISTAR REPORTES
# =====================================================

@login_required
def lista_reportes(request):

    reportes = Reporte.objects.select_related(
        'generado_por'
    ).all()

    return render(
        request,
        'reportes/lista.html',
        {'reportes': reportes}
    )


# =====================================================
# CREAR REPORTE
# =====================================================

@login_required
def crear_reporte(request):

    if request.method == 'POST':

        form = ReporteForm(request.POST)

        if form.is_valid():

            reporte = form.save(commit=False)
            reporte.generado_por = request.user
            reporte.save()

            messages.success(
                request,
                'Reporte registrado correctamente.'
            )

            return redirect('reportes:lista')

    else:
        form = ReporteForm()

    return render(
        request,
        'reportes/crear.html',
        {'form': form}
    )


# =====================================================
# EDITAR REPORTE
# =====================================================

@login_required
def editar_reporte(request, pk):

    reporte = get_object_or_404(
        Reporte,
        pk=pk
    )

    if request.method == 'POST':

        form = ReporteForm(
            request.POST,
            instance=reporte
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Reporte actualizado correctamente.'
            )

            return redirect('reportes:lista')

    else:
        form = ReporteForm(instance=reporte)

    return render(
        request,
        'reportes/editar.html',
        {
            'form': form,
            'reporte': reporte
        }
    )


# =====================================================
# ELIMINAR REPORTE
# =====================================================

@login_required
def eliminar_reporte(request, pk):

    reporte = get_object_or_404(
        Reporte,
        pk=pk
    )

    if request.method == 'POST':

        reporte.delete()

        messages.success(
            request,
            'Reporte eliminado correctamente.'
        )

        return redirect('reportes:lista')

    return render(
        request,
        'reportes/eliminar.html',
        {'reporte': reporte}
    )