from django.contrib import admin
from .models import Receta, IngredienteReceta


class IngredienteRecetaInline(admin.TabularInline):
    model = IngredienteReceta
    extra = 1


@admin.register(Receta)
class RecetaAdmin(admin.ModelAdmin):
    list_display = ('producto', 'activa', 'fecha_creacion')
    list_filter = ('activa',)
    search_fields = ('producto__nombre',)
    inlines = [IngredienteRecetaInline]
