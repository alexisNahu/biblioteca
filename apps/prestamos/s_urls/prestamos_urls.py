from django.urls import path
from apps.prestamos.s_views.prestamos_views import (  # ✅ Importación absoluta
    list_prestamo_view,
    edit_prestamo_view,
    create_prestamo_view,
    delete_prestamo_view,
    finalizar_prestamo_view,
    list_prestamo_details,
    filtro_avanzado_view
)

# ✅ ESTA VARIABLE DEBE EXISTIR Y SER UNA LISTA
urlpatterns = [
    path('', list_prestamo_view, name='list_prestamos'),
    path('edit/<int:id_prestamo>/', edit_prestamo_view, name='edit_prestamos'),
    path('create/', create_prestamo_view, name='create_prestamos'),
    path('delete/<int:id_prestamo>/', delete_prestamo_view, name='delete_prestamos'),
    path('finalizar_prestamos/<int:id_prestamo>/', finalizar_prestamo_view, name='finalizar_prestamos'),
    path('details/<int:id_prestamo>/', list_prestamo_details, name='details_prestamo'),
    path('advanced_filter/', filtro_avanzado_view, name='advanced_filter'),
]