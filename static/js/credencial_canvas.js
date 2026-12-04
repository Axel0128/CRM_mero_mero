/* ============================================================================
   GENERADOR DE CREDENCIAL DIGITAL CORPORATIVA CCIE (PNG 2x + WHATSAPP + TEXTO)
   ============================================================================ */
(function (global) {
    function dibujarRectRedondeado(ctx, x, y, w, h, r) {
        ctx.beginPath();
        ctx.moveTo(x + r, y);
        ctx.arcTo(x + w, y, x + w, y + h, r);
        ctx.arcTo(x + w, y + h, x, y + h, r);
        ctx.arcTo(x, y + h, x, y, r);
        ctx.arcTo(x, y, x + w, y, r);
        ctx.closePath();
    }

    function cargarImagen(url) {
        return new Promise(function (resolve) {
            if (!url) {
                resolve(null);
                return;
            }
            const img = new Image();
            img.crossOrigin = 'anonymous';
            img.onload = function () { resolve(img); };
            img.onerror = function () { resolve(null); };
            img.src = url;
        });
    }

    function textoAjustado(ctx, texto, x, y, maxW, maxLineas, lineHeight) {
        const palabras = String(texto || '').split(/\s+/);
        let linea = '';
        let lineas = [];
        for (let i = 0; i < palabras.length; i++) {
            const prueba = linea ? (linea + ' ' + palabras[i]) : palabras[i];
            if (ctx.measureText(prueba).width > maxW && linea) {
                lineas.push(linea);
                linea = palabras[i];
            } else {
                linea = prueba;
            }
        }
        if (linea) lineas.push(linea);
        if (lineas.length > maxLineas) {
            lineas = lineas.slice(0, maxLineas);
            lineas[maxLineas - 1] = lineas[maxLineas - 1].slice(0, -1) + '…';
        }
        lineas.forEach(function (l, idx) {
            ctx.fillText(l, x, y + idx * lineHeight);
        });
        return lineas.length;
    }

    async function generarCanvasCredencial(datos) {
        const W = 1080;
        const H = 640;
        const canvas = document.createElement('canvas');
        canvas.width = W;
        canvas.height = H;
        const ctx = canvas.getContext('2d');

        // Fondo general blanco con borde redondeado
        ctx.fillStyle = '#F5F6FA';
        ctx.fillRect(0, 0, W, H);

        ctx.save();
        dibujarRectRedondeado(ctx, 20, 20, W - 40, H - 40, 32);
        ctx.clip();

        // Fondo blanco derecho
        ctx.fillStyle = '#FFFFFF';
        ctx.fillRect(20, 20, W - 40, H - 40);

        // Panel izquierdo verde oscuro corporativo CCIE
        const panelW = 385;
        const grad = ctx.createLinearGradient(20, 20, 20, H - 20);
        grad.addColorStop(0, '#0D332B');
        grad.addColorStop(0.55, '#103B32');
        grad.addColorStop(1, '#1E5447');
        ctx.fillStyle = grad;
        ctx.fillRect(20, 20, panelW, H - 40);

        // Círculos decorativos sutiles en panel izquierdo
        ctx.fillStyle = 'rgba(255, 255, 255, 0.05)';
        ctx.beginPath();
        ctx.arc(40, 590, 140, 0, Math.PI * 2);
        ctx.fill();
        ctx.beginPath();
        ctx.arc(385, 70, 95, 0, Math.PI * 2);
        ctx.fill();

        // Logo geométrico CCIE (cubo isométrico)
        const lx = 56;
        const ly = 54;
        ctx.beginPath();
        ctx.moveTo(lx + 24, ly + 3);
        ctx.lineTo(lx + 44, ly + 14.5);
        ctx.lineTo(lx + 24, ly + 26);
        ctx.lineTo(lx + 4, ly + 14.5);
        ctx.closePath();
        ctx.fillStyle = '#18A066';
        ctx.fill();

        ctx.beginPath();
        ctx.moveTo(lx + 4, ly + 14.5);
        ctx.lineTo(lx + 24, ly + 26);
        ctx.lineTo(lx + 24, ly + 45);
        ctx.lineTo(lx + 4, ly + 33.5);
        ctx.closePath();
        ctx.fillStyle = '#0B6148';
        ctx.fill();

        ctx.beginPath();
        ctx.moveTo(lx + 24, ly + 26);
        ctx.lineTo(lx + 44, ly + 37.5);
        ctx.lineTo(lx + 24, ly + 45);
        ctx.closePath();
        ctx.fillStyle = '#23B876';
        ctx.fill();

        // Texto marca CCIE
        ctx.fillStyle = '#FFFFFF';
        ctx.font = '700 22px "Segoe UI", Arial, sans-serif';
        ctx.fillText('CRM CCIE', lx + 58, ly + 22);
        ctx.fillStyle = 'rgba(255, 255, 255, 0.78)';
        ctx.font = '500 14px "Segoe UI", Arial, sans-serif';
        ctx.fillText('CRM Inmobiliario', lx + 58, ly + 42);

        // Foto circular del usuario (centrada en panel izquierdo)
        const cx = 20 + panelW / 2;
        const cy = 285;
        const radio = 104;

        // Aro exterior
        ctx.beginPath();
        ctx.arc(cx, cy, radio + 8, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(217, 245, 206, 0.22)';
        ctx.fill();

        ctx.beginPath();
        ctx.arc(cx, cy, radio + 3, 0, Math.PI * 2);
        ctx.fillStyle = '#FFFFFF';
        ctx.fill();

        const fotoImg = await cargarImagen(datos.fotoUrl);
        ctx.save();
        ctx.beginPath();
        ctx.arc(cx, cy, radio, 0, Math.PI * 2);
        ctx.clip();

        if (fotoImg) {
            const escala = Math.max((radio * 2) / fotoImg.width, (radio * 2) / fotoImg.height);
            const dw = fotoImg.width * escala;
            const dh = fotoImg.height * escala;
            ctx.drawImage(fotoImg, cx - dw / 2, cy - dh / 2, dw, dh);
        } else {
            ctx.fillStyle = '#649474';
            ctx.fillRect(cx - radio, cy - radio, radio * 2, radio * 2);
            ctx.fillStyle = '#FFFFFF';
            ctx.font = '700 72px "Segoe UI", Arial, sans-serif';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillText(datos.iniciales || 'CC', cx, cy + 4);
            ctx.textAlign = 'left';
            ctx.textBaseline = 'alphabetic';
        }
        ctx.restore();

        // Folio / ID credencial debajo de la foto
        const folio = datos.codigo || 'CCIE-2026';
        ctx.font = '700 16px "Segoe UI", Arial, sans-serif';
        const folioW = ctx.measureText(folio).width + 40;
        dibujarRectRedondeado(ctx, cx - folioW / 2, 428, folioW, 38, 19);
        ctx.fillStyle = 'rgba(255, 255, 255, 0.14)';
        ctx.fill();
        ctx.fillStyle = '#D9F5CE';
        ctx.textAlign = 'center';
        ctx.fillText(folio, cx, 453);

        ctx.fillStyle = 'rgba(255, 255, 255, 0.76)';
        ctx.font = '600 14px "Segoe UI", Arial, sans-serif';
        ctx.fillText('CREDENCIAL CORPORATIVA', cx, 504);
        ctx.textAlign = 'left';

        // ==================== PANEL DERECHO: DATOS DE CONTACTO ====================
        const rx = 20 + panelW + 48;
        const maxTextoW = W - 20 - rx - 36;

        // Etiqueta superior
        ctx.fillStyle = '#649474';
        ctx.font = '700 15px "Segoe UI", Arial, sans-serif';
        ctx.fillText('CCIE', rx, 82);

        // Nombre completo
        ctx.fillStyle = '#11151C';
        ctx.font = '800 38px "Segoe UI", Arial, sans-serif';
        const lineasNombre = textoAjustado(ctx, datos.nombre || 'Usuario CCIE', rx, 134, maxTextoW, 2, 44);

        // Pill del puesto
        const puestoY = 134 + (lineasNombre - 1) * 44 + 22;
        const puestoTexto = datos.puesto || 'Colaborador CCIE';
        ctx.font = '700 18px "Segoe UI", Arial, sans-serif';
        const puestoW = Math.min(maxTextoW, ctx.measureText(puestoTexto).width + 36);
        dibujarRectRedondeado(ctx, rx, puestoY, puestoW, 38, 19);
        ctx.fillStyle = '#D9F5CE';
        ctx.fill();
        ctx.fillStyle = '#086B0C';
        ctx.fillText(puestoTexto, rx + 18, puestoY + 25);

        // Línea divisora
        const divY = puestoY + 62;
        ctx.fillStyle = '#DFE3E8';
        ctx.fillRect(rx, divY, maxTextoW, 2);

        // Filas de contacto (Número directo, Teléfono empresa, Correo)
        const filas = [
            { etiqueta: 'TELÉFONO DIRECTO', valor: datos.telefono || 'No registrado', icono: 'TEL' },
            { etiqueta: 'TELÉFONO DE LA EMPRESA', valor: datos.telefonoEmpresa || 'No registrado', icono: 'EMP' },
            { etiqueta: 'CORREO ELECTRÓNICO', valor: datos.email || 'No registrado', icono: 'MAIL' }
        ];

        let fy = divY + 34;
        filas.forEach(function (f) {
            // Caja del ícono
            dibujarRectRedondeado(ctx, rx, fy, 52, 52, 14);
            ctx.fillStyle = '#E7F3E7';
            ctx.fill();

            ctx.fillStyle = '#086B0C';
            ctx.font = '700 13px "Segoe UI", Arial, sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText(f.icono, rx + 26, fy + 31);
            ctx.textAlign = 'left';

            ctx.fillStyle = '#62676D';
            ctx.font = '600 13px "Segoe UI", Arial, sans-serif';
            ctx.fillText(f.etiqueta, rx + 68, fy + 18);

            ctx.fillStyle = '#11151C';
            ctx.font = '700 22px "Segoe UI", Arial, sans-serif';
            textoAjustado(ctx, f.valor, rx + 68, fy + 46, maxTextoW - 72, 1, 26);

            fy += 76;
        });

        // Franja inferior derecha
        ctx.fillStyle = '#E7F3E7';
        ctx.fillRect(20 + panelW, H - 72, W - 40 - panelW, 52);
        ctx.fillStyle = '#103B32';
        ctx.font = '600 15px "Segoe UI", Arial, sans-serif';
        ctx.fillText('Credencial', rx, H - 40);
        ctx.textAlign = 'right';
        ctx.fillText('CRM Inmobiliario CCIE', W - 56, H - 40);
        ctx.textAlign = 'left';

        ctx.restore();

        // Borde suave alrededor de la credencial
        dibujarRectRedondeado(ctx, 20, 20, W - 40, H - 40, 32);
        ctx.strokeStyle = '#DFE3E8';
        ctx.lineWidth = 2;
        ctx.stroke();

        return canvas;
    }

    function armarTextoCredencial(datos) {
        const lineas = [
            '*Credencial Corporativa - CCIE*',
            'Nombre: *' + (datos.nombre || '') + '*',
            'Puesto: ' + (datos.puesto || ''),
            'Tel. directo: ' + (datos.telefono || 'No registrado'),
            'Tel. empresa: ' + (datos.telefonoEmpresa || 'No registrado'),
            'Correo: ' + (datos.email || '')
        ];
        if (datos.urlPublica) {
            lineas.push('Tarjeta digital: ' + datos.urlPublica);
        }
        return lineas.join('\n');
    }

    async function descargarPNG(datos) {
        const canvas = await generarCanvasCredencial(datos);
        const enlace = document.createElement('a');
        const nombreLimpio = (datos.nombre || 'Usuario').replace(/[^\w\-]+/g, '_');
        enlace.download = 'Credencial_' + nombreLimpio + '.png';
        enlace.href = canvas.toDataURL('image/png');
        enlace.click();
    }

    function abrirWhatsApp(datos) {
        const texto = encodeURIComponent(armarTextoCredencial(datos));
        window.open('https://wa.me/?text=' + texto, '_blank', 'noopener');
    }

    function copiarTexto(datos) {
        const plano = armarTextoCredencial(datos).replace(/\*/g, '');
        return navigator.clipboard.writeText(plano);
    }

    global.CredencialCCIE = {
        generarCanvasCredencial: generarCanvasCredencial,
        descargarPNG: descargarPNG,
        abrirWhatsApp: abrirWhatsApp,
        copiarTexto: copiarTexto,
        armarTextoCredencial: armarTextoCredencial
    };
})(window);
