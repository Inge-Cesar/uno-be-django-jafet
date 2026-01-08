from django.db import migrations

def insert_default_states(apps, schema_editor):
    EstadoIncidente = apps.get_model('mvc', 'EstadoIncidente')
    states = [
        {'nombre': 'Abierto', 'descripcion': 'El incidente ha sido reportado y está pendiente de revisión.', 'color_hex': '#3B82F6'}, # Azul
        {'nombre': 'En Proceso', 'descripcion': 'Se está trabajando en la solución del incidente.', 'color_hex': '#F59E0B'}, # Naranja
        {'nombre': 'Resuelto', 'descripcion': 'El problema ha sido solucionado.', 'color_hex': '#10B981'}, # Verde
        {'nombre': 'Cerrado', 'descripcion': 'El incidente ha sido verificado y cerrado definitivamente.', 'color_hex': '#6B7280'}, # Gris
    ]

    for state_data in states:
        EstadoIncidente.objects.get_or_create(
            nombre=state_data['nombre'],
            defaults={
                'descripcion': state_data['descripcion'],
                'color_hex': state_data['color_hex']
            }
        )

def remove_default_states(apps, schema_editor):
    EstadoIncidente = apps.get_model('mvc', 'EstadoIncidente')
    names = ['Abierto', 'En Proceso', 'Resuelto', 'Cerrado']
    EstadoIncidente.objects.filter(nombre__in=names).delete()

class Migration(migrations.Migration):

    dependencies = [
        ('mvc', '0017_insert_permissions'),
        ('mvc', '0018_incidente'), 
    ]

    operations = [
        migrations.RunPython(insert_default_states, remove_default_states),
    ]
