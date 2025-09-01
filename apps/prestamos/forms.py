from django import forms
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from .models import Prestamo, Prestador, RazonFinalizacion, Bibliotecario
from apps.inventario.models import Ejemplar


class PrestamoForm(forms.ModelForm):
    fecha_devolucion = forms.DateField(
        widget=forms.DateInput(
            attrs={
                'class': 'form-control',
                'type': 'date',
                'min': (timezone.now() + timedelta(days=1)).strftime('%Y-%m-%d'),
                'max': (timezone.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
            }
        ),
        label="Fecha de Devolución",
        initial=(timezone.now() + timedelta(days=1)).date()
    )

    class Meta:
        model = Prestamo
        fields = ['ejemplar', 'prestador', 'obs', 'fecha_devolucion']
        widgets = {
            'ejemplar': forms.SelectMultiple(attrs={'class': 'form-control select2','id':'ejemplares', 'style': 'width: 100%;'}),
            'prestador': forms.Select(attrs={'class': 'form-control select2', 'style': 'width: 100%;'}),
            'obs': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'ejemplar': 'Ejemplar',
            'prestador': 'Prestador',
            'obs': 'Observaciones',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Mostrar ejemplares disponibles o el ejemplar actual si se está editando
        if self.instance and self.instance.pk:
            self.fields['ejemplar'].queryset = Ejemplar.objects.filter(
                Q(activo=1, prestado=0) |
                Q(pk=self.instance.ejemplar.pk)
            )
            print(self.fields['ejemplar'].queryset)
        else:
            self.fields['ejemplar'].queryset = Ejemplar.objects.filter(activo=1, prestado=0)

        # Mostrar solo ejemplares disponibles

class FinalizarPrestamoForm(forms.ModelForm):
    """Formulario para finalizar un préstamo: devolver o marcar moroso."""

    razon_finalizacion = forms.ModelChoiceField(
        queryset=RazonFinalizacion.objects.all(),
        widget=forms.Select(
            attrs={'class': 'form-control', 'style': 'width: 600px;', 'id': 'input_razon_finalizacion'}),
        label='Razón de Finalización',
        required=True
    )

    observacion = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={'class': 'form-control', 'style': 'width: 600px;', 'id': 'input_observacion', 'rows': 3}),
        label='Observaciones'
    )

    class Meta:
        model = Prestamo
        fields = []  # No incluimos campos del modelo, solo usamos campos adicionales para la finalización

class FiltroFechaForm(forms.Form):
    OPCIONES_FECHA = [
        ('hoy', 'Hoy'),
        ('ayer', 'Ayer'),
        ('semana', 'Inicio de semana'),
        ('mes', 'Inicio de mes'),
        ('otro', 'Otro rango'),
    ]

    filtro = forms.ChoiceField(
        choices=OPCIONES_FECHA,
        label="Filtrar por fecha",
        widget=forms.Select(attrs={'id': 'id_filtro'})
    )

    fecha_inicio = forms.DateField(
        label="Fecha inicio",
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'id': 'id_fecha_inicio'})
    )

    fecha_fin = forms.DateField(
        label="Fecha fin",
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'id': 'id_fecha_fin'})
    )

class PrestadorForm(forms.ModelForm):
    class Meta:
        model = Prestador
        fields = ['nombre_apellido', 'tipo', 'carrera', 'telefono', 'cedula']
        widgets = {
            'nombre_apellido': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre y apellido'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'carrera': forms.Select(attrs={'class': 'form-select select2'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Teléfono'}),
            'cedula': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cédula'}),
        }
        labels = {
            'nombre_apellido': 'Nombre y Apellido',
            'tipo': 'Tipo de Prestador',
            'carrera': 'Carrera',
            'telefono': 'Teléfono',
            'cedula': 'Cédula',
        }

class BibliotecarioForm(forms.ModelForm):
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de usuario'})
    )
    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Contraseña'})
    )

    class Meta:
        model = Bibliotecario
        fields = ['nombre_apellido', 'cedula', 'email', 'horario', 'telefono', 'descripcion', 'username', 'password']
        widgets = {
            'nombre_apellido': forms.TextInput(attrs={'class': 'form-control'}),
            'cedula': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'horario': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.TextInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'password': forms.PasswordInput(attrs={'class': 'form-control'}),
        }