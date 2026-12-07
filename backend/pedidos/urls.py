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


    path('menu-cliente/', views.menu_cliente, name='menu_cliente'),
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_carrito, name='agregar_carrito'),
    path('carrito/actualizar/<int:producto_id>/', views.actualizar_carrito, name='actualizar_carrito'),
    path('carrito/quitar/<int:producto_id>/', views.quitar_carrito, name='quitar_carrito'),
    path('confirmar-pedido/', views.confirmar_pedido_cliente, name='confirmar_pedido_cliente'),
    path('mis-pedidos/', views.mis_pedidos, name='mis_pedidos'),
    path('mis-pedidos/<int:pk>/', views.detalle_mi_pedido, name='detalle_mi_pedido'),
]