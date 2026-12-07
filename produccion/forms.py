from django import forms
from django.utils import timezone

from .logic import COLORES_VALIDOS, COLORES_RECHAZADOS, FORMAS
from .models import CicloCultivo, Parcela, RegistroRiego, VariedadFlor


class FechaInput(forms.DateInput):
    input_type = "date"

    def __init__(self, **kwargs):
        super().__init__(format="%Y-%m-%d", **kwargs)


class ParcelaForm(forms.ModelForm):
    class Meta:
        model = Parcela
        fields = ["nombre", "ubicacion", "tamano_m2"]
        labels = {"tamano_m2": "Tamaño (m²)", "ubicacion": "Ubicación / invernadero"}

    def clean_tamano_m2(self):
        valor = self.cleaned_data["tamano_m2"]
        if valor <= 0:
            raise forms.ValidationError("El tamaño debe ser mayor a cero.")
        return valor


class VariedadForm(forms.ModelForm):
    class Meta:
        model = VariedadFlor
        fields = ["nombre_flor", "tiempo_estimado_cosecha_dias", "humedad_optima"]
        labels = {
            "nombre_flor": "Nombre de la flor",
            "tiempo_estimado_cosecha_dias": "Días estimados hasta la cosecha",
            "humedad_optima": "Humedad óptima del suelo (%)",
        }

    def clean_tiempo_estimado_cosecha_dias(self):
        valor = self.cleaned_data["tiempo_estimado_cosecha_dias"]
        if valor <= 0:
            raise forms.ValidationError("Los días hasta la cosecha deben ser mayores a cero.")
        return valor

    def clean_humedad_optima(self):
        valor = self.cleaned_data["humedad_optima"]
        if not 0 <= valor <= 100:
            raise forms.ValidationError("La humedad debe estar entre 0 y 100 %.")
        return valor


class SiembraForm(forms.ModelForm):
    codigo_insumo = forms.CharField(
        required=False, label="Código de insumo a consumir (opcional)",
        help_text="Ej. SEM-ROSA. Descuenta stock en Inventarios.")
    cantidad_insumo = forms.FloatField(
        required=False, min_value=0, label="Cantidad de insumo (opcional)")

    class Meta:
        model = CicloCultivo
        fields = ["parcela", "variedad", "fecha_siembra", "humedad_promedio"]
        labels = {"humedad_promedio": "Humedad promedio inicial (%)"}
        widgets = {"fecha_siembra": FechaInput()}

    def clean_humedad_promedio(self):
        valor = self.cleaned_data["humedad_promedio"]
        if not 0 <= valor <= 100:
            raise forms.ValidationError("La humedad debe estar entre 0 y 100 %.")
        return valor

    def clean(self):
        datos = super().clean()
        codigo = (datos.get("codigo_insumo") or "").strip()
        cantidad = datos.get("cantidad_insumo")
        if codigo and not cantidad:
            self.add_error("cantidad_insumo", "Indica la cantidad de insumo a consumir.")
        if cantidad and not codigo:
            self.add_error("codigo_insumo", "Indica el código del insumo.")
        return datos


class RiegoForm(forms.ModelForm):
    class Meta:
        model = RegistroRiego
        fields = ["fecha", "litros", "humedad_medida"]
        labels = {"litros": "Litros aplicados", "humedad_medida": "Humedad medida tras el riego (%)"}
        widgets = {"fecha": FechaInput()}

    def clean_litros(self):
        valor = self.cleaned_data["litros"]
        if valor <= 0:
            raise forms.ValidationError("Los litros deben ser mayores a cero.")
        return valor

    def clean_humedad_medida(self):
        valor = self.cleaned_data["humedad_medida"]
        if not 0 <= valor <= 100:
            raise forms.ValidationError("La humedad debe estar entre 0 y 100 %.")
        return valor


class CosechaForm(forms.Form):
    fecha_cosecha = forms.DateField(label="Fecha de corte", widget=FechaInput(),
                                    initial=timezone.localdate)
    cantidad_tallos = forms.IntegerField(min_value=1, label="Tallos cosechados")


class CalidadForm(forms.Form):
    longitud_cm = forms.DecimalField(min_value=1, max_digits=5, decimal_places=2,
                                     label="Longitud del tallo (cm)")
    color = forms.ChoiceField(choices=[(c, c) for c in COLORES_VALIDOS + COLORES_RECHAZADOS])
    forma = forms.ChoiceField(choices=[(f, f) for f in FORMAS])


class DSSForm(forms.Form):
    parcela = forms.ModelChoiceField(queryset=Parcela.objects.all(), label="Parcela a sembrar")
    humedad = forms.FloatField(min_value=0, max_value=100, initial=70,
                               label="Humedad esperada del suelo (%)")
    precio_tallo = forms.FloatField(min_value=0.01, initial=0.35,
                                    label="Precio esperado por tallo (USD)")
    dias_disponibles = forms.IntegerField(min_value=1, initial=100,
                                          label="Días disponibles hasta la fecha de entrega")
