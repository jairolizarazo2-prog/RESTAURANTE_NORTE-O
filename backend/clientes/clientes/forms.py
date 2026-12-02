from django import forms
from .models import Cliente


class ClienteForm(forms.ModelForm):

    class Meta:
        model = Cliente

        fields = [
            'tipo_documento',
            'numero_documento',
            'nombres',
            'apellidos',
            'telefono',
            'correo',
            'direccion',
            'estado',
        ]

        widgets = {
            'tipo_documento': forms.Select(attrs={
                'class': 'form-select'
            }),

            'numero_documento': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de documento'
            }),

            'nombres': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombres del cliente'
            }),

            'apellidos': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Apellidos del cliente'
            }),

            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de teléfono'
            }),

            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Correo electrónico'
            }),

            'direccion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Dirección del cliente'
            }),

            'estado': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

    def clean_numero_documento(self):
        numero = self.cleaned_data['numero_documento'].strip()
        return numero