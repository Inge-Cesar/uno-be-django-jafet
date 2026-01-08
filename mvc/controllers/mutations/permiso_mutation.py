import graphene
from django.db import IntegrityError
from mvc.models import Permiso, Auditoria
from utils.decorators import permission_required

# Definimos un tipo de GraphQL para el Permiso
class PermisoType(graphene.ObjectType):
    id = graphene.ID()
    nombre = graphene.String()
    codigo = graphene.String()
    descripcion = graphene.String()
    codename = graphene.String()

    def resolve_codename(self, info):
        return self.codigo


class CreatePermisoMutation(graphene.Mutation):
    """Crea un nuevo permiso. Solo para administradores."""
    class Arguments:
        nombre = graphene.String(required=True)
        codigo = graphene.String(required=True)
        descripcion = graphene.String()

    permiso = graphene.Field(PermisoType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('crear_permiso')
    def mutate(self, info, nombre, codigo, descripcion=None):
        try:
            permiso = Permiso.objects.create(nombre=nombre, codigo=codigo, descripcion=descripcion)
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='CREAR',
                tabla_afectada='permiso',
                registro_id=permiso.id,
                datos={'nombre': nombre, 'codigo': codigo, 'descripcion': descripcion}
            )
            return CreatePermisoMutation(permiso=permiso, success=True, message="Permiso creado exitosamente.")
        except IntegrityError:
            return CreatePermisoMutation(permiso=None, success=False, message=f"El permiso con ese nombre o código ya existe.")


class UpdatePermisoMutation(graphene.Mutation):
    """Actualiza un permiso existente. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)
        nombre = graphene.String()
        codigo = graphene.String()
        descripcion = graphene.String()

    permiso = graphene.Field(PermisoType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('editar_permiso')
    def mutate(self, info, id, nombre=None, codigo=None, descripcion=None):
        try:
            permiso = Permiso.objects.get(pk=id)
            permiso.nombre = nombre if nombre is not None else permiso.nombre
            permiso.codigo = codigo if codigo is not None else permiso.codigo
            permiso.descripcion = descripcion if descripcion is not None else permiso.descripcion
            permiso.save()
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ACTUALIZAR',
                tabla_afectada='permiso',
                registro_id=permiso.id,
                datos={'nombre': permiso.nombre, 'codigo': permiso.codigo, 'descripcion': permiso.descripcion}
            )
            return UpdatePermisoMutation(permiso=permiso, success=True, message="Permiso actualizado exitosamente.")
        except Permiso.DoesNotExist:
            return UpdatePermisoMutation(permiso=None, success=False, message="El permiso no existe.")
        except IntegrityError:
            return UpdatePermisoMutation(permiso=None, success=False, message=f"El nombre o código del permiso ya está en uso.")


class DeletePermisoMutation(graphene.Mutation):
    """Elimina un permiso. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('eliminar_permiso')
    def mutate(self, info, id):
        try:
            permiso = Permiso.objects.get(pk=id)
            # Auditoría
            Auditoria.objects.create(usuario_id=info.context.user_id, accion='ELIMINAR', tabla_afectada='permiso', registro_id=permiso.id, datos={'nombre': permiso.nombre, 'codigo': permiso.codigo})
            permiso.delete()
            return DeletePermisoMutation(success=True, message="Permiso eliminado exitosamente.")
        except Permiso.DoesNotExist:
            return DeletePermisoMutation(success=False, message="El permiso no existe.")