from django.contrib import admin
from django.urls import path, include
from . import views


urlpatterns = [
    path('admin/', admin.site.urls),

    # Página principal
    path('', views.inicio, name='inicio'),

    # Módulos del restaurante
    path('categorias/', include('categorias.urls')),
    path('productos/', include('productos.urls')),
    path('clientes/', include('clientes.urls')),
]