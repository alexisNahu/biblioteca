from django.urls import path
from apps.inventario.s_views import libros_views as views

urlpatterns = [
    path('', views.list_libro_view, name='list_libros'),
    path('edit/<int:id_libro>/', views.edit_libro_view, name='edit_libro'),
    path('create/', views.create_libro_view, name='create_libro'),
    path('delete/<int:id_libro>/', views.delete_libro_view, name='delete_libro'),
    path('details/<int:id_libro>/', views.list_libro_details, name='details_libro')
]