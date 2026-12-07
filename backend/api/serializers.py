from rest_framework import serializers
from django.contrib.auth.models import User

from categorias.models import Categoria
from productos.models import Producto
from clientes.models import Cliente
from usuarios.models import PerfilUsuario
from pedidos.models import Pedido, DetallePedido
from cocina.models import Preparacion
from inventario.models import Inventario, MovimientoInventario
from ventas.models import Venta
from pagos.models import Pago
from reportes.models import Reporte


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = '__all__'
        read_only_fields = ['id', 'fecha_creacion']


class ProductoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(
        source='categoria.nombre',
        read_only=True
    )

    class Meta:
        model = Producto
        fields = '__all__'
        read_only_fields = ['id', 'fecha_creacion']


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = '__all__'
        read_only_fields = ['id', 'fecha_registro']


class UsuarioSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=False
    )

    class Meta:
        model = User
        fields = [
            'id', 'username', 'first_name',
            'last_name', 'email', 'password', 'is_active'
        ]
        read_only_fields = ['id']

    def create(self, validated_data):
        password = validated_data.pop('password')
        usuario = User(**validated_data)
        usuario.set_password(password)
        usuario.save()
        return usuario

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)

        for atributo, valor in validated_data.items():
            setattr(instance, atributo, valor)

        if password:
            instance.set_password(password)

        instance.save()
        return instance


class PerfilUsuarioSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        source='usuario.username',
        read_only=True
    )

    class Meta:
        model = PerfilUsuario
        fields = '__all__'
        read_only_fields = ['id', 'fecha_creacion']


class DetallePedidoSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.SerializerMethodField()

    def get_producto_nombre(self, obj):
        return obj.nombre_producto_historico or (
            obj.producto.nombre if obj.producto else 'Producto eliminado'
        )

    subtotal = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = DetallePedido
        fields = [
            'id', 'producto', 'producto_nombre',
            'cantidad', 'precio_unitario', 'subtotal'
        ]
        read_only_fields = ['id', 'precio_unitario', 'subtotal']


class PedidoSerializer(serializers.ModelSerializer):
    detalles = DetallePedidoSerializer(many=True)
    total = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = Pedido
        fields = [
            'id', 'cliente', 'usuario', 'fecha_pedido',
            'estado', 'observaciones', 'detalles', 'total'
        ]
        read_only_fields = [
            'id', 'usuario', 'fecha_pedido', 'estado', 'total'
        ]

    def create(self, validated_data):
        from django.db import transaction

        detalles_data = validated_data.pop('detalles')
        usuario = self.context['request'].user

        with transaction.atomic():
            pedido = Pedido.objects.create(
                usuario=usuario,
                **validated_data
            )

            for detalle_data in detalles_data:
                producto = detalle_data['producto']

                DetallePedido.objects.create(
                    pedido=pedido,
                    producto=producto,
                    cantidad=detalle_data['cantidad'],
                    precio_unitario=producto.precio,
                    nombre_producto_historico=producto.nombre
                )

            Preparacion.objects.create(
                pedido=pedido,
                estado='PENDIENTE',
                observaciones=pedido.observaciones
            )

        return pedido

    def update(self, instance, validated_data):
        from django.db import transaction

        detalles_data = validated_data.pop('detalles', None)

        with transaction.atomic():
            instance.observaciones = validated_data.get(
                'observaciones', instance.observaciones
            )
            instance.save(update_fields=['observaciones'])

            if detalles_data is not None:
                instance.detalles.all().delete()

                for detalle_data in detalles_data:
                    producto = detalle_data['producto']

                    DetallePedido.objects.create(
                        pedido=instance,
                        producto=producto,
                        cantidad=detalle_data['cantidad'],
                        precio_unitario=producto.precio,
                        nombre_producto_historico=producto.nombre
                    )

        return instance
class PreparacionSerializer(serializers.ModelSerializer):
    numero_pedido = serializers.IntegerField(
        source='pedido.id',
        read_only=True
    )

    class Meta:
        model = Preparacion
        fields = '__all__'
        read_only_fields = [
            'id', 'fecha_inicio', 'fecha_finalizacion'
        ]


class InventarioSerializer(serializers.ModelSerializer):
    stock_bajo = serializers.BooleanField(read_only=True)

    class Meta:
        model = Inventario
        fields = '__all__'
        read_only_fields = ['id', 'fecha_actualizacion']


class MovimientoInventarioSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(
        source='producto.nombre',
        read_only=True
    )

    class Meta:
        model = MovimientoInventario
        fields = '__all__'
        read_only_fields = ['id', 'fecha']


class VentaSerializer(serializers.ModelSerializer):
    numero_pedido = serializers.IntegerField(
        source='pedido.id',
        read_only=True
    )

    class Meta:
        model = Venta
        fields = '__all__'
        read_only_fields = [
            'id', 'fecha_venta', 'subtotal', 'total', 'estado'
        ]


class PagoSerializer(serializers.ModelSerializer):
    numero_venta = serializers.IntegerField(
        source='venta.id',
        read_only=True
    )

    class Meta:
        model = Pago
        fields = '__all__'
        read_only_fields = ['id', 'fecha_pago']

    def validate(self, attrs):
        venta = attrs.get(
            'venta',
            getattr(self.instance, 'venta', None)
        )
        valor = attrs.get(
            'valor',
            getattr(self.instance, 'valor', None)
        )

        if venta and valor is not None and valor > venta.total:
            raise serializers.ValidationError({
                'valor': 'El pago no puede superar el total de la venta.'
            })

        return attrs


class ReporteSerializer(serializers.ModelSerializer):
    usuario_nombre = serializers.CharField(
        source='generado_por.username',
        read_only=True
    )

    class Meta:
        model = Reporte
        fields = '__all__'
        read_only_fields = [
            'id', 'generado_por', 'fecha_generacion'
        ]

class RegistroClienteSerializer(serializers.ModelSerializer):
    telefono = serializers.CharField(
        write_only=True,
        required=True
    )

    password = serializers.CharField(
        write_only=True,
        required=True,
        min_length=8
    )

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'first_name',
            'last_name',
            'email',
            'telefono',
            'password'
        ]
        read_only_fields = ['id']

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                'Este correo electrónico ya está registrado.'
            )
        return value

    def validate_password(self, value):
        from django.contrib.auth.password_validation import validate_password
        validate_password(value)
        return value

    def create(self, validated_data):
        telefono = validated_data.pop('telefono')
        password = validated_data.pop('password')

        usuario = User(**validated_data)
        usuario.set_password(password)
        usuario.is_staff = False
        usuario.is_superuser = False
        usuario.save()

        PerfilUsuario.objects.update_or_create(
            usuario=usuario,
            defaults={
                'rol': 'CLIENTE',
                'telefono': telefono
            }
        )

        return usuario



