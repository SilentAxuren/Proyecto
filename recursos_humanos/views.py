from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Q
from django.contrib import messages
from .models import Empleado, RegistroJornada, AsignacionParcela, Cargo
from .forms import RegistroJornadaForm, AsignacionParcelaForm, EmpleadoForm, CargoForm

def dashboard_inicio(request):
    total_empleados = Empleado.objects.filter(activo=True).count()
    total_horas = sum(r.horas_trabajadas for r in RegistroJornada.objects.all())
    asignaciones_activas = AsignacionParcela.objects.filter(activa=True).count()

    ids_asignados = AsignacionParcela.objects.filter(activa=True).values_list('empleado_id', flat=True)
    total_disponibles = Empleado.objects.filter(activo=True).exclude(id__in=ids_asignados).count()
    total_asignados = Empleado.objects.filter(activo=True).filter(id__in=ids_asignados).count()

    if total_disponibles > 0:
        recomendacion = f"Hay {total_disponibles} empleado(s) disponible(s) sin asignación activa. Se recomienda asignarlos a las parcelas con actividades pendientes."
    else:
        recomendacion = "No hay personal disponible actualmente. Se recomienda evaluar la redistribución o planificar nuevas contrataciones."

    ultimos_registros = RegistroJornada.objects.select_related('empleado').order_by('-fecha')[:5]

    contexto = {
        'total_empleados': total_empleados,
        'total_horas': total_horas,
        'asignaciones_activas': asignaciones_activas,
        'total_disponibles': total_disponibles,
        'total_asignados': total_asignados,
        'recomendacion': recomendacion,
        'ultimos_registros': ultimos_registros,
    }
    return render(request, 'recursos_humanos/dashboard_inicio.html', contexto)

def lista_empleados(request):
    query = request.GET.get('q', '').strip()
    asignaciones = {a.empleado_id: a for a in AsignacionParcela.objects.filter(activa=True)}
    empleados = Empleado.objects.all()
    if query:
        empleados = empleados.filter(Q(nombres__icontains=query) | Q(apellidos__icontains=query))
    for e in empleados:
        asign = asignaciones.get(e.id)
        e.parcela_actual = asign.parcela if asign else None
        e.asignacion_id = asign.pk if asign else None
    return render(request, 'recursos_humanos/lista_empleados.html', {'empleados': empleados, 'query': query})

def crear_empleado(request):
    if request.method == 'POST':
        form = EmpleadoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Empleado creado correctamente.")
            return redirect('rrhh_lista_empleados')
        else:
            messages.error(request, "No se pudo guardar el empleado. Revisa los datos marcados.")
    else:
        form = EmpleadoForm()
    return render(request, 'recursos_humanos/crear_empleado.html', {'form': form})

def registrar_actividad(request):
    if request.method == 'POST':
        form = RegistroJornadaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Actividad registrada correctamente.")
            return redirect('rrhh_lista_empleados')
        else:
            messages.error(request, "No se pudo registrar la actividad. Revisa los datos marcados.")
    else:
        form = RegistroJornadaForm()
    return render(request, 'recursos_humanos/registrar_actividad.html', {'form': form})

def asignar_parcela(request):
    if request.method == 'POST':
        form = AsignacionParcelaForm(request.POST)
        if form.is_valid():
            empleado = form.cleaned_data['empleado']
            ya_asignado = AsignacionParcela.objects.filter(empleado=empleado, activa=True).exists()
            if ya_asignado:
                messages.error(request, f"{empleado} ya tiene una asignación activa. Debe finalizarla antes de crear otra.")
            else:
                form.save()
                messages.success(request, "Asignación registrada correctamente.")
                return redirect('rrhh_lista_empleados')
        else:
            messages.error(request, "No se pudo registrar la asignación. Revisa los datos marcados.")
    else:
        form = AsignacionParcelaForm()
    return render(request, 'recursos_humanos/asignar_parcela.html', {'form': form})

