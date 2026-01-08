
import os
import django
import sys

# Set up Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from mvc.models import EstadoReserva

def run():
    print("Actualizando colores de estados...")
    
    # Definir colores para cada estado
    estados_colores = {
        'Pendiente': '#FFC107',    # Amber (Amarillo)
        'Confirmada': '#4CAF50',   # Green (Verde)
        'Rechazada': '#F44336',    # Red (Rojo)
        'Cancelada': '#9E9E9E',    # Grey (Gris)
        'En Espera': '#FF9800',    # Orange (Naranja oscuro/distintivo)
        'Inasistencia': '#000000', # Black (Negro)
    }

    try:
        for nombre, color in estados_colores.items():
            try:
                # Buscamos por nombre inexacto para ser flexibles
                estado = EstadoReserva.objects.get(nombre__iexact=nombre)
                estado.color_hex = color
                estado.save()
                print(f"✅ Estado '{estado.nombre}' actualizado con color {color}.")
            except EstadoReserva.DoesNotExist:
                print(f"⚠️  Estado '{nombre}' no encontrado. Se omitió.")
                
    except Exception as e:
        print(f"❌ Error inesperado: {e}")

if __name__ == '__main__':
    run()
