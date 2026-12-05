from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('recursos-humanos/', include('recursos_humanos.urls')),
    path('produccion/', include('produccion.urls')),
    path('inventarios/', include('inventarios.urls')),
]