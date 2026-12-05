from django.db import models

class Parcela(models.Model):
    nombre = models.CharField(max_length=100)
    ubicacion = models.CharField(max_length=150)
    tamano_m2 = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.nombre

class VariedadFlor(models.Model):
    nombre_flor = models.CharField(max_length=100)
    tiempo_estimado_cosecha_dias = models.IntegerField()

    def __str__(self):
        return self.nombre_flor

class CicloCultivo(models.Model):
    parcela = models.ForeignKey(Parcela, on_delete=models.CASCADE)
    variedad = models.ForeignKey(VariedadFlor, on_delete=models.CASCADE)
    fecha_siembra = models.DateField()
    humedad_promedio = models.FloatField()
    estado = models.CharField(max_length=50, default="En crecimiento")

    def __str__(self):
        return f"Cultivo {self.variedad.nombre_flor} en {self.parcela.nombre}"

class ControlCalidad(models.Model):
    ciclo = models.ForeignKey(CicloCultivo, on_delete=models.CASCADE)
    longitud_cm = models.DecimalField(max_digits=5, decimal_places=2)
    color = models.CharField(max_length=50)
    aprobado_exportacion = models.BooleanField(default=True)

    def __str__(self):
        return f"Control de calidad - {self.ciclo.variedad.nombre_flor}"