from django import forms
from django.core.exceptions import ValidationError
from .models import Pago
from ventas.models import Venta


class PagoForm(forms.ModelForm):

    class Meta:
        model = Pago

        fields = [
            'venta',
            'metodo_pago',
            'valor',
            'referencia',
            'estado',
            'observaciones',
        ]

        widgets = {
            'venta': forms.Select(attrs={
                'class': 'form-select'
            }),

            'metodo_pago': forms.Select(attrs={
                'class': 'form-select'
            }),

            'valor': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01'
            }),

            'referencia': forms.TextInput(attrs={
                'class': 'form-control'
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

        self.fields['venta'].queryset = Venta.objects.exclude(
            estado='ANULADA'
        )

    def clean(self):
        cleaned_data = super().clean()

        venta = cleaned_data.get('venta')
        valor = cleaned_data.get('valor')

        if not venta or valor is None:
            return cleaned_data

        if venta.estado == 'ANULADA':
            self.add_error(
                'venta',
                'No se permiten pagos de ventas anuladas.'
            )

        if valor != venta.total:
            self.add_error(
                'valor',
                f'El valor debe ser exactamente ${venta.total}.'
            )

        pago_existente = Pago.objects.filter(
            venta=venta
        ).exclude(
            pk=self.instance.pk
        ).first()

        if pago_existente:
            self.add_error(
                'venta',
                'Esta venta ya tiene un pago registrado.'
            )

        return cleaned_data