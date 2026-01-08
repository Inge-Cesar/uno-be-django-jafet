
import os
import django
import sys

# Set up Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from mvc.models import Rol, Permiso, RolPermiso

def run():
    print("Iniciando asignación de permisos...")
    
    try:
        # 1. Obtener Rol Encargado (ID 2)
        try:
            encargado = Rol.objects.get(pk=2)
            print(f"✅ Rol encontrado: {encargado.nombre} (ID: {encargado.id})")
        except Rol.DoesNotExist:
            print("❌ Error: No se encontró el Rol con ID 2.")
            return

        # 2. Definir permisos a asignar
        permisos_necesarios = [
            {
                'codigo': 'ver_horarios_espacio',
                'nombre': 'Ver Horarios de Espacio',
                'descripcion': 'Permite ver los horarios de los espacios'
            },
            # Podemos agregar más si faltaran
        ]

        for p_data in permisos_necesarios:
            # Buscar o Crear el Permiso
            permiso, created = Permiso.objects.get_or_create(
                codigo=p_data['codigo'],
                defaults={
                    'nombre': p_data['nombre'],
                    'descripcion': p_data['descripcion']
                }
            )
            
            if created:
                print(f"✅ Permiso creado: {permiso.nombre} ({permiso.codigo})")
            else:
                print(f"ℹ️  Permiso existente: {permiso.nombre} ({permiso.codigo})")

            # Asignar al Rol
            rp, created = RolPermiso.objects.get_or_create(rol=encargado, permiso=permiso)
            if created:
                print(f"✅ Permiso '{permiso.nombre}' ASIGNADO al rol '{encargado.nombre}'.")
            else:
                print(f"ℹ️  El rol '{encargado.nombre}' YA TENÍA el permiso '{permiso.nombre}'.")

    except Exception as e:
        print(f"❌ Error inesperado: {e}")

if __name__ == '__main__':
    run()
