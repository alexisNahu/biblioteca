"""
URL configuration for acervo project.

The `urlpatterns` list routes URLs to s_views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function s_views
    1. Add an import:  from my_app import s_views
    2. Add a URL to urlpatterns:  path('', s_views.home, name='home')
Class-based s_views
    1. Add an import:  from other_app.s_views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.s_urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.s_urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

from apps import prestamos

urlpatterns = [
    path('prestamos/', include('apps.prestamos.s_urls')),
    path('inventario/', include('apps.inventario.s_urls')),
    path('auth/login/', auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('auth/logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
]
