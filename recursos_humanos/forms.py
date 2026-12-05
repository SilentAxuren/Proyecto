from django import forms
from .models import RegistroJornada


class RegistroJornadaForm(forms.ModelForm):
    class Meta:
        model = RegistroJornada
        fields = ['empleado', 'tipo', 'fecha', 'horas_trabajadas']