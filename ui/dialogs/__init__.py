"""
Paquete de diálogos modales emergentes (Toplevels).
"""
from ui.dialogs.prospecto_modal import (
    abrir_modal_prospecto,
    abrir_modal_estado_prospecto,
    abrir_modal_seguimiento,
    abrir_modal_agenda_hoy,
    abrir_modal_scoring,
    abrir_modal_enviar_papelera,
)
from ui.dialogs.cliente_modal import (
    abrir_modal_editar_cliente,
    abrir_modal_historial_cursos,
)
from ui.dialogs.venta_modal import abrir_modal_nueva_venta
from ui.dialogs.curso_modal import abrir_modal_curso
from ui.dialogs.usuario_modal import (
    abrir_modal_usuario,
    abrir_modal_meta_general,
)

__all__ = [
    'abrir_modal_prospecto',
    'abrir_modal_estado_prospecto',
    'abrir_modal_seguimiento',
    'abrir_modal_agenda_hoy',
    'abrir_modal_scoring',
    'abrir_modal_enviar_papelera',
    'abrir_modal_editar_cliente',
    'abrir_modal_historial_cursos',
    'abrir_modal_nueva_venta',
    'abrir_modal_curso',
    'abrir_modal_usuario',
    'abrir_modal_meta_general',
]

