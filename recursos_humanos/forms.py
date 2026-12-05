from django import forms
from .models import RegistroJornada, AsignacionParcela


class RegistroJornadaForm(forms.ModelForm):
    class Meta:
        model = RegistroJornada
        fields = ['empleado', 'tipo', 'fecha', 'horas_trabajadas']


class AsignacionParcelaForm(forms.ModelForm):
    class Meta:
        model = AsignacionParcela
        fields = ['empleado', 'parcela', 'fecha_asignacion']
