from django.urls import path
from apps.prestamos.s_views.prestador_views import (  # ✅ Importación absoluta
    list_prestador_view,
    edit_prestador_view,
    create_prestador_view,
    delete_prestador_view
)

# ✅ ESTA VARIABLE DEBE EXISTIR
urlpatterns = [
    path('', list_prestador_view, name='list_prestador'),
    path('edit/<int:id_prestador>/', edit_prestador_view, name='edit_prestador'),
    path('create/', create_prestador_view, name='create_prestador'),
    path('delete/<int:id_prestador>/', delete_prestador_view, name='delete_prestador'),
]