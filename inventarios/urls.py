from django.urls import path
from . import views

urlpatterns = [
    path('', views.panel_inventarios, name='panel_inventarios'),
    path('crear-insumo/', views.crear_insumo, name='crear_insumo'),
    path('movimiento/', views.procesar_movimiento, name='procesar_movimiento'),
]