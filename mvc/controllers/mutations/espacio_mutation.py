import graphene
from django.db import IntegrityError
from django.db.models import ProtectedError
from mvc.models import Espacio, Edificio, TipoEspacio, Auditoria
from utils.decorators import permission_required
from graphene_file_upload.scalars import Upload
from .edificio_mutation import EdificioType
from .tipo_espacio_mutation import TipoEspacioType

# Definimos un tipo de GraphQL para el Espacio
class EspacioType(graphene.ObjectType):
    id = graphene.ID()
    edificio = graphene.Field(EdificioType)
    tipo_espacio = graphene.Field(TipoEspacioType)
    nombre = graphene.String()
    codigo = graphene.String()
    descripcion = graphene.String()
    imagen = graphene.String()
    capacidad = graphene.Int()
    piso = graphene.String()
    horario_inicio = graphene.Time()
    horario_fin = graphene.Time()
    anticipacion_min_dias = graphene.Int()
    activo = graphene.Boolean()

    def resolve_imagen(self, info):
        """Resuelve la URL completa de la imagen."""
        if self.imagen:
            return info.context.build_absolute_uri(self.imagen.url)
        return None


class CreateEspacioMutation(graphene.Mutation):
    """Crea un nuevo espacio. Solo para administradores."""
    class Arguments:
        edificio_id = graphene.ID(required=True)
        tipo_espacio_id = graphene.ID(required=True)
        nombre = graphene.String(required=True)
        codigo = graphene.String(required=True)
        descripcion = graphene.String()
        imagen = Upload()
        capacidad = graphene.Int(required=True)
        piso = graphene.String(required=True)
        horario_inicio = graphene.Time(required=True)
        horario_fin = graphene.Time(required=True)
        anticipacion_min_dias = graphene.Int()
        activo = graphene.Boolean()

    espacio = graphene.Field(EspacioType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('crear_espacio')
    def mutate(self, info, **kwargs):
        try:
            espacio = Espacio.objects.create(**kwargs)

            # Preparamos los datos para la auditoría
            audit_data = {k: v for k, v in kwargs.items() if k != 'imagen'}
            if 'imagen' in kwargs and kwargs['imagen'] is not None:
                audit_data['imagen'] = espacio.imagen.name
            
            for key, value in audit_data.items():
                if hasattr(value, 'isoformat'):
                    audit_data[key] = value.isoformat()

            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='CREAR_ESPACIO',
                tabla_afectada='espacio',
                registro_id=espacio.id,
                datos=audit_data
            )
            return CreateEspacioMutation(espacio=espacio, success=True, message="Espacio creado exitosamente.")
        except IntegrityError:
            return CreateEspacioMutation(espacio=None, success=False, message=f"El código de espacio '{kwargs.get('codigo')}' ya existe.")
        except (Edificio.DoesNotExist, TipoEspacio.DoesNotExist):
            return CreateEspacioMutation(espacio=None, success=False, message="El edificio o tipo de espacio especificado no existe.")


class UpdateEspacioMutation(graphene.Mutation):
    """Actualiza un espacio existente. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)
        edificio_id = graphene.ID()
        tipo_espacio_id = graphene.ID()
        nombre = graphene.String()
        codigo = graphene.String()
        descripcion = graphene.String()
        imagen = Upload()
        capacidad = graphene.Int()
        piso = graphene.String()
        horario_inicio = graphene.Time()
        horario_fin = graphene.Time()
        anticipacion_min_dias = graphene.Int()
        activo = graphene.Boolean()

    espacio = graphene.Field(EspacioType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('editar_espacio')
    def mutate(self, info, id, **kwargs):
        try:
            espacio = Espacio.objects.get(pk=id)

            # Si se sube una nueva imagen, eliminar la anterior
            if 'imagen' in kwargs and kwargs.get('imagen') is not None and espacio.imagen:
                espacio.imagen.delete(save=False)

            for key, value in kwargs.items():
                if value is not None:
                    setattr(espacio, key, value)
            espacio.save()

            # Preparamos los datos para la auditoría
            audit_data = {k: v for k, v in kwargs.items() if k != 'imagen'}
            if 'imagen' in kwargs and kwargs['imagen'] is not None:
                audit_data['imagen'] = espacio.imagen.name

            for key, value in audit_data.items():
                if hasattr(value, 'isoformat'):
                    audit_data[key] = value.isoformat()
            
            Auditoria.objects.create(usuario_id=info.context.user_id, accion='ACTUALIZAR_ESPACIO', tabla_afectada='espacio', registro_id=espacio.id, datos=audit_data)
            return UpdateEspacioMutation(espacio=espacio, success=True, message="Espacio actualizado exitosamente.")
        except Espacio.DoesNotExist:
            return UpdateEspacioMutation(espacio=None, success=False, message="El espacio no existe.")
        except IntegrityError:
            return UpdateEspacioMutation(espacio=None, success=False, message=f"El código de espacio '{kwargs.get('codigo')}' ya está en uso.")


class DeleteEspacioMutation(graphene.Mutation):
    """Elimina un espacio. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('eliminar_espacio')
    def mutate(self, info, id):
        try:
            espacio = Espacio.objects.get(pk=id)
            Auditoria.objects.create(usuario_id=info.context.user_id, accion='ELIMINAR_ESPACIO', tabla_afectada='espacio', registro_id=espacio.id, datos={'codigo': espacio.codigo, 'nombre': espacio.nombre})
            if espacio.imagen:
                espacio.imagen.delete()
            espacio.delete()
            return DeleteEspacioMutation(success=True, message="Espacio eliminado exitosamente.")
        except Espacio.DoesNotExist:
            return DeleteEspacioMutation(success=False, message="El espacio no existe.")
        except ProtectedError:
            return DeleteEspacioMutation(success=False, message="No se puede eliminar el espacio porque tiene registros asociados (ej: reservas).")