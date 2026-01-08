import graphene
from django.db import IntegrityError
from mvc.models import Rol, Permiso, RolPermiso, Auditoria
from utils.decorators import permission_required

class AssignPermisoToRolMutation(graphene.Mutation):
    """Asigna un permiso a un rol. Solo para administradores."""
    class Arguments:
        rol_id = graphene.ID(required=True)
        permiso_id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('asignar_permisos_rol')
    def mutate(self, info, rol_id, permiso_id):
        try:
            rol = Rol.objects.get(pk=rol_id)
            permiso = Permiso.objects.get(pk=permiso_id)

            # Usamos get_or_create para evitar duplicados y manejar la creación de forma atómica.
            rol_permiso, created = RolPermiso.objects.get_or_create(rol=rol, permiso=permiso)

            if not created:
                return AssignPermisoToRolMutation(success=False, message="Este permiso ya está asignado a este rol.")

            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ASIGNAR_PERMISO_A_ROL',
                tabla_afectada='rol_permiso',
                registro_id=rol_permiso.id,
                datos={'rol_id': rol_id, 'permiso_id': permiso_id}
            )
            return AssignPermisoToRolMutation(success=True, message="Permiso asignado al rol exitosamente.")
        except Rol.DoesNotExist:
            return AssignPermisoToRolMutation(success=False, message="El rol especificado no existe.")
        except Permiso.DoesNotExist:
            return AssignPermisoToRolMutation(success=False, message="El permiso especificado no existe.")


class RevokePermisoFromRolMutation(graphene.Mutation):
    """Revoca un permiso de un rol. Solo para administradores."""
    class Arguments:
        rol_id = graphene.ID(required=True)
        permiso_id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('asignar_permisos_rol')
    def mutate(self, info, rol_id, permiso_id):
        try:
            rol_permiso = RolPermiso.objects.get(rol_id=rol_id, permiso_id=permiso_id)
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='REVOCAR_PERMISO_DE_ROL',
                tabla_afectada='rol_permiso',
                registro_id=rol_permiso.id,
                datos={'rol_id': rol_id, 'permiso_id': permiso_id}
            )
            rol_permiso.delete()
            return RevokePermisoFromRolMutation(success=True, message="Permiso revocado del rol exitosamente.")
        except RolPermiso.DoesNotExist:
            return RevokePermisoFromRolMutation(success=False, message="La asignación de este permiso a este rol no existe.")