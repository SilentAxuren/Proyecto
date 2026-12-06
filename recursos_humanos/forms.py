from django import forms
from .models import RegistroJornada, AsignacionParcela, Empleado, Cargo

def validar_cedula_ecuador(cedula):
    if len(cedula) != 10 or not cedula.isdigit():
        return False
    provincia = int(cedula[:2])
    if provincia < 1 or provincia > 24:
        return False
    tercer_digito = int(cedula[2])
    if tercer_digito >= 6:
        return False
    coeficientes = [2, 1, 2, 1, 2, 1, 2, 1, 2]
    suma = 0
    for i in range(9):
        valor = int(cedula[i]) * coeficientes[i]
        if valor >= 10:
            valor -= 9
        suma += valor
    digito_verificador = (10 - (suma % 10)) % 10
    return digito_verificador == int(cedula[9])

class CargoForm(forms.ModelForm):
    class Meta:
        model = Cargo
        fields = ['nombre', 'descripcion']
        labels = {'nombre': 'Nombre', 'descripcion': 'Descripción'}

class EmpleadoForm(forms.ModelForm):
    class Meta:
        model = Empleado
        fields = ['nombres', 'apellidos', 'cedula', 'cargo', 'fecha_ingreso', 'activo']
        widgets = {'fecha_ingreso': forms.DateInput(attrs={'type': 'date'})}
        labels = {
            'nombres': 'Nombres',
            'apellidos': 'Apellidos',
            'cedula': 'Cédula',
            'cargo': 'Cargo',
            'fecha_ingreso': 'Fecha de ingreso',
            'activo': 'Activo',
        }

    def clean_cedula(self):
        cedula = self.cleaned_data['cedula']
        if not validar_cedula_ecuador(cedula):
            raise forms.ValidationError("La cédula no es válida: debe tener 10 dígitos y corresponder a una cédula ecuatoriana real.")
        return cedula

class RegistroJornadaForm(forms.ModelForm):
    class Meta:
        model = RegistroJornada
        fields = ['empleado', 'tipo', 'fecha', 'horas_trabajadas']
        widgets = {'fecha': forms.DateInput(attrs={'type': 'date'})}
        labels = {
            'empleado': 'Empleado',
            'tipo': 'Tipo de actividad',
            'fecha': 'Fecha',
            'horas_trabajadas': 'Horas trabajadas',
        }

class AsignacionParcelaForm(forms.ModelForm):
    class Meta:
        model = AsignacionParcela
        fields = ['empleado', 'parcela', 'fecha_asignacion']
        widgets = {'fecha_asignacion': forms.DateInput(attrs={'type': 'date'})}
        labels = {
            'empleado': 'Empleado',
            'parcela': 'Parcela',
            'fecha_asignacion': 'Fecha de asignación',
        }
