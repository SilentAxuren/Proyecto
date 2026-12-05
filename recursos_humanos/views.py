from django.shortcuts import render, redirect
from .models import Empleado, RegistroJornada, AsignacionParcela
from .forms import RegistroJornadaForm, AsignacionParcelaForm


def lista_empleados(request):
    empleados = Empleado.objects.all()
    return render(request, 'recursos_humanos/lista_empleados.html', {'empleados': empleados})


def registrar_actividad(request):
    if request.method == 'POST':
        form = RegistroJornadaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('rrhh_lista_empleados')
    else:
        form = RegistroJornadaForm()
    return render(request, 'recursos_humanos/registrar_actividad.html', {'form': form})


def asignar_parcela(request):
    error = None
    if request.method == 'POST':
        form = AsignacionParcelaForm(request.POST)
        if form.is_valid():
            empleado = form.cleaned_data['empleado']
            ya_asignado = AsignacionParcela.objects.filter(empleado=empleado, activa=True).exists()
            if ya_asignado:
                error = f"{empleado} ya tiene una asignacion activa. Debe finalizarla antes de crear otra."
            else:
                form.save()
                return redirect('rrhh_lista_empleados')
    else:
        form = AsignacionParcelaForm()
    return render(request, 'recursos_humanos/asignar_parcela.html', {'form': form, 'error': error})


def panel_kpi(request):
    total_empleados = Empleado.objects.filter(activo=True).count()
    total_horas = sum(r.horas_trabajadas for r in RegistroJornada.objects.all())
    asignaciones_activas = AsignacionParcela.objects.filter(activa=True).count()
    contexto = {
        'total_empleados': total_empleados,
        'total_horas': total_horas,
        'asignaciones_activas': asignaciones_activas,
    }
    return render(request, 'recursos_humanos/panel_kpi.html', contexto)


def redistribucion_personal(request):
    empleados_disponibles = Empleado.objects.filter(activo=True).exclude(
        id__in=AsignacionParcela.objects.filter(activa=True).values_list('empleado_id', flat=True)
    )
    empleados_asignados = Empleado.objects.filter(activo=True).filter(
        id__in=AsignacionParcela.objects.filter(activa=True).values_list('empleado_id', flat=True)
    )
    contexto = {
        'disponibles': empleados_disponibles,
        'asignados': empleados_asignados,
    }
    return render(request, 'recursos_humanos/redistribucion.html', contexto)
