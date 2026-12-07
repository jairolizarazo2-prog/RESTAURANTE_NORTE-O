from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework import status
from django.db.models.deletion import ProtectedError

from django.contrib.auth.models import User

from categorias.models import Categoria
from productos.models import Producto
from clientes.models import Cliente
from usuarios.models import PerfilUsuario
from pedidos.models import Pedido
from cocina.models import Preparacion
from inventario.models import Inventario, MovimientoInventario
from ventas.models import Venta
from pagos.models import Pago
from reportes.models import Reporte

from .serializers import (
    CategoriaSerializer,
    ProductoSerializer,
    ClienteSerializer,
    UsuarioSerializer,
    PerfilUsuarioSerializer,
    PedidoSerializer,
    PreparacionSerializer,
    InventarioSerializer,
    MovimientoInventarioSerializer,
    VentaSerializer,
    PagoSerializer,
    ReporteSerializer
)

from .permissions import (
    EsAdministrador,
    AdminOMesero,
    AdminOCocina,
    AdminMeseroOCocinaLectura,
    AdminMeseroOClientePedidos
)


from django.db.models.deletion import ProtectedError
from rest_framework import status
from rest_framework.response import Response

class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    permission_classes = [AdminMeseroOCocinaLectura]

    def destroy(self, request, *args, **kwargs):
        instancia = self.get_object()

        try:
            instancia.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

        except ProtectedError:
            return Response(
                {
                    "error": "No se puede eliminar esta categoría porque tiene productos asociados."
                },
                status=status.HTTP_409_CONFLICT
            )

class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.select_related('categoria').all()
    serializer_class = ProductoSerializer
    permission_classes = [AdminMeseroOCocinaLectura]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            from rest_framework.exceptions import APIException

            class ConflictoRelacion(APIException):
                status_code = status.HTTP_409_CONFLICT
                default_detail = 'No se puede eliminar este producto porque está relacionado con pedidos.'
                default_code = 'conflicto_relacion'

            raise ConflictoRelacion()


class ClienteViewSet(viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    permission_classes = [AdminOMesero]


class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UsuarioSerializer
    permission_classes = [EsAdministrador]


class PerfilUsuarioViewSet(viewsets.ModelViewSet):
    queryset = PerfilUsuario.objects.select_related('usuario').all()
    serializer_class = PerfilUsuarioSerializer
    permission_classes = [EsAdministrador]


class PedidoViewSet(viewsets.ModelViewSet):
    serializer_class = PedidoSerializer
    permission_classes = [AdminMeseroOClientePedidos]

    def get_queryset(self):
        pedidos = Pedido.objects.select_related(
            'cliente', 'usuario'
        ).prefetch_related(
            'detalles__producto'
        )

        if self.request.user.is_staff:
            return pedidos

        if self.request.user.perfil.rol == 'MESERO':
            return pedidos

        if self.request.user.perfil.rol == 'CLIENTE':
            return pedidos.filter(usuario=self.request.user)

        return pedidos.none()


class PreparacionViewSet(viewsets.ModelViewSet):
    queryset = Preparacion.objects.select_related('pedido').all()
    serializer_class = PreparacionSerializer
    permission_classes = [AdminOCocina]


class InventarioViewSet(viewsets.ModelViewSet):
    queryset = Inventario.objects.all()
    serializer_class = InventarioSerializer
    permission_classes = [EsAdministrador]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            from rest_framework.exceptions import APIException

            class ConflictoRelacion(APIException):
                status_code = status.HTTP_409_CONFLICT
                default_detail = 'No se puede eliminar este elemento porque tiene movimientos de inventario relacionados.'
                default_code = 'conflicto_relacion'

            raise ConflictoRelacion()


class MovimientoInventarioViewSet(viewsets.ModelViewSet):
    queryset = MovimientoInventario.objects.select_related(
        'producto'
    ).all()
    serializer_class = MovimientoInventarioSerializer
    permission_classes = [EsAdministrador]


class VentaViewSet(viewsets.ModelViewSet):
    queryset = Venta.objects.select_related('pedido').all()
    serializer_class = VentaSerializer
    permission_classes = [EsAdministrador]

    def destroy(self, request, *args, **kwargs):
        instancia = self.get_object()

        try:
            instancia.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

        except ProtectedError:
            return Response(
                {
                    "error": "No se puede eliminar esta venta porque tiene pagos asociados."
                },
                status=status.HTTP_409_CONFLICT
            )

class PagoViewSet(viewsets.ModelViewSet):
    queryset = Pago.objects.select_related('venta').all()
    serializer_class = PagoSerializer
    permission_classes = [EsAdministrador]


class ReporteViewSet(viewsets.ModelViewSet):
    queryset = Reporte.objects.select_related('generado_por').all()
    serializer_class = ReporteSerializer
    permission_classes = [EsAdministrador]

    def perform_create(self, serializer):
        serializer.save(generado_por=self.request.user)

from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny
from .serializers import RegistroClienteSerializer


class RegistroClienteView(CreateAPIView):
    serializer_class = RegistroClienteSerializer
    permission_classes = [AllowAny]



