"""Reglas de negocio de Producción en Python puro (sin Django ni MongoDB).

Se separan de las vistas para poder probarlas sin base de datos
(ver produccion/tests.py) y para que MIS y DSS usen siempre la misma fórmula.
"""
import math

# ---------------------------------------------------------------- Calidad
LONGITUD_MINIMA_EXPORTACION_CM = 60.0
COLORES_VALIDOS = ["Rojo", "Rosado", "Blanco", "Amarillo", "Naranja"]
COLORES_RECHAZADOS = ["Decolorado", "Manchado"]
FORMAS = ["Recta", "Ligeramente curva", "Deforme"]


def evaluar_calidad(longitud_cm, color, forma):
    """Aplica el estándar de exportación.

    Devuelve (aprobado: bool, motivo: str). El motivo queda vacío si aprueba.
    """
    motivos = []
    if float(longitud_cm) < LONGITUD_MINIMA_EXPORTACION_CM:
        motivos.append(
            f"Longitud {float(longitud_cm):.1f} cm menor al mínimo de "
            f"{LONGITUD_MINIMA_EXPORTACION_CM:.0f} cm"
        )
    if color in COLORES_RECHAZADOS:
        motivos.append(f"Color no apto para exportación ({color})")
    if forma == "Deforme":
        motivos.append("Tallo deforme")
    return (len(motivos) == 0, "; ".join(motivos))


# ---------------------------------------------------------------- MIS
def porcentaje_exportacion(aprobados, evaluados):
    """MIS 1: (lotes aprobados / lotes evaluados) * 100."""
    if evaluados <= 0:
        return 0.0
    return round(aprobados / evaluados * 100, 2)


def rendimiento_por_m2(tallos_aprobados, area_m2):
    """MIS 2: tallos aprobados / m² de parcela cosechada."""
    if area_m2 <= 0:
        return 0.0
    return round(tallos_aprobados / area_m2, 2)


# ---------------------------------------------------------------- DSS
RENDIMIENTO_BASE_M2 = 40.0   # tallos/m² cuando aún no hay historial de la variedad
TASA_EXPORTACION_BASE = 0.80  # 80 % cuando aún no hay controles de calidad
HUMEDAD_OPTIMA_DEFECTO = 70.0
TOLERANCIA_HUMEDAD = 10.0  # ± puntos alrededor de la humedad óptima de la variedad


def factor_humedad(humedad, optima=HUMEDAD_OPTIMA_DEFECTO):
    """Penaliza el rendimiento cuando la humedad se aleja de la óptima de la variedad.

    Dentro de ±10 puntos del óptimo no hay penalización; fuera, se pierde
    1.5 % de rendimiento por cada punto adicional (mínimo 20 %).
    """
    distancia = abs(float(humedad) - float(optima))
    exceso = max(0.0, distancia - TOLERANCIA_HUMEDAD)
    return round(max(0.2, 1 - exceso * 0.015), 3)


def evaluar_alternativas(variedades, area_m2, humedad, precio_tallo, dias_disponibles):
    """Compara variedades de flor para sembrar en una parcela.

    `variedades`: lista de dicts con nombre, dias_cosecha, rendimiento_m2 (o None)
    tasa_exportacion (o None) y humedad_optima calculados con datos históricos del ERP.

    Restricción: la variedad debe cosecharse dentro de `dias_disponibles`.
    Criterio: mayor ingreso esperado = tallos × tasa exportación × precio.

    Devuelve (resultados ordenados, recomendada o None).
    """
    resultados = []
    for v in variedades:
        fh = factor_humedad(humedad, v.get("humedad_optima", HUMEDAD_OPTIMA_DEFECTO))
        usa_base_rend = v.get("rendimiento_m2") is None
        usa_base_tasa = v.get("tasa_exportacion") is None
        rend = RENDIMIENTO_BASE_M2 if usa_base_rend else v["rendimiento_m2"]
        tasa = TASA_EXPORTACION_BASE if usa_base_tasa else v["tasa_exportacion"]
        tallos = rend * float(area_m2) * fh
        ingreso = tallos * tasa * float(precio_tallo)
        viable = v["dias_cosecha"] <= int(dias_disponibles)
        resultados.append({
            "nombre": v["nombre"],
            "dias_cosecha": v["dias_cosecha"],
            "rendimiento_m2": round(rend, 2),
            "tasa_exportacion": round(tasa * 100, 1),
            "factor_humedad": fh,
            "tallos_esperados": int(round(tallos)),
            "ingreso_esperado": round(ingreso, 2),
            "viable": viable,
            "usa_datos_base": usa_base_rend or usa_base_tasa,
            "motivo_no_viable": "" if viable else (
                f"Requiere {v['dias_cosecha']} días y solo hay {int(dias_disponibles)} disponibles"
            ),
        })
    viables = [r for r in resultados if r["viable"]]
    recomendada = max(viables, key=lambda r: r["ingreso_esperado"]) if viables else None
    resultados.sort(key=lambda r: (not r["viable"], -r["ingreso_esperado"]))
    return resultados, recomendada


def tabla_sensibilidad(variedades, area_m2, precio_tallo, dias_disponibles,
                       humedades=(40, 50, 60, 70, 80, 90)):
    """Recomendación para distintos valores de humedad (análisis de sensibilidad)."""
    filas = []
    for h in humedades:
        _, rec = evaluar_alternativas(variedades, area_m2, h, precio_tallo, dias_disponibles)
        filas.append({
            "humedad": h,
            "recomendada": rec["nombre"] if rec else "Ninguna opción viable",
            "ingreso": rec["ingreso_esperado"] if rec else 0.0,
            "tallos": rec["tallos_esperados"] if rec else 0,
        })
    return filas


def redondear_arriba(x):
    return int(math.ceil(x))
