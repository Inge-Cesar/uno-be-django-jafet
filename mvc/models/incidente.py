from django.db import models
from .reserva import Reserva
from .usuario import Usuario
from .estado_incidente import EstadoIncidente

class Incidente(models.Model):
    """
    Modelo para gestionar incidentes reportados en el sistema.
    """
    # Definición de opciones para severidad
    SEVERIDAD_CHOICES = [
        ('BAJA', 'Baja'),
        ('MEDIA', 'Media'),
        ('ALTA', 'Alta'),
        ('CRITICA', 'Crítica'),
    ]

    # Definición de opciones para responsabilidad
    RESPONSABILIDAD_CHOICES = [
        ('USUARIO', 'Usuario'),
        ('INSTITUCION', 'Institución'),
        ('TERCERO', 'Tercero'),
        ('OTRO', 'Otro'),
    ]

    id = models.AutoField(primary_key=True)
    reserva = models.ForeignKey(
        Reserva,
        on_delete=models.CASCADE,
        related_name='incidentes',
        db_column="reserva_id",
        help_text="Reserva asociada al incidente."
    )
    descripcion = models.TextField(help_text="Descripción detallada del incidente.")
    fecha_reporte = models.DateTimeField(auto_now_add=True, help_text="Fecha y hora automática del reporte.")
    
    reportado_por = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='incidentes_reportados',
        db_column="reportado_por",
        help_text="Usuario que reporta el incidente."
    )
    
    responsabilidad = models.CharField(
        max_length=20,
        choices=RESPONSABILIDAD_CHOICES,
        default='USUARIO',
        help_text="Quién es el responsable del incidente."
    )
    
    estado_incidente = models.ForeignKey(
        EstadoIncidente,
        on_delete=models.PROTECT,
        db_column="estado_incidente_id",
        help_text="Estado actual del incidente."
    )
    
    severidad = models.CharField(
        max_length=10,
        choices=SEVERIDAD_CHOICES,
        default='BAJA',
        help_text="Nivel de severidad del incidente."
    )
    
    costo_estimado = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True,
        help_text="Costo estimado de reparación o daños."
    )
    
    fecha_cierre = models.DateTimeField(null=True, blank=True, help_text="Fecha en que se cerró o resolvió el incidente.")
    
    resuelto_por = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='incidentes_resueltos',
        db_column="resuelto_por",
        help_text="Usuario que resolvió el incidente."
    )
    
    acciones_tomadas = models.TextField(null=True, blank=True, help_text="Acciones que se tomaron para resolver el incidente.")
    observaciones = models.TextField(null=True, blank=True, help_text="Observaciones adicionales sobre el incidente.")

    class Meta:
        db_table = "incidente"
        verbose_name = "Incidente"
        verbose_name_plural = "Incidentes"

    def __str__(self):
        return f"Incidente {self.id} - {self.reserva.codigo}"
