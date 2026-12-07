from django.contrib.auth.views import LoginView
from django.shortcuts import redirect


class LoginPorRolView(LoginView):

    template_name = 'registration/login.html'

    def form_valid(self, form):

        respuesta = super().form_valid(form)

        usuario = self.request.user

        try:
            rol = usuario.perfil.rol
        except Exception:
            return redirect('/')

        destinos = {
            'ADMINISTRADOR': 'reportes:panel',
            'MESERO': 'pedidos:lista',
            'COCINA': 'panel_cocina',
            'CLIENTE': 'pedidos:menu_cliente',
        }

        return redirect(destinos.get(rol, 'inicio'))

