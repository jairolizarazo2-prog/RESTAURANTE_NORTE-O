document.addEventListener('DOMContentLoaded', function () {
    const datosPedidos = document.getElementById('pedidos-data');
    const pedidoSelect = document.getElementById('id_pedido');
    const clienteInput = document.getElementById('id_cliente_pedido');
    const subtotalInput = document.getElementById('id_subtotal');
    const descuentoInput = document.getElementById('id_descuento');
    const totalInput = document.getElementById('id_total');

    if (!datosPedidos || !pedidoSelect || !clienteInput ||
        !subtotalInput || !descuentoInput || !totalInput) {
        return;
    }

    const pedidos = JSON.parse(datosPedidos.textContent);

    function calcularVenta() {
        const pedido = pedidos.find(
            p => String(p.id) === pedidoSelect.value
        );

        if (!pedido) {
            clienteInput.value = '';
            subtotalInput.value = '0.00';
            totalInput.value = '0.00';
            return;
        }

        const subtotal = Number(pedido.total) || 0;
        const descuento = Math.max(0, Number(descuentoInput.value) || 0);

        clienteInput.value = pedido.cliente;
        subtotalInput.value = subtotal.toFixed(2);
        totalInput.value = Math.max(0, subtotal - descuento).toFixed(2);
    }

    pedidoSelect.addEventListener('change', calcularVenta);
    descuentoInput.addEventListener('input', calcularVenta);

    calcularVenta();
});
