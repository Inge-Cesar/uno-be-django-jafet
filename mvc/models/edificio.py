from django.db import models

class Edificio(models.Model):
    id = models.AutoField(primary_key=True)
    codigo = models.CharField(max_length=50, unique=True)
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(null=True, blank=True)
    imagen = models.ImageField(upload_to='edificios/', null=True, blank=True)
    direccion = models.CharField(max_length=255, null=True, blank=True)
    telefono = models.CharField(max_length=20, null=True, blank=True)
    email_contacto = models.EmailField(null=True, blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        db_table = "edificio"

    def __str__(self):
        return self.nombre