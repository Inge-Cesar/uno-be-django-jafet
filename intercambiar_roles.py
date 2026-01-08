"""
Script para intercambiar los IDs de los roles en la base de datos.
Cambia:
- Rol ID 2 (docente) → ID 3
- Rol ID 16 (encargado) → ID 2
"""

import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.db import connection, transaction
from mvc.models import Rol

def intercambiar_roles():
    with transaction.atomic():
        cursor = connection.cursor()
        
        try:
            print("=== Iniciando intercambio de roles ===\n")
            
            # Paso 0: Actualizar referencias en tablas relacionadas primero
            print("Paso 0a: Actualizando referencias en tabla usuario...")
            cursor.execute("UPDATE usuario SET rol_id = 9999 WHERE rol_id = 2")
            cursor.execute("UPDATE usuario SET rol_id = 9998 WHERE rol_id = 16")
            
            print("Paso 0b: Actualizando referencias en tabla rol_permiso...")
            cursor.execute("UPDATE rol_permiso SET rol_id = 9999 WHERE rol_id = 2")
            cursor.execute("UPDATE rol_permiso SET rol_id = 9998 WHERE rol_id = 16")
            
            # Paso 1: Cambiar IDs de roles
            print("Paso 1: Moviendo rol ID 2 a temporal 1000...")
            cursor.execute("UPDATE rol SET id = 1000 WHERE id = 2")
            
            print("Paso 2: Moviendo rol ID 16 a ID 2...")
            cursor.execute("UPDATE rol SET id = 2 WHERE id = 16")
            
            print("Paso 3: Moviendo rol ID 1000 a ID 3...")
            cursor.execute("UPDATE rol SET id = 3 WHERE id = 1000")
            
            # Paso 4: Actualizar las referencias de vuelta con los nuevos IDs
            print("Paso 4a: Actualizando referencias en usuario con nuevos IDs...")
            cursor.execute("UPDATE usuario SET rol_id = 3 WHERE rol_id = 9999")
            cursor.execute("UPDATE usuario SET rol_id = 2 WHERE rol_id = 9998")
            
            print("Paso 4b: Actualizando referencias en rol_permiso con nuevos IDs...")
            cursor.execute("UPDATE rol_permiso SET rol_id = 3 WHERE rol_id = 9999")
            cursor.execute("UPDATE rol_permiso SET rol_id = 2 WHERE rol_id = 9998")
            
            # Paso 5: Actualizar la secuencia
            print("Paso 5: Actualizando secuencia...")
            cursor.execute("SELECT setval('rol_id_seq', 3, true)")
            
            print("\n✓ Roles intercambiados exitosamente!")
            
        except Exception as e:
            print(f"\n✗ Error: {e}")
            raise
    
    # Verificar los cambios
    print("\n=== Roles actuales ===")
    roles = Rol.objects.all().order_by('id')
    for rol in roles:
        print(f"ID: {rol.id}, Nombre: {rol.nombre}")
    
    # Verificar usuarios
    from mvc.models import Usuario
    print("\n=== Conteo de usuarios por rol ===")
    for rol in roles:
        count = Usuario.objects.filter(rol_id=rol.id).count()
        print(f"Rol {rol.id} ({rol.nombre}): {count} usuarios")

if __name__ == "__main__":
    intercambiar_roles()
