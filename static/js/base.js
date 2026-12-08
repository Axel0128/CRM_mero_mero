// Alterna el estado colapsado/expandido del menú lateral izquierdo
function toggleSidebarCCIE() {
    const sidebar = document.querySelector('.sidebar-ccie');
    if (sidebar) {
        sidebar.classList.toggle('collapsed');
    }
}

// Actualiza en tiempo real la hora (#barraHora) y la fecha (#barraFecha) de la barra inferior
function actualizarBarraInferior() {
    const ahora = new Date();
    const horas = String(ahora.getHours()).padStart(2, '0');
    const minutos = String(ahora.getMinutes()).padStart(2, '0');
    const segundos = String(ahora.getSeconds()).padStart(2, '0');

    const elHora = document.getElementById('barraHora');
    if (elHora) {
        elHora.textContent = `${horas}:${minutos}:${segundos}`;
    }

    const opcionesFecha = {
        weekday: 'short',
        day: 'numeric',
        month: 'long',
        year: 'numeric'
    };
    let textoFecha = ahora.toLocaleDateString('es-MX', opcionesFecha);
    textoFecha = textoFecha.charAt(0).toUpperCase() + textoFecha.slice(1);

    const elFecha = document.getElementById('barraFecha');
    if (elFecha) {
        elFecha.textContent = textoFecha;
    }
}

actualizarBarraInferior();
setInterval(actualizarBarraInferior, 1000);
