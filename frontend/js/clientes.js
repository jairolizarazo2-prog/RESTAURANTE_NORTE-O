document.addEventListener('DOMContentLoaded', function () {
    const checkbox = document.getElementById('id_crear_cuenta');
    const datosCuenta = document.getElementById('datos-cuenta');

    if (checkbox && datosCuenta) {
        function actualizarCuenta() {
            datosCuenta.style.display = checkbox.checked ? 'block' : 'none';
        }

        checkbox.addEventListener('change', actualizarCuenta);
        actualizarCuenta();
    }
});
