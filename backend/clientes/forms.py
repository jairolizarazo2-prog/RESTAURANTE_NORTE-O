from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

from usuarios.models import PerfilUsuario
from .models import Cliente


class ClienteForm(forms.ModelForm):

    crear_cuenta = forms.BooleanField(
        required=False,
        label='Crear cuenta de acceso al sistema'
    )

    username = forms.CharField(
        required=False,
        max_length=150,
        label='Nombre de usuario',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ejemplo: juan123'
        })
    )

    password = forms.CharField(
        required=False,
        label='Contraseña inicial',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese una contraseña'
        })
    )

    rol = forms.ChoiceField(
        required=False,
        choices=[],
        label='Rol del usuario',
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )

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
            'tipo_documento': forms.Select(attrs={'class': 'form-select'}),
            'numero_documento': forms.TextInput(attrs={'class': 'form-control'}),
            'nombres': forms.TextInput(attrs={'class': 'form-control'}),
            'apellidos': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'correo': forms.EmailInput(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
            'estado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, request_user=None, **kwargs):
        super().__init__(*args, **kwargs)

        perfil = getattr(request_user, 'perfil', None)

        self.es_administrador = (
            request_user is not None
            and perfil is not None
            and perfil.rol == 'ADMINISTRADOR'
        )

        if self.es_administrador:
            roles = list(PerfilUsuario.ROLES)

            if not request_user.is_superuser:
                roles = [
                    opcion for opcion in roles
                    if opcion[0] != 'ADMINISTRADOR'
                ]

            self.fields['rol'].choices = [
                ('', 'Seleccione un rol')
            ] + roles

        else:
            for campo in ['crear_cuenta', 'username', 'password', 'rol']:
                self.fields.pop(campo)

    def clean_numero_documento(self):
        return self.cleaned_data['numero_documento'].strip()

    def clean(self):
        cleaned_data = super().clean()

        if not self.es_administrador:
            return cleaned_data

        if cleaned_data.get('crear_cuenta'):
            username = cleaned_data.get('username')
            password = cleaned_data.get('password')
            rol = cleaned_data.get('rol')

            if not username:
                self.add_error('username', 'Debe ingresar un nombre de usuario.')
            elif User.objects.filter(username=username).exists():
                self.add_error('username', 'Este nombre de usuario ya está registrado.')

            if not password:
                self.add_error('password', 'Debe ingresar una contraseña.')
            else:
                try:
                    validate_password(password)
                except forms.ValidationError as error:
                    self.add_error('password', error)

            if not rol:
                self.add_error('rol', 'Debe seleccionar un rol.')

        return cleaned_data
