from django.urls import path, include

urlpatterns = [
    path('', include('apps.inventario.s_urls')),
]