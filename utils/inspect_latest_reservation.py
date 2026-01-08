
import os
import django
import sys
from django.utils import timezone

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from mvc.models import Reserva, Usuario

def inspect_latest_reservation():
    print("--- Inspeccionando la Última Reserva ---")
    try:
        reserva = Reserva.objects.select_related('usuario', 'estado_reserva').order_by('-id').first()
        if not reserva:
            print("No se encontraron reservas en la base de datos.")
            return

        print(f"ID: {reserva.id}")
        print(f"Código: {reserva.codigo}")
        print(f"Creado por: {reserva.usuario.nombre} {reserva.usuario.apellido} (ID: {reserva.usuario.id})")
        print(f"Estado: {reserva.estado_reserva.nombre}")
        print(f"Inicio: {reserva.hora_inicio} (Timezone: {reserva.hora_inicio.tzinfo})")
        print(f"Fin: {reserva.hora_fin}")
        print(f"Ahora (Server): {timezone.now()}")
        
        passed = reserva.hora_inicio < timezone.now()
        print(f"¿Ya pasó/inició?: {'SÍ' if passed else 'NO'}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    inspect_latest_reservation()
