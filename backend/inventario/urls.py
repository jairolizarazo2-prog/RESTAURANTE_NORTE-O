from django.urls import path
from . import views

app_name = 'inventario'

urlpatterns = [
    path('', views.lista_inventario, name='lista'),
    path('crear/', views.crear_inventario, name='crear'),
    path('editar/<int:pk>/', views.editar_inventario, name='editar'),
    path('eliminar/<int:pk>/', views.eliminar_inventario, name='eliminar'),

    path('movimientos/', views.lista_movimientos, name='movimientos'),
    path('movimientos/crear/', views.crear_movimiento, name='crear_movimiento'),  
]