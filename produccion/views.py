from inventarios.models import LoteProductoTerminado # Importar modelo de inventarios
from .models import CicloCultivo

from django.shortcuts import render
from .models import ControlCalidad

def registrar_cosecha(request, ciclo_id):
    cultivo = CicloCultivo.objects.get(id=ciclo_id)
    # Lógica TPS de recolección
    cultivo.estado = "Cosechado"
    cultivo.save()

    # Efecto verificable automático en Inventarios (crea el lote vinculado)
    LoteProductoTerminado.objects.create(
        variedad=cultivo.variedad.nombre_flor,
        cantidad_unidades=1000,  # Valor de ejemplo o calculado según rendimiento
        id_transaccion_origen=f"PROD-CICLO-{cultivo.id}" # Vínculo explícito de origen
    )


def panel_mis_produccion(request):
    # Obtener todos los controles de calidad registrados
    controles = ControlCalidad.objects.all()
    total_evaluados = controles.count()
    
    if total_evaluados > 0:
        # Contar los que pasaron el estándar de exportación
        aprobados = controles.filter(aprobado_exportacion=True).count()
        # Fórmula del indicador MIS
        porcentaje_exportacion = round((aprobados / total_evaluados) * 100, 2)
    else:
        porcentaje_exportacion = 0.0

    contexto = {
        'titulo_indicador': 'Porcentaje de Calidad de Exportación',
        'formula': '(Total de lotes aprobados / Total de lotes evaluados) * 100',
        'periodo': 'Mensual / Por temporada de corte',
        'pregunta_gestion': '¿Qué porcentaje de nuestra producción agrícola cumple efectivamente con los estándares internacionales de exportación en el período actual?',
        'valor_kpi': porcentaje_exportacion,
        'total_evaluados': total_evaluados,
    }
    
    return render(request, 'produccion/mis_panel.html', contexto)
