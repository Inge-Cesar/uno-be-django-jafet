from django.db import migrations

def insert_permissions(apps, schema_editor):
    Permiso = apps.get_model('mvc', 'Permiso')
    permissions = [
        # Auditoría
        {'nombre': 'Ver Auditoría', 'codigo': 'ver_auditoria', 'descripcion': 'Permite ver los registros de auditoría del sistema.'},
        
        # Incidentes
        {'nombre': 'Ver Incidentes', 'codigo': 'ver_incidentes', 'descripcion': 'Permite ver la lista de incidentes.'},
        {'nombre': 'Crear Incidente', 'codigo': 'crear_incidente', 'descripcion': 'Permite reportar nuevos incidentes.'},
        {'nombre': 'Editar Incidente', 'codigo': 'editar_incidente', 'descripcion': 'Permite editar incidentes existentes.'},
        {'nombre': 'Eliminar Incidente', 'codigo': 'eliminar_incidente', 'descripcion': 'Permite eliminar incidentes.'},
        
        # Estado Incidente
        {'nombre': 'Ver Estados de Incidente', 'codigo': 'ver_estados_incidente', 'descripcion': 'Permite ver los estados de incidente definidos.'},
        {'nombre': 'Crear Estado de Incidente', 'codigo': 'crear_estado_incidente', 'descripcion': 'Permite crear nuevos estados de incidente.'},
        {'nombre': 'Editar Estado de Incidente', 'codigo': 'editar_estado_incidente', 'descripcion': 'Permite editar estados de incidente existentes.'},
        {'nombre': 'Eliminar Estado de Incidente', 'codigo': 'eliminar_estado_incidente', 'descripcion': 'Permite eliminar estados de incidente.'},
        
        # Reportes
        {'nombre': 'Ver Reportes', 'codigo': 'ver_reportes', 'descripcion': 'Permite acceder al módulo de reportes.'},
    ]

    for perm_data in permissions:
        # Usamos update_or_create para evitar errores si se corre varias veces
        Permiso.objects.get_or_create(
            codigo=perm_data['codigo'],
            defaults={
                'nombre': perm_data['nombre'],
                'descripcion': perm_data['descripcion']
            }
        )

def remove_permissions(apps, schema_editor):
    Permiso = apps.get_model('mvc', 'Permiso')
    codes = [
        'ver_auditoria',
        'ver_incidentes', 'crear_incidente', 'editar_incidente', 'eliminar_incidente',
        'ver_estados_incidente', 'crear_estado_incidente', 'editar_estado_incidente', 'eliminar_estado_incidente',
        'ver_reportes'
    ]
    Permiso.objects.filter(codigo__in=codes).delete()

class Migration(migrations.Migration):

    dependencies = [
        ('mvc', '0016_estadoincidente'),
    ]

    operations = [
        migrations.RunPython(insert_permissions, remove_permissions),
    ]
