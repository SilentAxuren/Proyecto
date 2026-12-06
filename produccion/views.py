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

def simulador_dss_produccion(request):
    recomendacion = None
    escenario_activo = None
    humedad_ingresada = None
    dias_estimados = None

    if request.method == 'POST':
        # Capturamos el supuesto dinámico que el usuario modifica en la pantalla
        humedad_ingresada = float(request.POST.get('humedad', 65.0))
        estacion = request.POST.get('estacion', 'seca')

        # Algoritmo DSS con análisis de sensibilidad según supuestos de cultivo
        if estacion == 'seca' and humedad_ingresada < 60.0:
            recomendacion = "⚠️ Riesgo Alto - Postergar Cultivo (Requiere sistema de riego suplementario)"
            escenario_activo = "Escenario A: Déficit Hídrico"
            dias_estimados = 120
        elif estacion == 'lluviosa' or humedad_ingresada >= 60.0:
            recomendacion = "✅ Recomendado para Siembra Óptima (Condiciones ideales de humedad)"
            escenario_activo = "Escenario B: Producción Favorable"
            dias_estimados = 90
        else:
            recomendacion = "🔍 Condición Moderada - Evaluar Lote Específico"
            escenario_activo = "Escenario C: Transición"
            dias_estimados = 105

    contexto = {
        'recomendacion': recomendacion,
        'escenario_activo': escenario_activo,
        'humedad_ingresada': humedad_ingresada,
        'dias_estimados': dias_estimados,
    }
    return render(request, 'produccion/dss_simulador.html', contexto)