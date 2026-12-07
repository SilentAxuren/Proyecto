from django.db import models
from django.utils import timezone



class Parcela(models.Model):
    nombre = models.CharField(max_length=100)
    ubicacion = models.CharField(max_length=150)
    tamano_m2 = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.nombre


class VariedadFlor(models.Model):
    nombre_flor = models.CharField(max_length=100)
    tiempo_estimado_cosecha_dias = models.IntegerField()
    # Humedad de suelo ideal (%) usada por el DSS de siembra.
    humedad_optima = models.FloatField(default=70.0)

    def __str__(self):
        return self.nombre_flor


class CicloCultivo(models.Model):
    ESTADO_CRECIMIENTO = "En crecimiento"
    ESTADO_COSECHADO = "Cosechado"            # cortado, pendiente de control de calidad
    ESTADO_EN_INVENTARIO = "En inventario"    # aprobado y enviado a Inventarios
    ESTADO_DESCARTADO = "Lote descartado"     # rechazado por calidad (excepción)

    parcela = models.ForeignKey(Parcela, on_delete=models.CASCADE)
    variedad = models.ForeignKey(VariedadFlor, on_delete=models.CASCADE)
    fecha_siembra = models.DateField()
    humedad_promedio = models.FloatField()
    estado = models.CharField(max_length=50, default=ESTADO_CRECIMIENTO)

    # Trazabilidad TPS: operación que originó cada movimiento hacia otros módulos.
    id_transaccion_siembra = models.CharField(max_length=100, blank=True, default="")
    fecha_cosecha = models.DateField(null=True, blank=True)
    cantidad_tallos_cosechados = models.IntegerField(default=0)
    id_transaccion_cosecha = models.CharField(max_length=100, blank=True, default="")

    def __str__(self):
        return f"Cultivo {self.variedad.nombre_flor} en {self.parcela.nombre}"


class RegistroRiego(models.Model):
    ciclo = models.ForeignKey(CicloCultivo, on_delete=models.CASCADE)
    fecha = models.DateField(default=timezone.localdate)
    litros = models.FloatField()
    humedad_medida = models.FloatField()

    def __str__(self):
        return f"Riego {self.fecha} - {self.ciclo}"


class ControlCalidad(models.Model):
    ciclo = models.ForeignKey(CicloCultivo, on_delete=models.CASCADE)
    longitud_cm = models.DecimalField(max_digits=5, decimal_places=2)
    color = models.CharField(max_length=50)
    forma = models.CharField(max_length=50, default="Recta")
    aprobado_exportacion = models.BooleanField(default=True)
    motivo_rechazo = models.CharField(max_length=250, blank=True, default="")
    fecha = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Control de calidad - {self.ciclo.variedad.nombre_flor}"
