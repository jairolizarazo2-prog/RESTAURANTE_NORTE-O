from django import forms
from django.forms import inlineformset_factory

from .models import Pedido, DetallePedido


class PedidoForm(forms.ModelForm):

    class Meta:
        model = Pedido
        fields = ['cliente', 'observaciones']

        widgets = {
            'cliente': forms.Select(attrs={
                'class': 'form-select'
            }),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }


class DetallePedidoForm(forms.ModelForm):

    class Meta:
        model = DetallePedido
        fields = ['producto', 'cantidad']

        widgets = {
            'producto': forms.Select(attrs={
                'class': 'form-select'
            }),
            'cantidad': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),
        }


DetallePedidoFormSet = inlineformset_factory(
    Pedido,
    DetallePedido,
    form=DetallePedidoForm,
    extra=1,
    can_delete=True
)