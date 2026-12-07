from django.urls import path
from . import views

app_name = 'reportes'

urlpatterns = [
    path('', views.panel_reportes, name='panel'),
    path('exportar/excel/', views.exportar_excel, name='exportar_excel'),
    path('exportar/pdf/', views.exportar_pdf, name='exportar_pdf'),

    path('lista/', views.lista_reportes, name='lista'),

    path('crear/', views.crear_reporte, name='crear'),

    path('editar/<int:pk>/', views.editar_reporte, name='editar'),

    path('eliminar/<int:pk>/', views.eliminar_reporte, name='eliminar'),
]
