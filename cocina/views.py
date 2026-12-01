from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.db import transaction
from .models import Preparacion

def panel_cocina(request):

    preparaciones = Preparacion.objects.select_related(
        'pedido',
        'pedido__cliente',
        'pedido__usuario'
    ).prefetch_related(
        'pedido__detalles__producto'
    ).exclude(
        estado='ENTREGADO'
    ).order_by('id')

    pendientes = Preparacion.objects.filter(
        estado='PENDIENTE'
    ).count()

    preparando = Preparacion.objects.filter(
        estado='PREPARANDO'
    ).count()

    listos = Preparacion.objects.filter(
        estado='LISTO'
    ).count()

    return render(request, 'cocina/panel.html', {
        'preparaciones': preparaciones,
        'pendientes': pendientes,
        'preparando': preparando,
        'listos': listos,
    })


@transaction.atomic
def iniciar_preparacion(request, pk):

    if request.method == 'POST':

        preparacion = get_object_or_404(
            Preparacion,
            pk=pk
        )

        if preparacion.estado == 'PENDIENTE':

            preparacion.estado = 'PREPARANDO'
            preparacion.fecha_inicio = timezone.now()
            preparacion.save()

            preparacion.pedido.estado = 'PREPARANDO'
            preparacion.pedido.save(update_fields=['estado'])

    return redirect('panel_cocina')


@transaction.atomic
def marcar_listo(request, pk):

    if request.method == 'POST':

        preparacion = get_object_or_404(
            Preparacion,
            pk=pk
        )

        if preparacion.estado == 'PREPARANDO':

            preparacion.estado = 'LISTO'
            preparacion.fecha_finalizacion = timezone.now()
            preparacion.save()

            preparacion.pedido.estado = 'LISTO'
            preparacion.pedido.save(update_fields=['estado'])

    return redirect('panel_cocina')


@transaction.atomic
def marcar_entregado(request, pk):

    if request.method == 'POST':

        preparacion = get_object_or_404(
            Preparacion,
            pk=pk
        )

        if preparacion.estado == 'LISTO':

            preparacion.estado = 'ENTREGADO'
            preparacion.save()

            preparacion.pedido.estado = 'ENTREGADO'
            preparacion.pedido.save(update_fields=['estado'])

    return redirect('panel_cocina')
def historial_cocina(request):

    historial = Preparacion.objects.select_related(
        'pedido',
        'pedido__cliente',
        'pedido__usuario'
    ).prefetch_related(
        'pedido__detalles__producto'
    ).filter(
        estado='ENTREGADO'
    ).order_by('-fecha_finalizacion', '-id')

    return render(request, 'cocina/historial.html', {
        'historial': historial
    })