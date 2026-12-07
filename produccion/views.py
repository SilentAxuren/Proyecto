import uuid
from datetime import datetime

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from inventarios.models import LoteProductoTerminado
from inventarios.services import consumir_desde_modulo_externo, recibir_cosecha_produccion

from . import logic
from .forms import (CalidadForm, CosechaForm, DSSForm, ParcelaForm, RiegoForm,
                    SiembraForm, VariedadForm)
from .models import (CicloCultivo, ControlCalidad, Parcela, RegistroRiego,
                     VariedadFlor)


# ------------------------------------------------------------------ Panel
def dashboard(request):
    ciclos = list(CicloCultivo.objects.order_by("-fecha_siembra"))
    resumen = {
        "total": len(ciclos),
        "en_crecimiento": sum(1 for c in ciclos if c.estado == CicloCultivo.ESTADO_CRECIMIENTO),
        "pendientes_calidad": sum(1 for c in ciclos if c.estado == CicloCultivo.ESTADO_COSECHADO),
        "en_inventario": sum(1 for c in ciclos if c.estado == CicloCultivo.ESTADO_EN_INVENTARIO),
        "descartados": sum(1 for c in ciclos if c.estado == CicloCultivo.ESTADO_DESCARTADO),
    }
    return render(request, "produccion/dashboard.html", {
        "ciclos": ciclos,
        "resumen": resumen,
        "parcelas": Parcela.objects.count(),
        "variedades": VariedadFlor.objects.count(),
        "CRECIMIENTO": CicloCultivo.ESTADO_CRECIMIENTO,
        "COSECHADO": CicloCultivo.ESTADO_COSECHADO,
    })


# ------------------------------------------------------------ Catálogos
def parcelas(request):
    if request.method == "POST":
        form = ParcelaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Parcela registrada correctamente.")
            return redirect("produccion_parcelas")
        messages.error(request, "No se pudo guardar la parcela. Revisa los datos marcados.")
    else:
        form = ParcelaForm()
    return render(request, "produccion/catalogo.html", {
        "titulo": "Parcelas e invernaderos", "icono": "ti-map-pin", "form": form,
        "columnas": ["Nombre", "Ubicación", "Tamaño (m²)"],
        "filas": [[p.nombre, p.ubicacion, p.tamano_m2] for p in Parcela.objects.all()],
    })


def variedades(request):
    if request.method == "POST":
        form = VariedadForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Variedad registrada correctamente.")
            return redirect("produccion_variedades")
        messages.error(request, "No se pudo guardar la variedad. Revisa los datos marcados.")
    else:
        form = VariedadForm()
    return render(request, "produccion/catalogo.html", {
        "titulo": "Variedades de flor", "icono": "ti-flower", "form": form,
        "columnas": ["Flor", "Días hasta cosecha", "Humedad óptima (%)"],
        "filas": [[v.nombre_flor, v.tiempo_estimado_cosecha_dias, v.humedad_optima]
                  for v in VariedadFlor.objects.all()],
    })


# ------------------------------------------------- TPS: siembra y riego
def registrar_siembra(request):
    """TPS de siembra. Si consume un insumo, descuenta stock en Inventarios.

    Si Inventarios rechaza la operación (insumo inexistente o stock insuficiente)
    NO se crea el ciclo de cultivo: es la ruta de excepción de la siembra.
    """
    if request.method == "POST":
        form = SiembraForm(request.POST)
        if form.is_valid():
            id_transaccion = f"PROD-SIEMBRA-{uuid.uuid4().hex[:8].upper()}"
            codigo = (form.cleaned_data.get("codigo_insumo") or "").strip().upper()
            cantidad = form.cleaned_data.get("cantidad_insumo")
            try:
                if codigo and cantidad:
                    consumir_desde_modulo_externo(codigo, cantidad, id_transaccion, modulo="PRODUCCION")
            except ValueError as e:
                messages.error(request, f"Siembra rechazada por Inventarios: {e}")
            except Exception as e:
                messages.error(request, f"No se pudo contactar a Inventarios: {e}")
            else:
                ciclo = form.save(commit=False)
                ciclo.estado = CicloCultivo.ESTADO_CRECIMIENTO
                ciclo.id_transaccion_siembra = id_transaccion
                ciclo.save()
                extra = f" Insumo {codigo} descontado de Inventarios." if codigo and cantidad else ""
                messages.success(request, f"Siembra registrada ({id_transaccion}).{extra}")
                return redirect("produccion_detalle", ciclo_id=ciclo.pk)
        else:
            messages.error(request, "No se pudo registrar la siembra. Revisa los datos marcados.")
    else:
        form = SiembraForm(initial={"fecha_siembra": timezone.localdate()})
    return render(request, "produccion/formulario.html", {
        "titulo": "Registrar siembra (TPS)", "icono": "ti-seeding", "form": form,
        "ayuda": "Opcionalmente descuenta semillas o fertilizante del inventario. "
                 "Si no hay stock suficiente, la siembra se rechaza.",
    })


