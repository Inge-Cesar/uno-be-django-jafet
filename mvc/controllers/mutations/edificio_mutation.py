import graphene
from django.db import IntegrityError
from django.db.models import ProtectedError
from mvc.models import Edificio, Auditoria
from utils.decorators import permission_required
from graphene_file_upload.scalars import Upload

# Definimos un tipo de GraphQL para el Edificio
class EdificioType(graphene.ObjectType):
    id = graphene.ID()
    codigo = graphene.String()
    nombre = graphene.String()
    descripcion = graphene.String()
    imagen = graphene.String()
    direccion = graphene.String()
    telefono = graphene.String()
    email_contacto = graphene.String()
    activo = graphene.Boolean()

    def resolve_imagen(self, info):
        """Resuelve la URL completa de la imagen."""
        if self.imagen:
            return info.context.build_absolute_uri(self.imagen.url)
        return None


class CreateEdificioMutation(graphene.Mutation):
    """Crea un nuevo edificio. Solo para administradores."""
    class Arguments:
        codigo = graphene.String(required=True)
        nombre = graphene.String(required=True)
        descripcion = graphene.String()
        imagen = Upload()
        direccion = graphene.String()
        telefono = graphene.String()
        email_contacto = graphene.String()
        activo = graphene.Boolean()

    edificio = graphene.Field(EdificioType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('crear_edificio')
    def mutate(self, info, codigo, nombre, **kwargs):
        # Validaciones de campos requeridos
        if not codigo or not codigo.strip():
            return CreateEdificioMutation(edificio=None, success=False, message="El código del edificio es obligatorio.")
        
        if not nombre or not nombre.strip():
            return CreateEdificioMutation(edificio=None, success=False, message="El nombre del edificio es obligatorio.")
        
        # Validar longitud del código
        if len(codigo) > 50:
            return CreateEdificioMutation(edificio=None, success=False, message="El código no puede exceder 50 caracteres.")
        
        # Validar que el código sea alfanumérico (puede incluir guiones y guiones bajos)
        import re
        if not re.match(r'^[A-Za-z0-9_-]+$', codigo):
            return CreateEdificioMutation(edificio=None, success=False, message="El código solo puede contener letras, números, guiones y guiones bajos.")
        
        # Validar longitud del nombre
        if len(nombre) > 150:
            return CreateEdificioMutation(edificio=None, success=False, message="El nombre no puede exceder 150 caracteres.")
        
        # Validar email si se proporciona
        if kwargs.get('email_contacto'):
            email = kwargs['email_contacto'].strip()
            if email and not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
                return CreateEdificioMutation(edificio=None, success=False, message="El formato del email no es válido.")
            kwargs['email_contacto'] = email
        
        # Validar teléfono si se proporciona
        if kwargs.get('telefono'):
            telefono = kwargs['telefono'].strip()
            if telefono and not re.match(r'^[0-9+\-\s()]+$', telefono):
                return CreateEdificioMutation(edificio=None, success=False, message="El teléfono solo puede contener números, espacios, paréntesis, guiones y el símbolo +.")
            if telefono and len(telefono) > 20:
                return CreateEdificioMutation(edificio=None, success=False, message="El teléfono no puede exceder 20 caracteres.")
            kwargs['telefono'] = telefono
        
        # Validar dirección si se proporciona
        if kwargs.get('direccion'):
            direccion = kwargs['direccion'].strip()
            if direccion and len(direccion) > 255:
                return CreateEdificioMutation(edificio=None, success=False, message="La dirección no puede exceder 255 caracteres.")
            kwargs['direccion'] = direccion
        
        try:
            edificio = Edificio.objects.create(codigo=codigo.strip(), nombre=nombre.strip(), **kwargs)
            # Auditoría
            audit_data = {k: v for k, v in kwargs.items() if k != 'imagen'}
            audit_data['codigo'] = codigo
            audit_data['nombre'] = nombre
            if 'imagen' in kwargs and kwargs['imagen'] is not None:
                audit_data['imagen'] = edificio.imagen.name
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='CREAR_EDIFICIO',
                tabla_afectada='edificio',
                registro_id=edificio.id,
                datos=audit_data
            )
            return CreateEdificioMutation(edificio=edificio, success=True, message="Edificio creado exitosamente.")
        except IntegrityError:
            return CreateEdificioMutation(edificio=None, success=False, message=f"El código de edificio '{codigo}' ya existe.")


