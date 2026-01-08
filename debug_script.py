from django.conf import settings
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from mvc.models import Reserva, Espacio
from django.db.models import Count, F

print("--- Top Spaces RAW ---")
# Get top 5 reserved spaces
start_date = "2024-01-01" # arbitrary old date to catch all
data = (
    Reserva.objects
    # .filter(fecha_solicitud__gte=start_date) # Let's ignore date filter for now to just see valid spaces
    .values('espacio__id', 'espacio__nombre', 'espacio__tipo_espacio__nombre', 'espacio__edificio__nombre')
    .annotate(total=Count('id'))
    .order_by('-total')[:5]
)

for item in data:
    print(f"ID: {item['espacio__id']}")
    print(f"Name: '{item['espacio__nombre']}'")
    print(f"Type: '{item['espacio__tipo_espacio__nombre']}'")
    print(f"Bldg: '{item['espacio__edificio__nombre']}'")
    print("-" * 20)

print("\n--- Searching for 'Rafael' ---")
spaces = Espacio.objects.filter(nombre__icontains='Rafael')
for s in spaces:
    print(f"ID: {s.id}, Name: '{s.nombre}', Type: '{s.tipo_espacio.nombre if s.tipo_espacio else 'None'}'")
