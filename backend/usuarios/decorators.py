from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def roles_permitidos(*roles):
    def decorador(vista):
        @login_required
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            perfil = getattr(request.user, "perfil", None)

            if perfil is None or perfil.rol not in roles:
                raise PermissionDenied

            return vista(request, *args, **kwargs)

        return envoltura
    return decorador
