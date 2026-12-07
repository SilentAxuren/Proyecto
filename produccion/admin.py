from django.contrib import admin
from .models import CicloCultivo, ControlCalidad, Parcela, RegistroRiego, VariedadFlor

admin.site.register(CicloCultivo)
admin.site.register(ControlCalidad)
admin.site.register(Parcela)
admin.site.register(RegistroRiego)
admin.site.register(VariedadFlor)