def detalle_ciclo(request, ciclo_id):
    ciclo = get_object_or_404(CicloCultivo, pk=ciclo_id)
    riegos = RegistroRiego.objects.filter(ciclo=ciclo).order_by("-fecha")
    controles = ControlCalidad.objects.filter(ciclo=ciclo).order_by("-fecha")
    lote = None
    if ciclo.id_transaccion_cosecha:
        lote = LoteProductoTerminado.objects(codigo_lote=ciclo.id_transaccion_cosecha).first()
    return render(request, "produccion/detalle.html", {
        "ciclo": ciclo, "riegos": riegos, "controles": controles, "lote": lote,
        "CRECIMIENTO": CicloCultivo.ESTADO_CRECIMIENTO,
        "COSECHADO": CicloCultivo.ESTADO_COSECHADO,
    })


def registrar_riego(request, ciclo_id):
    ciclo = get_object_or_404(CicloCultivo, pk=ciclo_id)
    if ciclo.estado != CicloCultivo.ESTADO_CRECIMIENTO:
        messages.error(request, "Solo se puede registrar riego en ciclos en crecimiento.")
        return redirect("produccion_detalle", ciclo_id=ciclo.pk)
    if request.method == "POST":
        form = RiegoForm(request.POST)
        if form.is_valid():
            riego = form.save(commit=False)
            riego.ciclo = ciclo
            riego.save()
            ciclo.humedad_promedio = riego.humedad_medida   # el riego actualiza el ciclo
            ciclo.save()
            messages.success(request, f"Riego registrado. Humedad del ciclo actualizada a {riego.humedad_medida}%.")
            return redirect("produccion_detalle", ciclo_id=ciclo.pk)
        messages.error(request, "No se pudo registrar el riego. Revisa los datos marcados.")
    else:
        form = RiegoForm()
    return render(request, "produccion/formulario.html", {
        "titulo": f"Registrar riego — {ciclo}", "icono": "ti-droplet", "form": form,
    })


# ----------------------------------------------- TPS: cosecha y calidad
def registrar_cosecha(request, ciclo_id):
    """TPS de cosecha: deja el lote pendiente de control de calidad."""
    ciclo = get_object_or_404(CicloCultivo, pk=ciclo_id)
    if ciclo.estado != CicloCultivo.ESTADO_CRECIMIENTO:
        messages.error(request, f"El ciclo está en estado '{ciclo.estado}'; no se puede cosechar de nuevo.")
        return redirect("produccion_detalle", ciclo_id=ciclo.pk)
    if request.method == "POST":
        form = CosechaForm(request.POST)
        if form.is_valid():
            if form.cleaned_data["fecha_cosecha"] < ciclo.fecha_siembra:
                form.add_error("fecha_cosecha", "La cosecha no puede ser anterior a la siembra.")
                messages.error(request, "No se pudo registrar la cosecha. Revisa los datos marcados.")
            else:
                ciclo.fecha_cosecha = form.cleaned_data["fecha_cosecha"]
                ciclo.cantidad_tallos_cosechados = form.cleaned_data["cantidad_tallos"]
                ciclo.id_transaccion_cosecha = f"PROD-COS-{ciclo.pk}"
                ciclo.estado = CicloCultivo.ESTADO_COSECHADO
                ciclo.save()
                messages.success(request, "Cosecha registrada. El lote queda pendiente de control de calidad.")
                return redirect("produccion_detalle", ciclo_id=ciclo.pk)
        else:
            messages.error(request, "No se pudo registrar la cosecha. Revisa los datos marcados.")
    else:
        form = CosechaForm()
    return render(request, "produccion/formulario.html", {
        "titulo": f"Registrar cosecha — {ciclo}", "icono": "ti-scissors", "form": form,
    })


