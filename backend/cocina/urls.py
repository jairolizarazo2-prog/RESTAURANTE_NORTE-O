from django.urls import path
from . import views

urlpatterns = [
    path('', views.panel_cocina, name='panel_cocina'),
    path('iniciar/<int:pk>/', views.iniciar_preparacion, name='iniciar_preparacion'),
    path('listo/<int:pk>/', views.marcar_listo, name='marcar_listo'),
    path('entregado/<int:pk>/', views.marcar_entregado, name='marcar_entregado'),
    path('historial/', views.historial_cocina, name='historial_cocina'),
]