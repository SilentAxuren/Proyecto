from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='produccion_dashboard', permanent=False)),
    path('admin/', admin.site.urls),
    path('recursos-humanos/', include('recursos_humanos.urls')),
    path('produccion/', include('produccion.urls')),
    path('inventarios/', include('inventarios.urls')),
]
