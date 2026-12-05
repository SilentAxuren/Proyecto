from django.shortcuts import render, redirect
from django.contrib import messages
from .models import CategoriaInsumo, Insumo, LoteProductoTerminado, MovimientoInventario
from .services import registrar_movimiento_insumo

def panel_inventarios(request):
    insumos = Insumo.objects.all()
    lotes = LoteProductoTerminado.objects.all()
    movimientos = MovimientoInventario.objects.order_by('-fecha')[:15]
    categorias = CategoriaInsumo.objects.all()
    return render(request, 'inventarios/panel.html', {
        'insumos': insumos,
        'lotes': lotes,
        'movimientos': movimientos,
        'categorias': categorias
    })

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