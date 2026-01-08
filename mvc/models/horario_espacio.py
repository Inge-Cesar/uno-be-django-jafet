from django.db import models
from .espacio import Espacio

class HorarioEspacio(models.Model):
    DIA_SEMANA_CHOICES = [
        (0, 'Lunes'),
        (1, 'Martes'),
        (2, 'Miercoles'),
        (3, 'Jueves'),
        (4, 'Viernes'),
        (5, 'Sabado'),
        (6, 'Domingo'),
    ]

    id = models.AutoField(primary_key=True)
    espacio = models.ForeignKey(Espacio, on_delete=models.CASCADE, db_column="espacio_id")
    dia_semana = models.IntegerField(choices=DIA_SEMANA_CHOICES)
    horario_inicio = models.TimeField()
    horario_fin = models.TimeField()
    activo = models.BooleanField(default=True)

    class Meta:
        db_table = "horario_espacio"
        # Evita que se cree el mismo horario para el mismo día y espacio dos veces
        unique_together = ('espacio', 'dia_semana', 'horario_inicio', 'horario_fin')

    def __str__(self):
        return f"{self.espacio.nombre} - {self.get_dia_semana_display()}: {self.horario_inicio.strftime('%H:%M')} a {self.horario_fin.strftime('%H:%M')}"