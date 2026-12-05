from django.urls import path
from .views import panel_mis_produccion

urlpatterns = [
    path('mis/', panel_mis_produccion, name='panel_mis_produccion'),
]