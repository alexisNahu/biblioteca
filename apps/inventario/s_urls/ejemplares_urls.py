from django.urls import path
from apps.inventario.s_views import ejemplares_views as views

urlpatterns = [
    path('', views.list_ejemplar_view, name='list_ejemplares'),
    path('edit/<int:id_ejemplar>/', views.edit_ejemplar_view, name='edit_ejemplar'),
    path('create/', views.create_ejemplar_view, name='create_ejemplar'),
    path('delete/<int:id_ejemplar>/', views.delete_ejemplar_view, name='delete_ejemplar'),
]