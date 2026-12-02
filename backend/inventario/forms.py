from django import forms
from .models import Inventario, MovimientoInventario


class InventarioForm(forms.ModelForm):

    class Meta:
        model = Inventario

        fields = [
            'nombre',
            'descripcion',
            'unidad_medida',
            'cantidad',
            'stock_minimo',
            'estado',
        ]

        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del producto'
            }),

            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),

            'unidad_medida': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Kilogramos, litros, unidades'
            }),

            'cantidad': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),

            'stock_minimo': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),

            'estado': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }


class MovimientoInventarioForm(forms.ModelForm):

    class Meta:
        model = MovimientoInventario

        fields = [
            'producto',
            'tipo',
            'cantidad',
            'observacion',
        ]

        widgets = {
            'producto': forms.Select(attrs={
                'class': 'form-select'
            }),

            'tipo': forms.Select(attrs={
                'class': 'form-select'
            }),

            'cantidad': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01'
            }),

            'observacion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }