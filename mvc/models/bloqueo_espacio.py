from django.db import models
from .espacio import Espacio
from .usuario import Usuario

class BloqueoEspacio(models.Model):
    TIPO_BLOQUEO_CHOICES = [
        ('MANTENIMIENTO', 'Mantenimiento'),
        ('EVENTO_ESPECIAL', 'Evento Especial'),
        ('CIERRE_ADMINISTRATIVO', 'Cierre Administrativo'),
        ('OTRO', 'Otro'),
    ]

    id = models.AutoField(primary_key=True)
    espacio = models.ForeignKey(Espacio, on_delete=models.CASCADE, db_column="espacio_id")
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField()
    motivo = models.TextField()
    tipo_bloqueo = models.CharField(max_length=50, choices=TIPO_BLOQUEO_CHOICES)
    creado_por = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL, # Mantiene el bloqueo si el usuario creador se elimina
        null=True,
        db_column="creado_por"
    )
    activo = models.BooleanField(default=True)

    class Meta:
        db_table = "bloqueo_espacio"

    def __str__(self):
        return f"Bloqueo de {self.espacio.nombre} - {self.fecha_inicio.strftime('%d/%m/%Y')} a {self.fecha_fin.strftime('%d/%m/%Y')}"