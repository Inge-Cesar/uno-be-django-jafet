from django.db import models
from .usuario import Usuario
from .espacio import Espacio

class EncargadoEspacio(models.Model):
    """
    Modelo que asigna un usuario como encargado de un espacio específico.
    Esto crea una relación muchos a muchos entre Usuarios y Espacios.
    """
    id = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        db_column="usuario_id",
        # Opcional: Si quieres limitar en el admin de Django que solo se muestren usuarios con un rol específico.
        limit_choices_to={'rol__nombre': 'encargado'},
    )
    espacio = models.ForeignKey(
        Espacio,
        on_delete=models.CASCADE,
        db_column="espacio_id"
    )

    class Meta:
        db_table = "encargado_espacio"
        # Evita que se asigne el mismo usuario al mismo espacio dos veces.
        unique_together = ('usuario', 'espacio')

    def __str__(self):
        return f"{self.usuario.nombre} {self.usuario.apellido} -> {self.espacio.nombre}"