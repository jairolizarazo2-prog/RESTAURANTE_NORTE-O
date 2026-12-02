from django import forms
from .models import Reporte


class ReporteForm(forms.ModelForm):

    class Meta:
        model = Reporte

        fields = [
            'nombre',
            'tipo',
            'descripcion',
        ]

        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del reporte'
            }),

            'tipo': forms.Select(attrs={
                'class': 'form-select'
            }),

            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descripción del reporte'
            }),
        }