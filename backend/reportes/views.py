from usuarios.decorators import roles_permitidos
from datetime import datetime, time, timedelta
from django.http import HttpResponse
from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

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
@roles_permitidos('ADMINISTRADOR')
def panel_reportes(request):

    hoy = timezone.localdate()

    fecha_desde_texto = request.GET.get(
        'fecha_desde',
        hoy.replace(day=1).isoformat()
    )

    fecha_hasta_texto = request.GET.get(
        'fecha_hasta',
        hoy.isoformat()
    )

    try:
        fecha_desde = datetime.strptime(
            fecha_desde_texto, '%Y-%m-%d'
        ).date()

        fecha_hasta = datetime.strptime(
            fecha_hasta_texto, '%Y-%m-%d'
        ).date()

        if fecha_desde > fecha_hasta:
            raise ValueError

    except ValueError:
        fecha_desde = hoy.replace(day=1)
        fecha_hasta = hoy
        messages.error(request, 'Selecciona un rango de fechas válido.')

    inicio_periodo = timezone.make_aware(
        datetime.combine(fecha_desde, time.min)
    )

    fin_periodo = timezone.make_aware(
        datetime.combine(fecha_hasta + timedelta(days=1), time.min)
    )

    ventas_periodo = Venta.objects.filter(
        fecha_venta__gte=inicio_periodo,
        fecha_venta__lt=fin_periodo
    )

    ventas_pagadas = ventas_periodo.filter(estado='PAGADA')

    total_ingresos = (
        ventas_pagadas.aggregate(total=Sum('total'))['total'] or 0
    )

    cantidad_ventas = ventas_pagadas.count()

    ventas_pendientes = ventas_periodo.filter(
        estado='PENDIENTE'
    ).count()

    ventas_anuladas = ventas_periodo.filter(
        estado='ANULADA'
    ).count()

    # Los ingresos se calculan según la fecha de aprobación del pago.
    pagos_aprobados = Pago.objects.filter(
        estado='APROBADO',
        venta__estado='PAGADA'
    )

    inicio_hoy = timezone.make_aware(
        datetime.combine(hoy, time.min)
    )
    fin_hoy = timezone.make_aware(
        datetime.combine(hoy + timedelta(days=1), time.min)
    )

    ingresos_hoy = pagos_aprobados.filter(
        fecha_pago__gte=inicio_hoy,
        fecha_pago__lt=fin_hoy
    ).aggregate(total=Sum('valor'))['total'] or 0

    inicio_mes = hoy.replace(day=1)

    inicio_mes_fecha = timezone.make_aware(
        datetime.combine(inicio_mes, time.min)
    )

    fin_mes_fecha = timezone.make_aware(
        datetime.combine(hoy + timedelta(days=1), time.min)
    )

    ingresos_mes = pagos_aprobados.filter(
        fecha_pago__gte=inicio_mes_fecha,
        fecha_pago__lt=fin_mes_fecha
    ).aggregate(total=Sum('valor'))['total'] or 0

    ventas_diarias = (
        ventas_pagadas
        .annotate(dia=TruncDate('fecha_venta'))
        .values('dia')
        .annotate(
            cantidad=Count('id'),
            ingresos=Sum('total')
        )
        .order_by('dia')
    )

    registros_mensuales = ventas_pagadas.values(
        'fecha_venta', 'total'
    ).order_by('fecha_venta')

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

    productos_mas_vendidos = (
        DetallePedido.objects.filter(
            pedido__venta__estado='PAGADA',
            pedido__venta__fecha_venta__gte=inicio_periodo,
            pedido__venta__fecha_venta__lt=fin_periodo
        )
        .values('nombre_producto_historico')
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

    metodos_pago = (
        Pago.objects.filter(
            estado='APROBADO',
            venta__estado='PAGADA',
            venta__fecha_venta__gte=inicio_periodo,
            venta__fecha_venta__lt=fin_periodo
        )
        .values('metodo_pago')
        .annotate(
            cantidad=Count('id'),
            total=Sum('valor')
        )
        .order_by('-total')
    )

    estados_ventas = (
        ventas_periodo.values('estado')
        .annotate(cantidad=Count('id'))
        .order_by('estado')
    )

    inventarios = Inventario.objects.filter(
        estado=True
    ).order_by('nombre')

    productos_stock_bajo = inventarios.filter(
        cantidad__lte=F('stock_minimo')
    ).count()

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
        'fecha_desde': fecha_desde_texto,
        'fecha_hasta': fecha_hasta_texto,
    }

    return render(request, 'reportes/panel.html', context)

# =====================================================
# LISTAR REPORTES
# =====================================================

@login_required
@roles_permitidos('ADMINISTRADOR')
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
@roles_permitidos('ADMINISTRADOR')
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
@roles_permitidos('ADMINISTRADOR')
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
@roles_permitidos('ADMINISTRADOR')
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

# =====================================================
# EXPORTAR REPORTE A EXCEL
# =====================================================

@login_required
@roles_permitidos('ADMINISTRADOR')
def exportar_excel(request):

    hoy = timezone.localdate()

    try:
        fecha_desde = datetime.strptime(
            request.GET.get('fecha_desde', hoy.replace(day=1).isoformat()),
            '%Y-%m-%d'
        ).date()

        fecha_hasta = datetime.strptime(
            request.GET.get('fecha_hasta', hoy.isoformat()),
            '%Y-%m-%d'
        ).date()

        if fecha_desde > fecha_hasta:
            raise ValueError

    except ValueError:
        messages.error(request, 'El rango de fechas no es válido.')
        return redirect('reportes:panel')

    inicio = timezone.make_aware(
        datetime.combine(fecha_desde, time.min)
    )

    fin = timezone.make_aware(
        datetime.combine(fecha_hasta + timedelta(days=1), time.min)
    )

    ventas = Venta.objects.filter(
        estado='PAGADA',
        fecha_venta__gte=inicio,
        fecha_venta__lt=fin
    ).select_related('pedido__cliente').order_by('fecha_venta')

    libro = Workbook()
    hoja = libro.active
    hoja.title = "Reporte de ventas"

    hoja.append(["RESTAURANTE EL NORTEÑO"])
    hoja.append(["REPORTE DE VENTAS"])
    hoja.append(["Desde", fecha_desde.strftime('%d/%m/%Y')])
    hoja.append(["Hasta", fecha_hasta.strftime('%d/%m/%Y')])
    hoja.append([])
    hoja.append(["Venta", "Fecha", "Cliente", "Estado", "Total"])

    total = 0

    for venta in ventas:
        cliente = "Sin cliente"

        if venta.pedido_id and venta.pedido.cliente_id:
            cliente = str(venta.pedido.cliente)

        hoja.append([
            venta.id,
            timezone.localtime(venta.fecha_venta).strftime('%d/%m/%Y %H:%M'),
            cliente,
            venta.estado,
            float(venta.total)
        ])

        total += venta.total

    hoja.append([])
    hoja.append(["TOTAL DE INGRESOS", "", "", "", float(total)])

    for columna in hoja.columns:
        letra = columna[0].column_letter
        hoja.column_dimensions[letra].width = 22

    respuesta = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    respuesta['Content-Disposition'] = (
        f'attachment; filename="reporte_ventas_{fecha_desde}_{fecha_hasta}.xlsx"'
    )

    libro.save(respuesta)

    return respuesta


# =====================================================
# EXPORTAR REPORTE A PDF
# =====================================================

@login_required
@roles_permitidos('ADMINISTRADOR')
def exportar_pdf(request):

    hoy = timezone.localdate()

    try:
        fecha_desde = datetime.strptime(
            request.GET.get('fecha_desde', hoy.replace(day=1).isoformat()),
            '%Y-%m-%d'
        ).date()

        fecha_hasta = datetime.strptime(
            request.GET.get('fecha_hasta', hoy.isoformat()),
            '%Y-%m-%d'
        ).date()

        if fecha_desde > fecha_hasta:
            raise ValueError

    except ValueError:
        messages.error(request, 'El rango de fechas no es válido.')
        return redirect('reportes:panel')

    inicio = timezone.make_aware(
        datetime.combine(fecha_desde, time.min)
    )

    fin = timezone.make_aware(
        datetime.combine(fecha_hasta + timedelta(days=1), time.min)
    )

    ventas = Venta.objects.filter(
        estado='PAGADA',
        fecha_venta__gte=inicio,
        fecha_venta__lt=fin
    ).select_related('pedido__cliente').order_by('fecha_venta')

    total = ventas.aggregate(total=Sum('total'))['total'] or 0

    respuesta = HttpResponse(content_type='application/pdf')
    respuesta['Content-Disposition'] = (
        f'attachment; filename="reporte_ventas_{fecha_desde}_{fecha_hasta}.pdf"'
    )

    documento = SimpleDocTemplate(
        respuesta,
        pagesize=landscape(letter)
    )

    estilos = getSampleStyleSheet()

    contenido = [
        Paragraph("RESTAURANTE EL NORTEÑO", estilos['Title']),
        Paragraph("REPORTE DE VENTAS", estilos['Heading2']),
        Paragraph(
            f"Periodo: {fecha_desde.strftime('%d/%m/%Y')} "
            f"al {fecha_hasta.strftime('%d/%m/%Y')}",
            estilos['Normal']
        ),
        Spacer(1, 20)
    ]

    datos = [
        ["Venta", "Fecha", "Cliente", "Estado", "Total"]
    ]

    for venta in ventas:
        cliente = "Sin cliente"

        if venta.pedido_id and venta.pedido.cliente_id:
            cliente = str(venta.pedido.cliente)

        datos.append([
            str(venta.id),
            timezone.localtime(venta.fecha_venta).strftime('%d/%m/%Y %H:%M'),
            cliente[:35],
            venta.estado,
            f"$ {venta.total:,.0f}"
        ])

    if len(datos) == 1:
        datos.append(["-", "-", "Sin ventas pagadas", "-", "$ 0"])

    tabla = Table(datos, repeatRows=1)

    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
    ]))

    contenido.append(tabla)
    contenido.append(Spacer(1, 20))

    contenido.append(
        Paragraph(
            f"TOTAL DE INGRESOS: $ {total:,.0f}",
            estilos['Heading2']
        )
    )

    contenido.append(
        Paragraph(
            f"Cantidad de ventas pagadas: {ventas.count()}",
            estilos['Normal']
        )
    )

    documento.build(contenido)

    return respuesta

