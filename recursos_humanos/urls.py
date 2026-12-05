from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_empleados, name='rrhh_lista_empleados'),
    path('registrar/', views.registrar_actividad, name='rrhh_registrar_actividad'),
    path('asignar/', views.asignar_parcela, name='rrhh_asignar_parcela'),
    path('kpi/', views.panel_kpi, name='rrhh_panel_kpi'),
    path('redistribucion/', views.redistribucion_personal, name='rrhh_redistribucion'),
]
