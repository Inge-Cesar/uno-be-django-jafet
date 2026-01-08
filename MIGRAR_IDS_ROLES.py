"""
================================================================================
SCRIPT DE MIGRACIÓN DE IDS DE ROLES
================================================================================

PROPÓSITO:
----------
Este script reorganiza los IDs de los roles en la base de datos para que queden:
- ID 1: Admin
- ID 2: Encargado  
- ID 3: Docente

ANTES DE EJECUTAR:
------------------
1. Verificar los roles actuales en la base de datos
2. Hacer un BACKUP de la base de datos (IMPORTANTE!)
3. Asegurarse de que el servidor Django esté detenido

CÓMO EJECUTAR:
--------------
1. Abrir terminal en la carpeta del proyecto Django
2. Ejecutar: python intercambiar_roles.py
3. Verificar que los cambios sean correctos

ADVERTENCIAS:
-------------
⚠️ Este script modifica directamente la base de datos
⚠️ Actualiza las tablas: rol, usuario, rol_permiso
⚠️ Usa transacciones para garantizar consistencia
⚠️ Si algo falla, se hace rollback automático

================================================================================
"""

import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.db import connection, transaction
from mvc.models import Rol, Usuario

def intercambiar_roles():
    """
    Intercambia los IDs de roles en la base de datos.
    
    Proceso:
    1. Mueve las referencias de usuarios y permisos a IDs temporales
    2. Cambia los IDs de los roles
    3. Actualiza las referencias con los nuevos IDs
    4. Actualiza la secuencia de PostgreSQL
    """
    
    with transaction.atomic():
        cursor = connection.cursor()
        
        try:
            print("=" * 80)
            print("INICIANDO MIGRACIÓN DE IDS DE ROLES")
            print("=" * 80)
            print()
            
            # PASO 0: Mover referencias a IDs temporales
            # Esto evita conflictos de claves foráneas
            print("📋 PASO 0: Moviendo referencias a IDs temporales...")
            print("   - Actualizando tabla 'usuario'...")
            cursor.execute("UPDATE usuario SET rol_id = 9999 WHERE rol_id = 2")
            cursor.execute("UPDATE usuario SET rol_id = 9998 WHERE rol_id = 16")
            
            print("   - Actualizando tabla 'rol_permiso'...")
            cursor.execute("UPDATE rol_permiso SET rol_id = 9999 WHERE rol_id = 2")
            cursor.execute("UPDATE rol_permiso SET rol_id = 9998 WHERE rol_id = 16")
            print("   ✓ Referencias movidas a temporales\n")
            
            # PASO 1-3: Cambiar IDs de roles
            print("🔄 PASO 1-3: Reorganizando IDs de roles...")
            
            print("   - Moviendo rol ID 2 → temporal 1000")
            cursor.execute("UPDATE rol SET id = 1000 WHERE id = 2")
            
            print("   - Moviendo rol ID 16 → ID 2 (Encargado)")
            cursor.execute("UPDATE rol SET id = 2 WHERE id = 16")
            
            print("   - Moviendo rol temporal 1000 → ID 3 (Docente)")
            cursor.execute("UPDATE rol SET id = 3 WHERE id = 1000")
            print("   ✓ IDs de roles reorganizados\n")
            
            # PASO 4: Actualizar referencias con nuevos IDs
            print("🔗 PASO 4: Actualizando referencias con nuevos IDs...")
            
            print("   - Actualizando tabla 'usuario'...")
            cursor.execute("UPDATE usuario SET rol_id = 3 WHERE rol_id = 9999")  # Docentes
            cursor.execute("UPDATE usuario SET rol_id = 2 WHERE rol_id = 9998")  # Encargados
            
            print("   - Actualizando tabla 'rol_permiso'...")
            cursor.execute("UPDATE rol_permiso SET rol_id = 3 WHERE rol_id = 9999")  # Docentes
            cursor.execute("UPDATE rol_permiso SET rol_id = 2 WHERE rol_id = 9998")  # Encargados
            print("   ✓ Referencias actualizadas\n")
            
            # PASO 5: Actualizar secuencia de PostgreSQL
            print("⚙️  PASO 5: Actualizando secuencia de IDs...")
            cursor.execute("SELECT setval('rol_id_seq', 3, true)")
            print("   ✓ Secuencia actualizada (próximo ID será 4)\n")
            
            print("=" * 80)
            print("✅ MIGRACIÓN COMPLETADA EXITOSAMENTE")
            print("=" * 80)
            
        except Exception as e:
            print("\n" + "=" * 80)
            print("❌ ERROR EN LA MIGRACIÓN")
            print("=" * 80)
            print(f"Error: {e}")
            print("\n⚠️  Se hará ROLLBACK automático de todos los cambios")
            raise
    
    # Verificar los cambios
    print("\n" + "=" * 80)
    print("VERIFICACIÓN DE RESULTADOS")
    print("=" * 80)
    
    print("\n📊 Roles actuales:")
    print("-" * 40)
    roles = Rol.objects.all().order_by('id')
    for rol in roles:
        print(f"   ID: {rol.id} → {rol.nombre}")
    
    print("\n👥 Distribución de usuarios por rol:")
    print("-" * 40)
    for rol in roles:
        count = Usuario.objects.filter(rol_id=rol.id).count()
        print(f"   Rol {rol.id} ({rol.nombre}): {count} usuarios")
    
    print("\n" + "=" * 80)
    print("MIGRACIÓN FINALIZADA")
    print("=" * 80)
    print("\n✅ Los cambios se han guardado en la base de datos")
    print("✅ Puedes reiniciar el servidor Django ahora")
    print()

if __name__ == "__main__":
    print("\n⚠️  ADVERTENCIA: Este script modificará la base de datos")
    print("⚠️  Asegúrate de tener un BACKUP antes de continuar\n")
    
    respuesta = input("¿Deseas continuar? (escribe 'SI' para confirmar): ")
    
    if respuesta.upper() == 'SI':
        intercambiar_roles()
    else:
        print("\n❌ Operación cancelada por el usuario")
        print("   No se realizaron cambios en la base de datos\n")
