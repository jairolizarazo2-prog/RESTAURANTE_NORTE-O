from django.urls import path
from .....productos.productos.productos import views

app_name = 'productos'

urlpatterns = [
    path('', views.listar_productos, name='listar'),
    path('crear/', views.crear_producto, name='crear'),
    path('detalle/<int:id>/', views.detalle_producto, name='detalle'),
    path('editar/<int:id>/', views.editar_producto, name='editar'),
    path('eliminar/<int:id>/', views.eliminar_producto, name='eliminar'),
]