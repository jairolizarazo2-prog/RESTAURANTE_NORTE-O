document.addEventListener('DOMContentLoaded', function () {
    const metodo = document.getElementById('metodo_pago');
    const referencia = document.getElementById('referencia');
    const informacion = document.getElementById('informacion_pago');
    const campoReferencia = document.getElementById('campo_referencia');

    if (!metodo || !referencia || !informacion || !campoReferencia) return;

    function actualizarMetodo() {
        const valor = metodo.value;
        referencia.required = false;

        if (valor === 'TRANSFERENCIA') {
            informacion.textContent = 'Realiza la transferencia y registra el número de referencia para que el restaurante pueda verificarla.';
            referencia.required = true;
            campoReferencia.style.display = 'block';
        }
        else if (valor === 'NEQUI') {
            informacion.textContent = 'Realiza el pago por Nequi y registra la referencia de la transacción.';
            referencia.required = true;
            campoReferencia.style.display = 'block';
        }
        else if (valor === 'DAVIPLATA') {
            informacion.textContent = 'Realiza el pago por Daviplata y registra la referencia de la transacción.';
            referencia.required = true;
            campoReferencia.style.display = 'block';
        }
        else if (valor === 'EFECTIVO') {
            informacion.textContent = 'Seleccionaste efectivo. El restaurante deberá confirmar la recepción del dinero.';
            campoReferencia.style.display = 'none';
            referencia.value = '';
        }
        else if (valor === 'TARJETA') {
            informacion.textContent = 'El pago con tarjeta requiere una pasarela de pagos. Esta solicitud no realiza un cobro automático.';
            campoReferencia.style.display = 'none';
            referencia.value = '';
        }
        else {
            informacion.textContent = 'Selecciona un método para conocer las instrucciones.';
            campoReferencia.style.display = 'block';
        }
    }

    metodo.addEventListener('change', actualizarMetodo);
    actualizarMetodo();
});
