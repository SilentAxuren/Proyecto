from django.contrib import admin
from .models import Cargo, Empleado, AsignacionParcela, RegistroJornada

admin.site.register(Cargo)
admin.site.register(Empleado)
admin.site.register(AsignacionParcela)
admin.site.register(RegistroJornada)
