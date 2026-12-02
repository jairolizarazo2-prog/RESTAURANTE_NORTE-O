from django.urls import path
from . import views

app_name = 'pedidos'

urlpatterns = [

    path('', views.lista_pedidos, name='lista'),

    path('crear/', views.crear_pedido, name='crear'),

    path('<int:pk>/', views.detalle_pedido, name='detalle'),

    path('<int:pk>/editar/', views.editar_pedido, name='editar'),

    path('<int:pk>/cancelar/', views.cancelar_pedido, name='cancelar'),

    path('<int:pk>/estado/', views.cambiar_estado, name='estado'),

]