from django.db import models

class EstadoReserva(models.Model):
    """
    Define los posibles estados de una reserva (ej: Pendiente, Confirmada, Cancelada).
    """
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50, unique=True, help_text="Nombre del estado (ej: Confirmada)")
    descripcion = models.TextField(null=True, blank=True, help_text="Descripción detallada del estado.")
    color_hex = models.CharField(max_length=7, help_text="Color en formato hexadecimal (ej: #4CAF50) para la UI.")

    class Meta:
        db_table = "estado_reserva"

    def __str__(self):
        return self.nombre