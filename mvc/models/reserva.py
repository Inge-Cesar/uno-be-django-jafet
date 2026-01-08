import uuid
from django.db import models
from .usuario import Usuario
from .espacio import Espacio
from .estado_reserva import EstadoReserva

class Reserva(models.Model):
    """
    Modelo principal para gestionar las reservas de espacios.
    """
    id = models.AutoField(primary_key=True)
    codigo = models.CharField(max_length=12, unique=True, editable=False, help_text="Código único de la reserva, generado automáticamente.")
    fecha_solicitud = models.DateTimeField(auto_now_add=True, help_text="Fecha y hora en que se creó la solicitud de reserva.")
    
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='reservas_solicitadas',
        db_column="usuario_id",
        help_text="Usuario que realiza la reserva."
    )
    espacio = models.ForeignKey(
        Espacio,
        on_delete=models.CASCADE,
        db_column="espacio_id",
        help_text="Espacio que se está reservando."
    )
    estado_reserva = models.ForeignKey(
        EstadoReserva,
        on_delete=models.PROTECT,
        db_column="estado_reserva_id",
        help_text="Estado actual de la reserva (ej: Pendiente, Confirmada)."
    )
    
    cantidad_personas = models.IntegerField(default=1, help_text="Cantidad de personas para la reserva.")
    
    
    hora_inicio = models.DateTimeField(help_text="Fecha y hora de inicio de la reserva.")
    hora_fin = models.DateTimeField(help_text="Fecha y hora de finalización de la reserva.")
    motivo = models.TextField(help_text="Motivo o propósito de la reserva.")
    
    aprobado_por = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='reservas_gestionadas',
        db_column="aprobado_por",
        help_text="Usuario (encargado/admin) que aprueba o rechaza la reserva."
    )
    fecha_aprobacion = models.DateTimeField(null=True, blank=True, help_text="Fecha y hora en que se aprueba o rechaza la reserva.")
    motivo_rechazo = models.TextField(null=True, blank=True, help_text="Razón por la cual la reserva fue rechazada.")

    class Meta:
        db_table = "reserva"

    def save(self, *args, **kwargs):
        if not self.codigo:
            self.codigo = uuid.uuid4().hex[:10].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Reserva {self.codigo} - {self.espacio.nombre}"