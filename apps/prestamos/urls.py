from django.urls import path, include


urlpatterns = [
    path('', include('apps.prestamos.s_urls')),
]