from django.urls import path
from apps.prestamos.s_views import bibliotecarios_views as views

# ✅ ESTA VARIABLE DEBE EXISTIR Y SER UNA LISTA
urlpatterns = [
    path('', views.list_bibliotecario_view, name='list_bibliotecario'),
    path('edit/<int:id_prestamo>/', views.edit_bibliotecario_view, name='edit_bibliotecario'),
    path('create/', views.create_bibliotecario_view, name='create_bibliotecario'),
    path('delete/<int:id_prestamo>/', views.delete_bibliotecario_view, name='delete_bibliotecario'),
]