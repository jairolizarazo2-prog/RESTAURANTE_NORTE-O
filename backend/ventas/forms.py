from django.db import models
from django import forms
from .models import Venta
from pedidos.models import Pedido


class VentaForm(forms.ModelForm):

    class Meta:
        model = Venta
        fields = [
            'pedido',
            'subtotal',
            'descuento',
            'total',
            'estado',
            'observaciones'
        ]

        widgets = {
            'pedido': forms.Select(attrs={
                'class': 'form-select'
            }),
            'subtotal': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'readonly': 'readonly'
            }),
            'descuento': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'total': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'readonly': 'readonly'
            }),
            'estado': forms.Select(attrs={
                'class': 'form-select'
            }),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        pedidos = Pedido.objects.filter(venta__isnull=True)

        if self.instance and self.instance.pk:
            pedidos = Pedido.objects.filter(
                models.Q(venta__isnull=True) |
                models.Q(venta=self.instance)
            )

        self.fields['pedido'].queryset = pedidos.order_by('-fecha_pedido')
