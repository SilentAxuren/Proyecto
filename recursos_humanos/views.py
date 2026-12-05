from django.shortcuts import render, redirect
from .models import Empleado, RegistroJornada
from .forms import RegistroJornadaForm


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
