from django.urls import path
from . import views

app_name = 'pagos'

urlpatterns = [
    path('pagar-pedido/<int:pedido_id>/', views.pagar_pedido_cliente, name='pagar_pedido_cliente'),
    path('mis-pagos/', views.mis_pagos, name='mis_pagos'),
    path('cambiar-estado/<int:pk>/<str:estado>/', views.cambiar_estado_pago, name='cambiar_estado'),
    path('panel/', views.panel_pagos, name='panel'),
    path('', views.lista_pagos, name='lista'),
    path('crear/', views.crear_pago, name='crear'),
    path('editar/<int:pk>/', views.editar_pago, name='editar'),
    path('eliminar/<int:pk>/', views.eliminar_pago, name='eliminar'),
]