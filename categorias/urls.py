from django.contrib import admin
from django.urls import path, include
from . import views

app_name = 'categorias'

urlpatterns = [

    # Listar categorías
    path('', views.listar_categorias, name='listar'),

    # Crear categoría
    path('crear/', views.crear_categoria, name='crear'),

    # Consultar detalles
    path('detalle/<int:id>/', views.detalle_categoria, name='detalle'),

    # Editar categoría
    path('editar/<int:id>/', views.editar_categoria, name='editar'),

    # Eliminar categoría
    path('eliminar/<int:id>/', views.eliminar_categoria, name='eliminar'),

]