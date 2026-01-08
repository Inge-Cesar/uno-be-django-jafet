"""
Script de prueba para verificar el CRUD de Edificio
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from mvc.models import Edificio

def test_edificio_crud():
    print("=== Prueba CRUD de Edificio ===\n")
    
    # 1. CREATE - Crear un edificio de prueba
    print("1. CREATE - Creando edificio de prueba...")
    try:
        edificio_test = Edificio.objects.create(
            codigo="TEST-001",
            nombre="Edificio de Prueba",
            descripcion="Este es un edificio de prueba",
            direccion="Calle Falsa 123",
            telefono="12345678",
            email_contacto="test@edificio.com",
            activo=True
        )
        print(f"   ✓ Edificio creado: ID={edificio_test.id}, Código={edificio_test.codigo}")
    except Exception as e:
        print(f"   ✗ Error al crear: {e}")
        return
    
    # 2. READ - Leer el edificio
    print("\n2. READ - Leyendo edificio...")
    try:
        edificio = Edificio.objects.get(codigo="TEST-001")
        print(f"   ✓ Edificio encontrado: {edificio.nombre}")
        print(f"     - Dirección: {edificio.direccion}")
        print(f"     - Teléfono: {edificio.telefono}")
        print(f"     - Email: {edificio.email_contacto}")
        print(f"     - Activo: {edificio.activo}")
    except Exception as e:
        print(f"   ✗ Error al leer: {e}")
    
    # 3. UPDATE - Actualizar el edificio
    print("\n3. UPDATE - Actualizando edificio...")
    try:
        edificio.nombre = "Edificio de Prueba Actualizado"
        edificio.telefono = "87654321"
        edificio.save()
        
        # Verificar actualización
        edificio_actualizado = Edificio.objects.get(codigo="TEST-001")
        print(f"   ✓ Edificio actualizado:")
        print(f"     - Nuevo nombre: {edificio_actualizado.nombre}")
        print(f"     - Nuevo teléfono: {edificio_actualizado.telefono}")
    except Exception as e:
        print(f"   ✗ Error al actualizar: {e}")
    
    # 4. LIST - Listar todos los edificios
    print("\n4. LIST - Listando todos los edificios...")
    try:
        edificios = Edificio.objects.all()
        print(f"   ✓ Total de edificios: {edificios.count()}")
        for e in edificios:
            print(f"     - ID: {e.id}, Código: {e.codigo}, Nombre: {e.nombre}, Activo: {e.activo}")
    except Exception as e:
        print(f"   ✗ Error al listar: {e}")
    
    # 5. DELETE - Eliminar el edificio de prueba
    print("\n5. DELETE - Eliminando edificio de prueba...")
    try:
        edificio_test.delete()
        print(f"   ✓ Edificio eliminado correctamente")
        
        # Verificar que ya no existe
        existe = Edificio.objects.filter(codigo="TEST-001").exists()
        if not existe:
            print(f"   ✓ Verificado: El edificio ya no existe en la BD")
        else:
            print(f"   ✗ Error: El edificio aún existe")
    except Exception as e:
        print(f"   ✗ Error al eliminar: {e}")
    
    print("\n=== Prueba completada ===")

if __name__ == "__main__":
    test_edificio_crud()
