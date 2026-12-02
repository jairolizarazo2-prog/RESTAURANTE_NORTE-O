from django.contrib import admin
from django.urls import path, include
from . import views


urlpatterns = [
    path('admin/', admin.site.urls),

    # Autenticación
    path('accounts/', include('django.contrib.auth.urls')),

    # Página principal
    path('', views.inicio, name='inicio'),

    # Módulos del restaurante
    path('categorias/', include('categorias.urls')),
    path('productos/', include('productos.urls')),
    path('clientes/', include('clientes.urls')),
    path('pedidos/', include('pedidos.urls')),
    path('cocina/', include('cocina.urls')),
    path('inventario/', include('inventario.urls')),
    path('ventas/', include('ventas.urls')),
    path('pagos/', include('pagos.urls')),
    path('reportes/', include('reportes.urls')),
]