def control_calidad(request, ciclo_id):
    """Control de calidad con decisión.

    * Aprobado  -> Inventarios crea el LoteProductoTerminado (efecto entre módulos).
    * Rechazado -> ruta de excepción: el lote se descarta y NO entra a Inventarios.
    """
    ciclo = get_object_or_404(CicloCultivo, pk=ciclo_id)
    if ciclo.estado != CicloCultivo.ESTADO_COSECHADO:
        messages.error(request, "Solo se puede evaluar la calidad de un ciclo cosechado pendiente de control.")
        return redirect("produccion_detalle", ciclo_id=ciclo.pk)

    if request.method == "POST":
        form = CalidadForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            aprobado, motivo = logic.evaluar_calidad(d["longitud_cm"], d["color"], d["forma"])
            if aprobado:
                try:
                    if LoteProductoTerminado.objects(codigo_lote=ciclo.id_transaccion_cosecha).first():
                        raise ValueError("Este lote ya fue ingresado a Inventarios.")
                    recibir_cosecha_produccion(
                        codigo_lote=ciclo.id_transaccion_cosecha,
                        variedad_flor=ciclo.variedad.nombre_flor,
                        cantidad_tallos=ciclo.cantidad_tallos_cosechados,
                        calidad="Exportación",
                        parcela_origen_id=str(ciclo.parcela.pk),
                    )
                except ValueError as e:
                    messages.error(request, f"Inventarios rechazó el ingreso: {e}")
                    return redirect("produccion_detalle", ciclo_id=ciclo.pk)
                except Exception as e:
                    messages.error(request, f"No se pudo contactar a Inventarios: {e}")
                    return redirect("produccion_detalle", ciclo_id=ciclo.pk)
                ciclo.estado = CicloCultivo.ESTADO_EN_INVENTARIO
                mensaje = (f"Lote aprobado para exportación. {ciclo.cantidad_tallos_cosechados} tallos "
                           f"ingresaron a Inventarios con el código {ciclo.id_transaccion_cosecha}.")
                nivel = messages.success
            else:
                ciclo.estado = CicloCultivo.ESTADO_DESCARTADO
                mensaje = f"Lote RECHAZADO y descartado: {motivo}. No ingresa a Inventarios."
                nivel = messages.error
            ControlCalidad.objects.create(
                ciclo=ciclo, longitud_cm=d["longitud_cm"], color=d["color"], forma=d["forma"],
                aprobado_exportacion=aprobado, motivo_rechazo=motivo,
            )
            ciclo.save()
            nivel(request, mensaje)
            return redirect("produccion_detalle", ciclo_id=ciclo.pk)
        messages.error(request, "No se pudo evaluar el lote. Revisa los datos marcados.")
    else:
        form = CalidadForm()
    return render(request, "produccion/formulario.html", {
        "titulo": f"Control de calidad — {ciclo}", "icono": "ti-certificate", "form": form,
        "ayuda": f"Estándar de exportación: longitud mínima {logic.LONGITUD_MINIMA_EXPORTACION_CM:.0f} cm, "
                 "color sin decoloración/manchas y tallo no deforme.",
    })


# ------------------------------------------------------------------ MIS
def _rango_mes(valor):
    """'2026-12' -> (inicio, fin) aware. Si es inválido usa el mes actual."""
    hoy = timezone.localdate()
    try:
        anio, mes = (int(x) for x in valor.split("-"))
        datetime(anio, mes, 1)
    except (ValueError, AttributeError):
        anio, mes = hoy.year, hoy.month
    inicio = datetime(anio, mes, 1)
    fin = datetime(anio + (mes == 12), 1 if mes == 12 else mes + 1, 1)
    return (timezone.make_aware(inicio), timezone.make_aware(fin), f"{anio:04d}-{mes:02d}")


