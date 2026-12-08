document.addEventListener('DOMContentLoaded', function () {
    const buscador = document.getElementById('buscarProducto');
    const productos = document.querySelectorAll('.producto-item');
    const sinResultados = document.getElementById('sinResultados');

    if (!buscador || !sinResultados) return;

    buscador.addEventListener('input', function () {
        const texto = this.value.toLowerCase().trim();
        let encontrados = 0;

        productos.forEach(function (elemento) {
            const nombre = elemento.innerText.toLowerCase();
            const coincide = nombre.includes(texto);

            elemento.style.display = coincide ? '' : 'none';

            if (coincide) encontrados++;
        });

        sinResultados.style.display = encontrados === 0 ? 'block' : 'none';
    });
});
