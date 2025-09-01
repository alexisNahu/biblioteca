from django.db import models
from django.utils import timezone


class BaseModel(models.Model):
    activo = models.BooleanField(default=True)

    class Meta:
        abstract = True


class Libro(BaseModel):
    titulo = models.CharField(max_length=255)
    autor = models.CharField(max_length=255)
    ano_publicacion = models.PositiveIntegerField()
    ciudad_lugar = models.CharField(max_length=100)
    editorial = models.CharField(max_length=100)
    cantidad = models.PositiveIntegerField()
    disponibilidad = models.BooleanField(default=True)  # Se actualizará automáticamente
    bibliografia = models.TextField(blank=True)
    tomo = models.PositiveIntegerField(default=1)
    isbn = models.CharField(max_length=20, blank=True, null=True, unique=True)
    edicion = models.CharField(max_length=50, blank=True, null=True)
    fecha_ingreso = models.DateTimeField(auto_now_add=True)
    observaciones = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.titulo} ({self.autor}) - {self.cantidad} disponibles"

    def actualizar_disponibilidad(self):
        # La disponibilidad depende de cuántos ejemplares activos no están prestados
        ejemplares_disponibles = self.ejemplares.filter(activo=True, prestado=False).count()
        self.cantidad = ejemplares_disponibles
        self.disponibilidad = ejemplares_disponibles > 0
        self.save()


class Ejemplar(BaseModel):
    libro = models.ForeignKey(Libro, on_delete=models.CASCADE, related_name='ejemplares')
    num_inventario = models.CharField(max_length=50, unique=True)
    nombre = models.CharField(max_length=255)
    num_ejemplar = models.PositiveIntegerField()
    estado_conservacion = models.CharField(
        max_length=50,
        choices=[
            ('nuevo', 'Nuevo'),
            ('bueno', 'Bueno'),
            ('regular', 'Regular'),
            ('malo', 'Malo')
        ],
        default='bueno'
    )
    fecha_registro = models.DateTimeField(auto_now_add=True)
    ultima_actualizacion = models.DateTimeField(auto_now=True)
    prestado = models.BooleanField(default=False)  # Nuevo campo para controlar préstamo

    def __str__(self):
        return f"{self.libro.titulo} - num_inventario:{self.num_inventario}"

    def marcar_como_prestado(self):
        if not self.prestado:
            self.prestado = True
            self.save()
            self.libro.actualizar_disponibilidad()

    def devolver(self):
        if self.prestado:
            self.prestado = False
            self.save()
            self.libro.actualizar_disponibilidad()