def panel_mis_produccion(request):
    inicio, fin, periodo = _rango_mes(request.GET.get("mes", ""))
    controles = list(ControlCalidad.objects.filter(fecha__gte=inicio, fecha__lt=fin))
    evaluados = len(controles)
    aprobados = sum(1 for c in controles if c.aprobado_exportacion)
    kpi_calidad = logic.porcentaje_exportacion(aprobados, evaluados)

    # KPI 2: rendimiento por parcela = tallos aprobados / m² (solo ciclos aprobados del período)
    por_parcela = {}
    for c in controles:
        if not c.aprobado_exportacion:
            continue
        ciclo = c.ciclo
        fila = por_parcela.setdefault(ciclo.parcela_id, {
            "parcela": ciclo.parcela.nombre, "area": float(ciclo.parcela.tamano_m2), "tallos": 0})
        fila["tallos"] += ciclo.cantidad_tallos_cosechados
    filas = []
    for f in por_parcela.values():
        f["rendimiento"] = logic.rendimiento_por_m2(f["tallos"], f["area"])
        filas.append(f)
    filas.sort(key=lambda f: -f["rendimiento"])
    tallos_total = sum(f["tallos"] for f in filas)
    area_total = sum(f["area"] for f in filas)

    return render(request, "produccion/mis_panel.html", {
        "periodo": periodo,
        "evaluados": evaluados, "aprobados": aprobados, "rechazados": evaluados - aprobados,
        "kpi_calidad": kpi_calidad,
        "kpi_rendimiento": logic.rendimiento_por_m2(tallos_total, area_total),
        "tallos_total": tallos_total, "area_total": area_total,
        "filas": filas,
    })


# ------------------------------------------------------------------ DSS
def _variedades_con_historial():
    """Resume el historial del ERP de cada variedad para el DSS."""
    stats = {}
    for c in ControlCalidad.objects.all():
        ciclo = c.ciclo
        s = stats.setdefault(ciclo.variedad_id, {"eval": 0, "ok": 0, "tallos": 0, "area": 0.0})
        s["eval"] += 1
        if c.aprobado_exportacion:
            s["ok"] += 1
            s["tallos"] += ciclo.cantidad_tallos_cosechados
            s["area"] += float(ciclo.parcela.tamano_m2)
    lista = []
    for v in VariedadFlor.objects.all():
        s = stats.get(v.pk)
        lista.append({
            "nombre": v.nombre_flor,
            "dias_cosecha": v.tiempo_estimado_cosecha_dias,
            "humedad_optima": v.humedad_optima,
            "rendimiento_m2": (s["tallos"] / s["area"]) if s and s["area"] > 0 else None,
            "tasa_exportacion": (s["ok"] / s["eval"]) if s and s["eval"] else None,
        })
    return lista


def simulador_dss_produccion(request):
    """DSS de siembra: compara variedades para una parcela con datos del ERP."""
    variedades_lista = _variedades_con_historial()
    contexto = {"hay_variedades": len(variedades_lista) >= 2, "resultados": None}
    if request.GET:
        form = DSSForm(request.GET)
    else:
        form = DSSForm()
    contexto["form"] = form
    if len(variedades_lista) < 2:
        messages.error(request, "El DSS necesita al menos 2 variedades registradas para compararlas.")
    elif request.GET and form.is_valid():
        d = form.cleaned_data
        area = float(d["parcela"].tamano_m2)
        resultados, recomendada = logic.evaluar_alternativas(
            variedades_lista, area, d["humedad"], d["precio_tallo"], d["dias_disponibles"])
        contexto.update({
            "resultados": resultados, "recomendada": recomendada,
            "parcela": d["parcela"], "area": area,
            "sensibilidad": logic.tabla_sensibilidad(
                variedades_lista, area, d["precio_tallo"], d["dias_disponibles"]),
            "humedad": d["humedad"], "dias": d["dias_disponibles"],
        })
    elif request.GET:
        messages.error(request, "Revisa los supuestos ingresados.")
    return render(request, "produccion/dss_simulador.html", contexto)
