import graphene
from django.db import IntegrityError
from mvc.models import EncargadoEspacio, Usuario, Espacio, Auditoria, Rol
from utils.decorators import permission_required
from .usuario_mutation import UserType
from .espacio_mutation import EspacioType

# Definimos un tipo de GraphQL para la relación EncargadoEspacio
class EncargadoEspacioType(graphene.ObjectType):
    id = graphene.ID()
    usuario = graphene.Field(UserType)
    espacio = graphene.Field(EspacioType)


class AssignEncargadoToEspacioMutation(graphene.Mutation):
    """Asigna un usuario como encargado a un espacio. Solo para administradores."""
    class Arguments:
        usuario_id = graphene.ID(required=True)
        espacio_id = graphene.ID(required=True)

    encargado_espacio = graphene.Field(EncargadoEspacioType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('asignar_encargado_espacio')
    def mutate(self, info, usuario_id, espacio_id):
        try:
            usuario = Usuario.objects.get(pk=usuario_id)
            espacio = Espacio.objects.get(pk=espacio_id)

            # Opcional: Validar que el usuario tenga el rol de 'encargado'
            # if usuario.rol.nombre.lower() != 'encargado':
            #     return AssignEncargadoToEspacioMutation(success=False, message="El usuario seleccionado no tiene el rol de 'Encargado'.")

            encargado_espacio, created = EncargadoEspacio.objects.get_or_create(usuario=usuario, espacio=espacio)

            if not created:
                return AssignEncargadoToEspacioMutation(success=False, message="Este usuario ya está asignado como encargado de este espacio.")

            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ASIGNAR_ENCARGADO_ESPACIO',
                tabla_afectada='encargado_espacio',
                registro_id=encargado_espacio.id,
                datos={'usuario_id': usuario_id, 'espacio_id': espacio_id}
            )
            return AssignEncargadoToEspacioMutation(encargado_espacio=encargado_espacio, success=True, message="Encargado asignado al espacio exitosamente.")
        except Usuario.DoesNotExist:
            return AssignEncargadoToEspacioMutation(success=False, message="El usuario especificado no existe.")
        except Espacio.DoesNotExist:
            return AssignEncargadoToEspacioMutation(success=False, message="El espacio especificado no existe.")
        except IntegrityError:
             return AssignEncargadoToEspacioMutation(success=False, message="Error de integridad. La asignación ya podría existir.")


class RevokeEncargadoFromEspacioMutation(graphene.Mutation):
    """Revoca la asignación de un encargado de un espacio. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True, description="El ID de la asignación EncargadoEspacio a eliminar.")

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('revocar_encargado_espacio')
    def mutate(self, info, id):
        try:
            encargado_espacio = EncargadoEspacio.objects.get(pk=id)
            
            # Guardar datos para auditoría antes de eliminar
            audit_data = {
                'usuario_id': encargado_espacio.usuario_id,
                'espacio_id': encargado_espacio.espacio_id
            }

            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='REVOCAR_ENCARGADO_ESPACIO',
                tabla_afectada='encargado_espacio',
                registro_id=encargado_espacio.id,
                datos=audit_data
            )

            encargado_espacio.delete()
            return RevokeEncargadoFromEspacioMutation(success=True, message="Asignación de encargado revocada exitosamente.")
        except EncargadoEspacio.DoesNotExist:
            return RevokeEncargadoFromEspacioMutation(success=False, message="La asignación especificada no existe.")