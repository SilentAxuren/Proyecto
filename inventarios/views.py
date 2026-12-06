from django.shortcuts import render, redirect
from django.contrib import messages
from .models import CategoriaInsumo, Insumo, LoteProductoTerminado, MovimientoInventario
from .services import registrar_movimiento_insumo

def panel_inventarios(request):
    insumos = Insumo.objects.all()
    lotes = LoteProductoTerminado.objects.order_by('-fecha_ingreso')
    movimientos = MovimientoInventario.objects.order_by('-fecha')[:15]
    categorias = CategoriaInsumo.objects.all()

    # Cálculos para Indicadores Gerenciales (MIS)
    total_insumos = insumos.count()
    insumos_criticos = sum(1 for i in insumos if i.stock_actual <= i.stock_minimo)
    porcentaje_critico = round((insumos_criticos / total_insumos) * 100, 1) if total_insumos > 0 else 0.0
    valor_inventario = round(sum(i.stock_actual * i.costo_unitario for i in insumos), 2)

    total_movs = MovimientoInventario.objects.count()
    total_mermas = MovimientoInventario.objects(tipo_movimiento="MERMA").count()
    tasa_merma = round((total_mermas / total_movs) * 100, 1) if total_movs > 0 else 0.0
    total_tallos = sum(l.cantidad_tallos for l in lotes)

    return render(request, 'inventarios/panel.html', {
        'insumos': insumos,
        'lotes': lotes,
        'movimientos': movimientos,
        'categorias': categorias,
        'kpi': {
            'total_insumos': total_insumos,
            'insumos_criticos': insumos_criticos,
            'porcentaje_critico': porcentaje_critico,
            'valor_inventario': valor_inventario,
            'tasa_merma': tasa_merma,
            'total_tallos': total_tallos,
        }
    })

def crear_insumo(request):
    if request.method == 'POST':
        codigo = request.POST.get('codigo', '').strip().upper()
        nombre = request.POST.get('nombre', '').strip()
        categoria_nombre = request.POST.get('categoria_nombre', '').strip()
        unidad_medida = request.POST.get('unidad_medida', '').strip()

        try:
            stock_actual = float(request.POST.get('stock_actual', 0))
            stock_minimo = float(request.POST.get('stock_minimo', 10))
            costo_unitario = float(request.POST.get('costo_unitario', 0))

            if not codigo or not nombre or not categoria_nombre or not unidad_medida:
                raise ValueError("Todos los campos del insumo son obligatorios.")
            if stock_actual < 0 or stock_minimo < 0 or costo_unitario < 0:
                raise ValueError("Los valores numéricos no pueden ser negativos.")
            if Insumo.objects(codigo=codigo).first():
                raise ValueError(f"Ya existe un insumo registrado con el código {codigo}.")

            categoria = CategoriaInsumo.objects(nombre__iexact=categoria_nombre).first()
            if not categoria:
                categoria = CategoriaInsumo(nombre=categoria_nombre, descripcion=f"Categoría {categoria_nombre}")
                categoria.save()

            insumo = Insumo(
                codigo=codigo,
                nombre=nombre,
                categoria=categoria,
                stock_actual=stock_actual,
                stock_minimo=stock_minimo,
                unidad_medida=unidad_medida,
                costo_unitario=costo_unitario
            )
            insumo.save()
            messages.success(request, f"Insumo '{nombre}' ({codigo}) registrado en MongoDB Atlas.")
        except ValueError as e:
            messages.error(request, f"Error de validación: {str(e)}")
        except Exception as e:
            messages.error(request, f"Error al crear insumo: {str(e)}")

    return redirect('panel_inventarios')

def procesar_movimiento(request):
    if request.method == 'POST':
        insumo_id = request.POST.get('insumo_id')
        tipo = request.POST.get('tipo_movimiento')
        id_origen = request.POST.get('id_origen', 'MANUAL-INV')
        observacion = request.POST.get('observacion', '')
        try:
            cantidad = float(request.POST.get('cantidad', 0))
            registrar_movimiento_insumo(insumo_id, tipo, cantidad, id_origen, observacion)
            messages.success(request, "Transacción registrada correctamente y stock actualizado en MongoDB.")
        except ValueError as e:
            messages.error(request, f"Operación rechazada: {str(e)}")
        except Exception as e:
            messages.error(request, f"Error inesperado: {str(e)}")
    return redirect('panel_inventarios')

    