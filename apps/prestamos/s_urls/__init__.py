from django.urls import path, include

urlpatterns = [
    path('prestamos/', include('apps.prestamos.s_urls.prestamos_urls')),
    path('prestador/', include('apps.prestamos.s_urls.prestador_urls')),
    path('bibliotecarios/', include('apps.prestamos.s_urls.bibliotecarios_urls'))
]