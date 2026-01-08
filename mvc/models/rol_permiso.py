from django.db import models
from .rol import Rol
from .permiso import Permiso

class RolPermiso(models.Model):
    id = models.AutoField(primary_key=True)
    rol = models.ForeignKey(
        Rol,
        on_delete=models.CASCADE,
        db_column="rol_id"
    )
    permiso = models.ForeignKey(
        Permiso,
        on_delete=models.CASCADE,
        db_column="permiso_id"
    )

    class Meta:
        db_table = "rol_permiso"
        unique_together = ('rol', 'permiso')