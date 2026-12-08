from django.contrib import admin
from django.urls import path, include
from . import views
from usuarios.views import LoginPorRolView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Autenticacion
    path('accounts/login/', LoginPorRolView.as_view(), name='login'),
    path('accounts/', include('django.contrib.auth.urls')),

    # Pagina principal
    path('', views.inicio, name='inicio'),
    path('panel-administrativo/', views.panel_administrativo, name='panel_administrativo'),

    # Modulos del restaurante
    path('categorias/', include('categorias.urls')),
    path('productos/', include('productos.urls')),
    path('clientes/', include('clientes.urls')),
    path('pedidos/', include('pedidos.urls')),
    path('cocina/', include('cocina.urls')),
    path('recetas/', include('norteno_menu_recetas.urls')),
    path('inventario/', include('inventario.urls')),
    path('ventas/', include('ventas.urls')),
    path('pagos/', include('pagos.urls')),
    path('facturacion/', include('modulo_facturacion.urls')),
    path('reportes/', include('reportes.urls')),

    # API REST
    path('api/', include('api.urls')),
]


# Archivos multimedia
from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
