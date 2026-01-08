from django.db import models
from .usuario import Usuario

class Auditoria(models.Model):
    id = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        db_column="usuario_id"
    )
    accion = models.CharField(max_length=50)
    tabla_afectada = models.CharField(max_length=100)
    registro_id = models.IntegerField()
    datos = models.JSONField(null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "auditoria"

    def __str__(self):
        return f"{self.fecha} - {self.usuario} - {self.accion}"