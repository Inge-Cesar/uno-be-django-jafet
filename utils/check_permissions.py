
import os
import django
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from mvc.models import Rol, RolPermiso, Permiso

def check_permissions():
    print("--- Diagnosticando Permisos ---")
    try:
        # Check permissions for 'Docente' (or similar)
        roles_to_check = ['Docente', 'Profesor']
        found = False
        for role_name in roles_to_check:
            rol = Rol.objects.filter(nombre__iexact=role_name).first()
            if rol:
                found = True
                print(f"Rol encontrado: {rol.nombre} (ID: {rol.id})")
                permisos = RolPermiso.objects.filter(rol=rol).select_related('permiso')
                if permisos.exists():
                    print("Permisos asignados:")
                    for rp in permisos:
                        print(f" - {rp.permiso.nombre} ({rp.permiso.codigo})")
                else:
                    print("ERROR: Este rol NO tiene permisos asignados.")
                
                # Check directly for 'ver_espacios'
                has_ver_espacios = permisos.filter(permiso__codigo='ver_espacios').exists()
                print(f"¿Tiene 'ver_espacios'? {'SÍ' if has_ver_espacios else 'NO'}")

                has_ver_encargados = permisos.filter(permiso__codigo='ver_encargados_espacio').exists()
                print(f"¿Tiene 'ver_encargados_espacio'? {'SÍ' if has_ver_encargados else 'NO'}")

                # Verify logic used in RolType
                print("--- Verificando logica de RolType ---")
                perms_via_resolver = Permiso.objects.filter(rolpermiso__rol=rol)
                print(f"Permisos encontrados via resolver: {perms_via_resolver.count()}")
                for p in perms_via_resolver:
                    print(f" - {p.codigo} (codename: {p.codigo})")
        
        if not found:
            print("No se encontró ningún rol con nombre 'Docente' o 'Profesor'.")
            print("Roles disponibles:")
            for r in Rol.objects.all():
                print(f" - {r.nombre}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    check_permissions()
