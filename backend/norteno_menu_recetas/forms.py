from django import forms
from django.forms import inlineformset_factory
from .models import Receta, IngredienteReceta
from productos.models import Producto
from inventario.models import Inventario


class RecetaForm(forms.ModelForm):
    class Meta:
        model = Receta
        fields = ['producto', 'instrucciones', 'activa']
        widgets = {
            'instrucciones': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['producto'].queryset = Producto.objects.filter(estado=True)


class IngredienteRecetaForm(forms.ModelForm):
    class Meta:
        model = IngredienteReceta
        fields = ['insumo', 'cantidad']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['insumo'].queryset = Inventario.objects.filter(estado=True)


IngredienteRecetaFormSet = inlineformset_factory(
    Receta,
    IngredienteReceta,
    form=IngredienteRecetaForm,
    extra=1,
    can_delete=True
)
