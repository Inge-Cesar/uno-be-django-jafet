
import os
import django
import sys

# Set up Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from mvc.models import EstadoReserva

def run():
    print("Iniciando creación de estado 'En Espera'...")
    
    estado_nombre = "En Espera"
    descripcion = "La reserva está en lista de espera porque el horario ya está ocupado."

    try:
        estado, created = EstadoReserva.objects.get_or_create(
            nombre__iexact=estado_nombre,
            defaults={
                'nombre': estado_nombre,
                'descripcion': descripcion
            }
        )
        
        if created:
            print(f"✅ Estado '{estado.nombre}' CREADO exitosamente.")
        else:
            print(f"ℹ️  El estado '{estado.nombre}' YA EXISTÍA.")

    except Exception as e:
        print(f"❌ Error inesperado: {e}")

if __name__ == '__main__':
    run()
