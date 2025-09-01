from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from apps.inventario.models import Libro, Ejemplar


class BaseModel(models.Model):
    """Base model with common fields for all tables."""
    activo = models.BooleanField(default=True)

    class Meta:
        abstract = True


class Carrera(BaseModel):
    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nombre


class Prestador(BaseModel):
    TIPO_CHOICES = [
        ('alumno', 'Alumno'),
        ('docente', 'Docente'),
        ('externo', 'Externo'),
    ]
    nombre_apellido = models.CharField(max_length=150)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    carrera = models.ForeignKey(Carrera, on_delete=models.CASCADE, related_name='prestadores')
    telefono = models.CharField(max_length=20)
    cedula = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return f"{self.nombre_apellido} - {self.cedula}"


class Bibliotecario(BaseModel):
    nombre_apellido = models.CharField(max_length=100)
    username = models.CharField(max_length=100, default="initial")
    cedula = models.CharField(max_length=100, default="")
    email = models.CharField(max_length=100, default="")
    horario = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20)
    descripcion = models.CharField(max_length=100, default='descripcion')
    password = models.CharField(max_length=128, default='default')  # Debería ser hash
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return self.nombre_apellido


class RazonFinalizacion(BaseModel):
    razon = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.razon

def default_fecha_devolucion():
    return timezone.now() + timedelta(days=1)


class Prestamo(BaseModel):
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('devuelto', 'Devuelto'),
        ('moroso', 'Moroso'),
    ]

    bibliotecario = models.ForeignKey(Bibliotecario, on_delete=models.CASCADE, related_name='prestamos')
    prestador = models.ForeignKey(Prestador, on_delete=models.CASCADE, related_name='prestamos')
    ejemplar = models.ForeignKey(Ejemplar, on_delete=models.CASCADE)
    fecha_prestamo = models.DateTimeField(auto_now_add=True)
    fecha_devolucion = models.DateTimeField(default=default_fecha_devolucion)
    veces_modificado = models.PositiveIntegerField(default=0)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    dias_retraso = models.PositiveIntegerField(null=True, blank=True)
    razon_finalizacion = models.ForeignKey(RazonFinalizacion, on_delete=models.SET_NULL, null=True, blank=True,
                                           related_name='prestamos')
    observacion_prestamo = models.TextField(blank=True, null=True)
    observacion_morosa = models.TextField(blank=True, null=True)
    obs = models.CharField(max_length=100, default='none')

    @property
    def total_ejemplares(self):
        return self.ejemplares.count()

    @property
    def libros(self):
        return Libro.objects.filter(ejemplares__prestamos=self).distinct()

    def marcar_como_devuelto(self, razon_finalizacion=None, observaciones=None):
        """Marca el préstamo como devuelto correctamente"""
        if self.estado != 'pendiente':
            return False  # Solo se puede devolver si está pendiente

        self.estado = 'devuelto'
        self.fecha_devolucion_real = timezone.now()

        if razon_finalizacion:
            self.razon_finalizacion = razon_finalizacion

        if observaciones:
            self.observacion_prestamo = observaciones

        # Liberar el ejemplar
        self.ejemplar.prestado = False
        self.ejemplar.save()

        self.save()
        return True

    def marcar_como_moroso(self, razon_finalizacion=None, observaciones=None):
        """Marca el préstamo como moroso manualmente"""
        if self.estado != 'pendiente':
            return False  # Solo se puede marcar como moroso si está pendiente

        self.estado = 'moroso'

        if razon_finalizacion:
            self.razon_finalizacion = razon_finalizacion

        if observaciones:
            self.observacion_morosa = observaciones

        # El ejemplar sigue prestado (no se libera en morosidad)
        self.save()
        return True

    def save(self, *args, **kwargs):
        """Sobrescribir save para lógica adicional"""
        # Si es un nuevo préstamo, marcar el ejemplar como prestado
        if not self.pk and self.estado == 'pendiente':
            self.ejemplar.prestado = True
            self.ejemplar.save()

        # Auto-marcar como moroso si está pendiente y pasó la fecha
        if self.estado == 'pendiente' and timezone.now().date() > self.fecha_devolucion:
            self.estado = 'moroso'

        super().save(*args, **kwargs)

