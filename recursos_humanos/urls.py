from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_inicio, name='rrhh_dashboard'),
    path('empleados/', views.lista_empleados, name='rrhh_lista_empleados'),
    path('crear/', views.crear_empleado, name='rrhh_crear_empleado'),
    path('cargos/', views.crear_cargo, name='rrhh_crear_cargo'),
    path('cargos/editar/<str:cargo_id>/', views.editar_cargo, name='rrhh_editar_cargo'),
    path('registrar/', views.registrar_actividad, name='rrhh_registrar_actividad'),
    path('asignar/', views.asignar_parcela, name='rrhh_asignar_parcela'),
    path('finalizar/<str:asignacion_id>/', views.finalizar_asignacion, name='rrhh_finalizar_asignacion'),
    path('kpi/', views.panel_kpi, name='rrhh_panel_kpi'),
    path('redistribucion/', views.redistribucion_personal, name='rrhh_redistribucion'),
    path('historial/', views.historial_jornadas, name='rrhh_historial'),
]
