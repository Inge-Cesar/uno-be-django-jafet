from django.db import models

class EstadoIncidente(models.Model):
    """
    Define los posibles estados de un incidente.
    """
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50, unique=True, help_text="Nombre del estado (ej: Abierto, Cerrado)")
    descripcion = models.TextField(null=True, blank=True, help_text="Descripción detallada del estado.")
    color_hex = models.CharField(max_length=7, help_text="Color en formato hexadecimal (ej: #FF0000) para la UI.")

    class Meta:
        db_table = "estado_incidente"
        verbose_name = "Estado de Incidente"
        verbose_name_plural = "Estados de Incidentes"

    def __str__(self):
        return self.nombre
