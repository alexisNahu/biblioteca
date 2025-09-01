# forms.py
from django import forms
from .models import Libro, Ejemplar


class LibroForm(forms.ModelForm):
    class Meta:
        model = Libro
        fields = ['titulo', 'autor', 'editorial', 'ano_publicacion', 'isbn',
                  'ciudad_lugar', 'cantidad', 'bibliografia', 'tomo', 'edicion', 'observaciones']

        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Título del libro',
                'autofocus': True
            }),
            'autor': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del autor'
            }),
            'editorial': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de la editorial'
            }),
            'ano_publicacion': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Año de publicación',
                'min': 1000,
                'max': 2100
            }),
            'isbn': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'ISBN (opcional)'
            }),
            'ciudad_lugar': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ciudad o lugar de publicación'
            }),
            'cantidad': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Cantidad disponible',
                'min': 0
            }),
            'bibliografia': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Información bibliográfica',
                'rows': 3
            }),
            'tomo': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de tomo',
                'min': 1
            }),
            'edicion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de edición'
            }),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Observaciones adicionales',
                'rows': 3
            }),
        }

        labels = {
            'titulo': 'Título del Libro',
            'autor': 'Autor',
            'editorial': 'Editorial',
            'ano_publicacion': 'Año de Publicación',
            'isbn': 'ISBN',
            'ciudad_lugar': 'Ciudad/Lugar',
            'cantidad': 'Cantidad Disponible',
            'bibliografia': 'Bibliografía',
            'tomo': 'Tomo',
            'edicion': 'Edición',
            'observaciones': 'Observaciones',
        }

        help_texts = {
            'isbn': 'Código ISBN del libro (opcional)',
            'cantidad': 'Número de ejemplares disponibles',
            'tomo': 'Número del tomo si es una colección',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Establecer valores iniciales si es necesario
        if not self.instance.pk:
            self.fields['cantidad'].initial = 1
            self.fields['tomo'].initial = 1

    def clean_isbn(self):
        isbn = self.cleaned_data.get('isbn')
        if isbn and Libro.objects.filter(isbn=isbn).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Ya existe un libro con este ISBN.")
        return isbn

    def clean_cantidad(self):
        cantidad = self.cleaned_data.get('cantidad')
        if cantidad < 0:
            raise forms.ValidationError("La cantidad no puede ser negativa.")
        return cantidad


class EjemplarForm(forms.ModelForm):
    class Meta:
        model = Ejemplar
        fields = ['libro', 'num_inventario', 'nombre', 'num_ejemplar',
                  'estado_conservacion', 'prestado', 'activo']

        widgets = {
            'libro': forms.Select(attrs={
                'class': 'form-control select2',
                'style': 'width: 100%;',
                'data-placeholder': 'Seleccione un libro'
            }),
            'num_inventario': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de inventario único',
                'pattern': '[A-Za-z0-9-]+',
                'title': 'Solo letras, números y guiones permitidos'
            }),
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre descriptivo del ejemplar'
            }),
            'num_ejemplar': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de ejemplar',
                'min': 1,
                'max': 1000
            }),
            'estado_conservacion': forms.Select(attrs={
                'class': 'form-control select2',
                'style': 'width: 100%;',
                'data-placeholder': 'Seleccione estado de conservación'
            }),
            'prestado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'role': 'switch'
            }),
            'activo': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'role': 'switch'
            }),
        }

        labels = {
            'libro': 'Libro *',
            'num_inventario': 'Número de Inventario *',
            'nombre': 'Nombre del Ejemplar *',
            'num_ejemplar': 'Número de Ejemplar *',
            'estado_conservacion': 'Estado de Conservación *',
            'prestado': '¿Está prestado?',
            'activo': '¿Activo?',
        }

        help_texts = {
            'num_inventario': 'Código único de identificación del ejemplar',
            'num_ejemplar': 'Número secuencial del ejemplar dentro del mismo libro',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar solo libros activos
        self.fields['libro'].queryset = Libro.objects.filter(activo=True)

        # Ordenar libros por título
        self.fields['libro'].queryset = self.fields['libro'].queryset.order_by('titulo')

        # Establecer valores iniciales
        if not self.instance.pk:
            self.fields['activo'].initial = True
            self.fields['prestado'].initial = False

            # Obtener el próximo número de ejemplar disponible para el libro seleccionado
            libro_id = self.data.get('libro') if self.data else None
            if libro_id:
                try:
                    ultimo_ejemplar = Ejemplar.objects.filter(
                        libro_id=libro_id
                    ).order_by('-num_ejemplar').first()
                    if ultimo_ejemplar:
                        self.fields['num_ejemplar'].initial = ultimo_ejemplar.num_ejemplar + 1
                    else:
                        self.fields['num_ejemplar'].initial = 1
                except (ValueError, Ejemplar.DoesNotExist):
                    self.fields['num_ejemplar'].initial = 1

    def clean_num_inventario(self):
        num_inventario = self.cleaned_data.get('num_inventario')
        if num_inventario:
            # Verificar si el número de inventario ya existe
            queryset = Ejemplar.objects.filter(num_inventario=num_inventario)
            if self.instance.pk:
                queryset = queryset.exclude(pk=self.instance.pk)
            if queryset.exists():
                raise forms.ValidationError("Ya existe un ejemplar con este número de inventario.")
        return num_inventario

    def clean_num_ejemplar(self):
        num_ejemplar = self.cleaned_data.get('num_ejemplar')
        if num_ejemplar and num_ejemplar < 1:
            raise forms.ValidationError("El número de ejemplar debe ser mayor a 0.")
        return num_ejemplar

    def clean(self):
        cleaned_data = super().clean()
        libro = cleaned_data.get('libro')
        num_ejemplar = cleaned_data.get('num_ejemplar')

        # Verificar que el número de ejemplar sea único para este libro
        if libro and num_ejemplar:
            queryset = Ejemplar.objects.filter(
                libro=libro,
                num_ejemplar=num_ejemplar
            )
            if self.instance.pk:
                queryset = queryset.exclude(pk=self.instance.pk)
            if queryset.exists():
                self.add_error(
                    'num_ejemplar',
                    f"Ya existe un ejemplar con el número {num_ejemplar} para este libro."
                )

        return cleaned_data
