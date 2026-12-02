from django.urls import path
from . import views

app_name = 'clientes'

urlpatterns = [
    path('', views.listar_clientes, name='listar'),
    path('crear/', views.crear_cliente, name='crear'),
    path('detalle/<int:id>/', views.detalle_cliente, name='detalle'),
    path('editar/<int:id>/', views.editar_cliente, name='editar'),
    path('eliminar/<int:id>/', views.eliminar_cliente, name='eliminar'),
]