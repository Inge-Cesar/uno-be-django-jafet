from django.db import models
from .rol import Rol

class Usuario(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    correo = models.EmailField(unique=True)
    cedula_identidad = models.CharField(max_length=20, unique=True)
    codigo_institucional = models.CharField(max_length=50, unique=True)
    imagen = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    contrasena = models.CharField(max_length=128)  # Importante: Almacenar la contraseña hasheada
    rol = models.ForeignKey(
        Rol,
        on_delete=models.PROTECT,
        db_column="rol_id"
    )

    CARRERA_CHOICES = [
        ('BIOQUIMICA_FARMACIA', 'Bioquímica y Farmacia'),
        ('CONTADURIA', 'Contaduría'),
        ('DERECHO', 'Derecho'),
        ('ENFERMERIA', 'Enfermería'),
        ('FORESTAL', 'Forestal'),
        ('FISIOTERAPIA_KINESIOLOGIA', 'Fisioterapia y Kinesiología'),
        ('ING_SISTEMAS', 'Ingeniería de Sistemas'),
        ('MEDICINA', 'Medicina'),
        ('MERCADOTECNIA', 'Mercadotecnia'),
        ('ODONTOLOGIA', 'Odontología'),
        ('PROTESIS_DENTAL', 'Prótesis Dental'),
    ]

    carrera = models.CharField(
        max_length=50,
        choices=CARRERA_CHOICES,
        null=True,
        blank=True,
        help_text="Carrera del docente. Solo aplica si el rol es 'docente'."
    )

    class Meta:
        db_table = "usuario"

    def __str__(self):
        return f"{self.nombre} {self.apellido}"