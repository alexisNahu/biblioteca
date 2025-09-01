from django.urls import path, include

urlpatterns = [
    path('ejemplares/', include('apps.inventario.s_urls.ejemplares_urls')),
    path('libros/', include('apps.inventario.s_urls.libros_urls')),
]