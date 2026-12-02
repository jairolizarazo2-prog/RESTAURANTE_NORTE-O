from django.urls import path
from . import views

app_name = 'pagos'

urlpatterns = [
    path('', views.lista_pagos, name='lista'),
    path('crear/', views.crear_pago, name='crear'),
    path('editar/<int:pk>/', views.editar_pago, name='editar'),
    path('eliminar/<int:pk>/', views.eliminar_pago, name='eliminar'),
]