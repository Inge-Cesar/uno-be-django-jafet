from django.db import models
from .edificio import Edificio
from .tipo_espacio import TipoEspacio

class Espacio(models.Model):
    id = models.AutoField(primary_key=True)
    edificio = models.ForeignKey(
        Edificio,
        on_delete=models.PROTECT, # Evita eliminar un edificio si tiene espacios
        db_column="edificio_id"
    )
    tipo_espacio = models.ForeignKey(
        TipoEspacio,
        on_delete=models.PROTECT, # Evita eliminar un tipo si está en uso
        db_column="tipo_espacio_id"
    )
    nombre = models.CharField(max_length=150)
    codigo = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField(null=True, blank=True)
    imagen = models.ImageField(upload_to='espacios/', null=True, blank=True)
    capacidad = models.IntegerField()
    piso = models.CharField(max_length=50)
    horario_inicio = models.TimeField()
    horario_fin = models.TimeField()
    anticipacion_min_dias = models.IntegerField(default=1)
    activo = models.BooleanField(default=True)

    class Meta:
        db_table = "espacio"

    def __str__(self):
        return f"{self.nombre} ({self.edificio.nombre})"