from django.urls import path
from . import views

app_name = 'productos'

urlpatterns = [
    path('', views.listar_productos, name='listar'),
    path('catalogo/', views.catalogo_publico, name='catalogo'),
    path('crear/', views.crear_producto, name='crear'),
    path('detalle/<int:id>/', views.detalle_producto, name='detalle'),
    path('editar/<int:id>/', views.editar_producto, name='editar'),
    path('eliminar/<int:id>/', views.eliminar_producto, name='eliminar'),
    path('categoria/<int:categoria_id>/', views.productos_por_categoria, name='por_categoria'),
]
