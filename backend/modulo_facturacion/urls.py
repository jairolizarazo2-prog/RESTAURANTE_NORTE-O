from django.urls import path
from . import views

urlpatterns = [
    path('', views.panel_facturacion, name='panel_facturacion'),
    path(
        'confirmar/',
        views.confirmar_facturacion,
        name='confirmar_facturacion'
    ),
]
