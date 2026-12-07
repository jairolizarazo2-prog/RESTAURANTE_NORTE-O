from django.urls import path
from . import views

app_name = 'recetas'

urlpatterns = [
    path('', views.lista_recetas, name='lista'),
    path('crear/', views.crear_receta, name='crear'),
    path('editar/<int:pk>/', views.editar_receta, name='editar'),
    path('eliminar/<int:pk>/', views.eliminar_receta, name='eliminar'),
]
