from django.urls import path
from . import views

urlpatterns = [
    path('', views.panel_inventarios, name='panel_inventarios'),
    path('movimiento/', views.procesar_movimiento, name='procesar_movimiento'),
]