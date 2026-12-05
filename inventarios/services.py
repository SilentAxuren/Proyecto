from .models import Insumo, MovimientoInventario, LoteProductoTerminado

def registrar_movimiento_insumo(insumo_id, tipo, cantidad, id_origen, observacion=""):
    insumo = Insumo.objects(id=insumo_id).first()
    if not insumo:
        raise ValueError("El insumo seleccionado no existe en la base de datos.")
    if cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor a cero.")

    if tipo in ["SALIDA_PRODUCCION", "ASIGNACION_RRHH", "MERMA"]:
        if tipo == "MERMA" and not observacion.strip():
            raise ValueError("Toda merma requiere una justificación obligatoria.")
        if insumo.stock_actual < cantidad:
            raise ValueError(
                f"Stock insuficiente para {insumo.nombre}. Disponible: {insumo.stock_actual} {insumo.unidad_medida}."
            )
        insumo.stock_actual -= cantidad
    elif tipo == "ENTRADA":
        insumo.stock_actual += cantidad

    insumo.save()

    movimiento = MovimientoInventario(
        tipo_movimiento=tipo,
        insumo=insumo,
        cantidad=cantidad,
        id_transaccion_origen=id_origen,
        observacion=observacion
    )
    movimiento.save()
    return movimiento

def consumir_desde_modulo_externo(codigo_insumo, cantidad, id_transaccion_origen, modulo="PRODUCCION"):
    """Invocada por Producción o RRHH al registrar riego, siembra o jornada."""
    insumo = Insumo.objects(codigo=codigo_insumo).first()
    if not insumo:
        raise ValueError(f"Insumo con código {codigo_insumo} no encontrado.")
    tipo = "SALIDA_PRODUCCION" if modulo == "PRODUCCION" else "ASIGNACION_RRHH"
    return registrar_movimiento_insumo(
        insumo_id=str(insumo.id),
        tipo=tipo,
        cantidad=cantidad,
        id_origen=id_transaccion_origen,
        observacion=f"Consumo automático desde {modulo}"
    )

def recibir_cosecha_produccion(codigo_lote, variedad_flor, cantidad_tallos, calidad, parcela_origen_id):
    """Invocada por Producción al aprobar un lote de flores cosechadas."""
    if cantidad_tallos <= 0:
        raise ValueError("La cantidad de tallos cosechados debe ser mayor a cero.")
    lote = LoteProductoTerminado(
        codigo_lote=codigo_lote,
        variedad_flor=variedad_flor,
        cantidad_tallos=cantidad_tallos,
        calidad=calidad,
        parcela_origen_id=parcela_origen_id
    )
    lote.save()
    return lote