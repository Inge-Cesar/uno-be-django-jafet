import graphene
from django.db import IntegrityError
from django.db.models import ProtectedError
from mvc.models import TipoEspacio, Auditoria
from utils.decorators import permission_required

# Definimos un tipo de GraphQL para el TipoEspacio que será devuelto
class TipoEspacioType(graphene.ObjectType):
    id = graphene.ID()
    nombre = graphene.String()
    descripcion = graphene.String()


class CreateTipoEspacioMutation(graphene.Mutation):
    """Crea un nuevo tipo de espacio. Solo para administradores."""
    class Arguments:
        nombre = graphene.String(required=True)
        descripcion = graphene.String()

    tipo_espacio = graphene.Field(TipoEspacioType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('crear_tipo_espacio')
    def mutate(self, info, nombre, descripcion=None):
        try:
            tipo_espacio = TipoEspacio.objects.create(nombre=nombre, descripcion=descripcion)
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='CREAR_TIPO_ESPACIO',
                tabla_afectada='tipo_espacio',
                registro_id=tipo_espacio.id,
                datos={'nombre': nombre, 'descripcion': descripcion}
            )
            return CreateTipoEspacioMutation(tipo_espacio=tipo_espacio, success=True, message="Tipo de espacio creado exitosamente.")
        except IntegrityError:
            return CreateTipoEspacioMutation(tipo_espacio=None, success=False, message=f"El tipo de espacio '{nombre}' ya existe.")


class UpdateTipoEspacioMutation(graphene.Mutation):
    """Actualiza un tipo de espacio existente. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)
        nombre = graphene.String()
        descripcion = graphene.String()

    tipo_espacio = graphene.Field(TipoEspacioType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('editar_tipo_espacio')
    def mutate(self, info, id, nombre=None, descripcion=None):
        try:
            tipo_espacio = TipoEspacio.objects.get(pk=id)
            tipo_espacio.nombre = nombre if nombre is not None else tipo_espacio.nombre
            tipo_espacio.descripcion = descripcion if descripcion is not None else tipo_espacio.descripcion
            tipo_espacio.save()
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ACTUALIZAR_TIPO_ESPACIO',
                tabla_afectada='tipo_espacio',
                registro_id=tipo_espacio.id,
                datos={'nombre': tipo_espacio.nombre, 'descripcion': tipo_espacio.descripcion}
            )
            return UpdateTipoEspacioMutation(tipo_espacio=tipo_espacio, success=True, message="Tipo de espacio actualizado exitosamente.")
        except TipoEspacio.DoesNotExist:
            return UpdateTipoEspacioMutation(tipo_espacio=None, success=False, message="El tipo de espacio no existe.")
        except IntegrityError:
            return UpdateTipoEspacioMutation(tipo_espacio=None, success=False, message=f"El nombre '{nombre}' ya está en uso.")


class DeleteTipoEspacioMutation(graphene.Mutation):
    """Elimina un tipo de espacio. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('eliminar_tipo_espacio')
    def mutate(self, info, id):
        try:
            tipo_espacio = TipoEspacio.objects.get(pk=id)
            # Auditoría
            Auditoria.objects.create(usuario_id=info.context.user_id, accion='ELIMINAR_TIPO_ESPACIO', tabla_afectada='tipo_espacio', registro_id=tipo_espacio.id, datos={'nombre': tipo_espacio.nombre})
            tipo_espacio.delete()
            return DeleteTipoEspacioMutation(success=True, message="Tipo de espacio eliminado exitosamente.")
        except TipoEspacio.DoesNotExist:
            return DeleteTipoEspacioMutation(success=False, message="El tipo de espacio no existe.")
        except ProtectedError:
            return DeleteTipoEspacioMutation(success=False, message="No se puede eliminar porque está siendo utilizado por otros registros.")