def finalizar_asignacion(request, asignacion_id):
    asignacion = get_object_or_404(AsignacionParcela, pk=asignacion_id)
    asignacion.activa = False
    asignacion.save()
    messages.success(request, f"Asignación de {asignacion.empleado} finalizada. Ya puede reasignarse.")
    return redirect('rrhh_lista_empleados')

def panel_kpi(request):
    total_empleados = Empleado.objects.filter(activo=True).count()
    total_horas = sum(r.horas_trabajadas for r in RegistroJornada.objects.all())
    asignaciones_activas = AsignacionParcela.objects.filter(activa=True).count()
    horas_por_tipo = RegistroJornada.objects.values('tipo').annotate(total=Sum('horas_trabajadas')).order_by('tipo')
    labels_tipo = [h['tipo'] for h in horas_por_tipo]
    valores_tipo = [float(h['total']) for h in horas_por_tipo]
    contexto = {
        'total_empleados': total_empleados,
        'total_horas': total_horas,
        'asignaciones_activas': asignaciones_activas,
        'labels_tipo': labels_tipo,
        'valores_tipo': valores_tipo,
    }
    return render(request, 'recursos_humanos/panel_kpi.html', contexto)

def redistribucion_personal(request):
    empleados_disponibles = Empleado.objects.filter(activo=True).exclude(
        id__in=AsignacionParcela.objects.filter(activa=True).values_list('empleado_id', flat=True)
    )
    empleados_asignados = Empleado.objects.filter(activo=True).filter(
        id__in=AsignacionParcela.objects.filter(activa=True).values_list('empleado_id', flat=True)
    )
    total_disponibles = empleados_disponibles.count()
    total_asignados = empleados_asignados.count()
    if total_disponibles > 0:
        recomendacion = f"Hay {total_disponibles} empleado(s) disponible(s) sin asignación activa. Se recomienda asignarlos a las parcelas con actividades pendientes de riego, siembra o cosecha para equilibrar la carga de trabajo."
    else:
        recomendacion = "No hay personal disponible actualmente. Se recomienda evaluar la redistribución desde parcelas con menor carga o planificar nuevas contrataciones para la próxima temporada."
    contexto = {
        'disponibles': empleados_disponibles,
        'asignados': empleados_asignados,
        'total_disponibles': total_disponibles,
        'total_asignados': total_asignados,
        'recomendacion': recomendacion,
    }
    return render(request, 'recursos_humanos/redistribucion.html', contexto)

def historial_jornadas(request):
    registros = RegistroJornada.objects.select_related('empleado').order_by('-fecha')
    empleado_id = request.GET.get('empleado', '')
    tipo = request.GET.get('tipo', '')
    if empleado_id:
        registros = registros.filter(empleado_id=empleado_id)
    if tipo:
        registros = registros.filter(tipo=tipo)
    empleados = Empleado.objects.all()
    tipos = RegistroJornada._meta.get_field('tipo').choices or []
    return render(request, 'recursos_humanos/historial_jornadas.html', {
        'registros': registros,
        'empleados': empleados,
        'tipos': tipos,
        'empleado_id': empleado_id,
        'tipo': tipo,
    })

def crear_cargo(request):
    if request.method == 'POST':
        form = CargoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Cargo creado correctamente.")
            return redirect('rrhh_crear_cargo')
        else:
            messages.error(request, "No se pudo guardar el cargo. Revisa los datos marcados.")
    else:
        form = CargoForm()
    cargos = Cargo.objects.all()
    return render(request, 'recursos_humanos/crear_cargo.html', {'form': form, 'cargos': cargos})

def editar_cargo(request, cargo_id):
    cargo = get_object_or_404(Cargo, pk=cargo_id)
    if request.method == 'POST':
        form = CargoForm(request.POST, instance=cargo)
        if form.is_valid():
            form.save()
            messages.success(request, "Cargo actualizado correctamente.")
            return redirect('rrhh_crear_cargo')
        else:
            messages.error(request, "No se pudo actualizar el cargo. Revisa los datos marcados.")
    else:
        form = CargoForm(instance=cargo)
    return render(request, 'recursos_humanos/editar_cargo.html', {'form': form, 'cargo': cargo})