class UpdateEdificioMutation(graphene.Mutation):
    """Actualiza un edificio existente. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)
        codigo = graphene.String()
        nombre = graphene.String()
        descripcion = graphene.String()
        imagen = Upload()
        direccion = graphene.String()
        telefono = graphene.String()
        email_contacto = graphene.String()
        activo = graphene.Boolean()

    edificio = graphene.Field(EdificioType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('editar_edificio')
    def mutate(self, info, id, **kwargs):
        # Validar que al menos un campo sea proporcionado para actualizar
        campos_actualizables = ['codigo', 'nombre', 'descripcion', 'imagen', 'direccion', 'telefono', 'email_contacto', 'activo']
        campos_proporcionados = {k: v for k, v in kwargs.items() if k in campos_actualizables and v is not None}
        
        if not campos_proporcionados:
            return UpdateEdificioMutation(edificio=None, success=False, message="Debe proporcionar al menos un campo para actualizar.")
        
        # Validaciones de campos específicos
        import re
        
        # Validar código si se proporciona
        if 'codigo' in kwargs and kwargs['codigo'] is not None:
            codigo = kwargs['codigo'].strip() if isinstance(kwargs['codigo'], str) else kwargs['codigo']
            if not codigo:
                return UpdateEdificioMutation(edificio=None, success=False, message="El código del edificio no puede estar vacío.")
            if len(codigo) > 50:
                return UpdateEdificioMutation(edificio=None, success=False, message="El código no puede exceder 50 caracteres.")
            if not re.match(r'^[A-Za-z0-9_-]+$', codigo):
                return UpdateEdificioMutation(edificio=None, success=False, message="El código solo puede contener letras, números, guiones y guiones bajos.")
            kwargs['codigo'] = codigo
        
        # Validar nombre si se proporciona
        if 'nombre' in kwargs and kwargs['nombre'] is not None:
            nombre = kwargs['nombre'].strip() if isinstance(kwargs['nombre'], str) else kwargs['nombre']
            if not nombre:
                return UpdateEdificioMutation(edificio=None, success=False, message="El nombre del edificio no puede estar vacío.")
            if len(nombre) > 150:
                return UpdateEdificioMutation(edificio=None, success=False, message="El nombre no puede exceder 150 caracteres.")
            kwargs['nombre'] = nombre
        
        # Validar email si se proporciona
        if 'email_contacto' in kwargs and kwargs['email_contacto'] is not None:
            email = kwargs['email_contacto'].strip() if isinstance(kwargs['email_contacto'], str) else kwargs['email_contacto']
            if email and not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
                return UpdateEdificioMutation(edificio=None, success=False, message="El formato del email no es válido.")
            kwargs['email_contacto'] = email
        
        # Validar teléfono si se proporciona
        if 'telefono' in kwargs and kwargs['telefono'] is not None:
            telefono = kwargs['telefono'].strip() if isinstance(kwargs['telefono'], str) else kwargs['telefono']
            if telefono and not re.match(r'^[0-9+\-\s()]+$', telefono):
                return UpdateEdificioMutation(edificio=None, success=False, message="El teléfono solo puede contener números, espacios, paréntesis, guiones y el símbolo +.")
            if telefono and len(telefono) > 20:
                return UpdateEdificioMutation(edificio=None, success=False, message="El teléfono no puede exceder 20 caracteres.")
            kwargs['telefono'] = telefono
        
        # Validar dirección si se proporciona
        if 'direccion' in kwargs and kwargs['direccion'] is not None:
            direccion = kwargs['direccion'].strip() if isinstance(kwargs['direccion'], str) else kwargs['direccion']
            if direccion and len(direccion) > 255:
                return UpdateEdificioMutation(edificio=None, success=False, message="La dirección no puede exceder 255 caracteres.")
            kwargs['direccion'] = direccion
        
        try:
            edificio = Edificio.objects.get(pk=id)

            # Si se sube una nueva imagen, eliminar la anterior
            if 'imagen' in kwargs and kwargs.get('imagen') is not None and edificio.imagen:
                edificio.imagen.delete(save=False)

            for key, value in kwargs.items():
                if value is not None:
                    setattr(edificio, key, value)
            edificio.save()

            # Auditoría
            audit_data = {k: v for k, v in kwargs.items() if k != 'imagen'}
            if 'imagen' in kwargs and kwargs['imagen'] is not None:
                audit_data['imagen'] = edificio.imagen.name
            Auditoria.objects.create(usuario_id=info.context.user_id, accion='ACTUALIZAR_EDIFICIO', tabla_afectada='edificio', registro_id=edificio.id, datos=audit_data)
            return UpdateEdificioMutation(edificio=edificio, success=True, message="Edificio actualizado exitosamente.")
        except Edificio.DoesNotExist:
            return UpdateEdificioMutation(edificio=None, success=False, message="El edificio no existe.")
        except IntegrityError:
            return UpdateEdificioMutation(edificio=None, success=False, message=f"El código de edificio '{kwargs.get('codigo')}' ya está en uso.")


class DeleteEdificioMutation(graphene.Mutation):
    """Elimina un edificio. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('eliminar_edificio')
    def mutate(self, info, id):
        try:
            edificio = Edificio.objects.get(pk=id)
            Auditoria.objects.create(usuario_id=info.context.user_id, accion='ELIMINAR_EDIFICIO', tabla_afectada='edificio', registro_id=edificio.id, datos={'codigo': edificio.codigo, 'nombre': edificio.nombre})
            if edificio.imagen:
                edificio.imagen.delete()
            edificio.delete()
            return DeleteEdificioMutation(success=True, message="Edificio eliminado exitosamente.")
        except Edificio.DoesNotExist:
            return DeleteEdificioMutation(success=False, message="El edificio no existe.")
        except ProtectedError:
            return DeleteEdificioMutation(success=False, message="No se puede eliminar el edificio porque está siendo utilizado, tiene espacios asociados.")