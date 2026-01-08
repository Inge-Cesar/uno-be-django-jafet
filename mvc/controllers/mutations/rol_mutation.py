import graphene
from django.db import IntegrityError
from django.db.models import ProtectedError
from mvc.models import Rol, Auditoria, Permiso
from utils.decorators import permission_required

# Importamos PermisoType dentro de una función o usando una cadena para evitar importación circular si fuera necesario,
# pero dado que rol_mutation es importado por usuario_mutation, y permiso_mutation no parece importar rol_mutation,
# intentaremos importarlo directamente. Si hay ciclo, usaremos lazy import.
# Verificando imports:
# rol_mutation -> models (Rol, Auditoria)
# usuario_mutation -> models, rol_mutation
# permiso_mutation -> models (Permiso, Auditoria)
# Parece seguro importar PermisoType de permiso_mutation aquí.

from .permiso_mutation import PermisoType

# Definimos un tipo de GraphQL para el Rol que será devuelto por las mutaciones
class RolType(graphene.ObjectType):
    id = graphene.ID()
    nombre = graphene.String()
    descripcion = graphene.String()
    permisos = graphene.List(PermisoType)

    def resolve_permisos(self, info):
        # self es la instancia del modelo Rol
        # Accedemos a los permisos a través de la relación ManyToMany o intermedia
        # El modelo Rol no tiene una relación directa definida en el snippet que vi,
        # pero RolPermiso conecta Rol y Permiso.
        # Django permite acceder a relaciones inversas si están definidas.
        # En RolPermiso: role = ForeignKey(Rol, related_name=?)
        # Si no hay related_name, el default es rolpermiso_set.
        # Vamos a consultar los permisos a través de RolPermiso.
        
        # O mejor aún, consultamos los Permisos que tienen un RolPermiso asociado a este rol.
        return Permiso.objects.filter(rolpermiso__rol=self)


class CreateRolMutation(graphene.Mutation):
    """Crea un nuevo rol. Solo para administradores."""
    class Arguments:
        nombre = graphene.String(required=True)
        descripcion = graphene.String()

    rol = graphene.Field(RolType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('crear_rol')
    def mutate(self, info, nombre, descripcion=None):
        try:
            rol = Rol.objects.create(nombre=nombre, descripcion=descripcion)
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='CREAR',
                tabla_afectada='rol',
                registro_id=rol.id,
                datos={'nombre': nombre, 'descripcion': descripcion}
            )
            return CreateRolMutation(rol=rol, success=True, message="Rol creado exitosamente.")
        except IntegrityError:
            return CreateRolMutation(rol=None, success=False, message=f"El rol '{nombre}' ya existe.")


class UpdateRolMutation(graphene.Mutation):
    """Actualiza un rol existente. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)
        nombre = graphene.String()
        descripcion = graphene.String()

    rol = graphene.Field(RolType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('editar_rol')
    def mutate(self, info, id, nombre=None, descripcion=None):
        try:
            rol = Rol.objects.get(pk=id)
            rol.nombre = nombre if nombre is not None else rol.nombre
            rol.descripcion = descripcion if descripcion is not None else rol.descripcion
            rol.save()
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ACTUALIZAR',
                tabla_afectada='rol',
                registro_id=rol.id,
                datos={'nombre': rol.nombre, 'descripcion': rol.descripcion}
            )
            return UpdateRolMutation(rol=rol, success=True, message="Rol actualizado exitosamente.")
        except Rol.DoesNotExist:
            return UpdateRolMutation(rol=None, success=False, message="El rol no existe.")
        except IntegrityError:
            return UpdateRolMutation(rol=None, success=False, message=f"El nombre de rol '{nombre}' ya está en uso.")


class DeleteRolMutation(graphene.Mutation):
    """Elimina un rol. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('eliminar_rol')
    def mutate(self, info, id):
        try:
            rol = Rol.objects.get(pk=id)
            # Auditoría: registrar la acción ANTES de eliminar el objeto
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ELIMINAR',
                tabla_afectada='rol',
                registro_id=rol.id,
                datos={'nombre': rol.nombre, 'descripcion': rol.descripcion}
            )
            rol.delete()
            return DeleteRolMutation(success=True, message="Rol eliminado exitosamente.")
        except Rol.DoesNotExist:
            return DeleteRolMutation(success=False, message="El rol no existe.")
        except ProtectedError:
            return DeleteRolMutation(success=False, message="No se puede eliminar el rol porque tiene usuarios asignados.")