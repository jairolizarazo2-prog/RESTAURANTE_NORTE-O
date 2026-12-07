from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    CategoriaViewSet,
    ProductoViewSet,
    ClienteViewSet,
    UsuarioViewSet,
    PerfilUsuarioViewSet,
    PedidoViewSet,
    PreparacionViewSet,
    InventarioViewSet,
    MovimientoInventarioViewSet,
    VentaViewSet,
    PagoViewSet,
    ReporteViewSet,
    RegistroClienteView,
)

router = DefaultRouter()

router.register(r'categorias', CategoriaViewSet, basename='categoria')
router.register(r'productos', ProductoViewSet, basename='producto')
router.register(r'clientes', ClienteViewSet, basename='cliente')
router.register(r'usuarios', UsuarioViewSet, basename='usuario')
router.register(r'perfiles', PerfilUsuarioViewSet, basename='perfil')
router.register(r'pedidos', PedidoViewSet, basename='pedido')
router.register(r'cocina', PreparacionViewSet, basename='cocina')
router.register(r'inventario', InventarioViewSet, basename='inventario')
router.register(r'movimientos-inventario', MovimientoInventarioViewSet, basename='movimiento-inventario')
router.register(r'ventas', VentaViewSet, basename='venta')
router.register(r'pagos', PagoViewSet, basename='pago')
router.register(r'reportes', ReporteViewSet, basename='reporte')

urlpatterns = [
    path('registro/', RegistroClienteView.as_view(), name='registro-cliente'),
] + router.urls
