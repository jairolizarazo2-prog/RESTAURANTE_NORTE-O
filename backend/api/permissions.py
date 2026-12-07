from rest_framework.permissions import BasePermission


def es_administrador(user):
    if not user or not user.is_authenticated:
        return False

    if user.is_superuser:
        return True

    return tiene_rol(user, 'ADMINISTRADOR')


def tiene_rol(user, rol):
    if not user or not user.is_authenticated:
        return False

    try:
        return user.perfil.rol == rol
    except Exception:
        return False


class EsAdministrador(BasePermission):
    def has_permission(self, request, view):
        return es_administrador(request.user)


class EsMesero(BasePermission):
    def has_permission(self, request, view):
        return tiene_rol(request.user, 'MESERO')


class EsCocina(BasePermission):
    def has_permission(self, request, view):
        return tiene_rol(request.user, 'COCINA')


class AdminOMesero(BasePermission):
    def has_permission(self, request, view):
        return (
            es_administrador(request.user)
            or tiene_rol(request.user, 'MESERO')
        )


class AdminMeseroOCocina(BasePermission):
    def has_permission(self, request, view):
        return (
            es_administrador(request.user)
            or tiene_rol(request.user, 'MESERO')
            or tiene_rol(request.user, 'COCINA')
        )


class AdminOCocina(BasePermission):
    def has_permission(self, request, view):
        return (
            es_administrador(request.user)
            or tiene_rol(request.user, 'COCINA')
        )

class AdminMeseroOCocinaLectura(BasePermission):
    def has_permission(self, request, view):
        if es_administrador(request.user):
            return True

        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return (
                tiene_rol(request.user, 'MESERO')
                or tiene_rol(request.user, 'COCINA')
                or tiene_rol(request.user, 'CLIENTE')
            )

        return False

class AdminMeseroOClientePedidos(BasePermission):
    def has_permission(self, request, view):
        if es_administrador(request.user):
            return True

        if tiene_rol(request.user, 'MESERO'):
            return True

        if tiene_rol(request.user, 'CLIENTE'):
            return request.method in ('GET', 'POST', 'HEAD', 'OPTIONS')

        return False
