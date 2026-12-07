from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='produccion_dashboard'),
    path('parcelas/', views.parcelas, name='produccion_parcelas'),
    path('variedades/', views.variedades, name='produccion_variedades'),
    path('siembra/', views.registrar_siembra, name='produccion_siembra'),
    path('ciclos/<str:ciclo_id>/', views.detalle_ciclo, name='produccion_detalle'),
    path('ciclos/<str:ciclo_id>/riego/', views.registrar_riego, name='produccion_riego'),
    path('ciclos/<str:ciclo_id>/cosecha/', views.registrar_cosecha, name='produccion_cosecha'),
    path('ciclos/<str:ciclo_id>/calidad/', views.control_calidad, name='produccion_calidad'),
    path('mis/', views.panel_mis_produccion, name='panel_mis_produccion'),
    path('dss/', views.simulador_dss_produccion, name='simulador_dss_produccion'),
]
