from django.db import models


class Cargo(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.nombre


class Empleado(models.Model):
    nombres = models.CharField(max_length=150)
    apellidos = models.CharField(max_length=150)
    cedula = models.CharField(max_length=20, unique=True)
    cargo = models.ForeignKey(Cargo, on_delete=models.PROTECT)
    fecha_ingreso = models.DateField()
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombres} {self.apellidos}"


class AsignacionParcela(models.Model):
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE)
    parcela = models.ForeignKey('produccion.Parcela', on_delete=models.CASCADE)
    fecha_asignacion = models.DateField()
    activa = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.empleado} - {self.parcela}"


class RegistroJornada(models.Model):
    TIPO_ACTIVIDAD = [
        ('RIEGO', 'Riego'),
        ('SIEMBRA', 'Siembra'),
        ('COSECHA', 'Cosecha'),
    ]
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=20, choices=TIPO_ACTIVIDAD)
    fecha = models.DateField()
    horas_trabajadas = models.DecimalField(max_digits=5, decimal_places=2)

    def __str__(self):
        return f"{self.empleado} - {self.fecha}"