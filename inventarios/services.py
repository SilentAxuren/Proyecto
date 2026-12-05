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