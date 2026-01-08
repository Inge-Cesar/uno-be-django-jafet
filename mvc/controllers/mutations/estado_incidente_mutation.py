import graphene
from django.db import IntegrityError
from django.db.models import ProtectedError
from mvc.models import EstadoIncidente, Auditoria
from utils.decorators import permission_required

# Definimos un tipo de GraphQL para el EstadoIncidente
class EstadoIncidenteType(graphene.ObjectType):
    id = graphene.ID()
    nombre = graphene.String()
    descripcion = graphene.String()
    color_hex = graphene.String()


class CreateEstadoIncidenteMutation(graphene.Mutation):
    """Crea un nuevo estado de incidente. Solo para administradores."""
    class Arguments:
        nombre = graphene.String(required=True)
        descripcion = graphene.String()
        color_hex = graphene.String(required=True, description="Color en formato #RRGGBB.")

    estado_incidente = graphene.Field(EstadoIncidenteType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('crear_estado_incidente')
    def mutate(self, info, **kwargs):
        try:
            estado = EstadoIncidente.objects.create(**kwargs)
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='CREAR_ESTADO_INCIDENTE',
                tabla_afectada='estado_incidente',
                registro_id=estado.id,
                datos=kwargs
            )
            return CreateEstadoIncidenteMutation(estado_incidente=estado, success=True, message="Estado de incidente creado exitosamente.")
        except IntegrityError:
            return CreateEstadoIncidenteMutation(estado_incidente=None, success=False, message=f"El estado de incidente '{kwargs.get('nombre')}' ya existe.")


class UpdateEstadoIncidenteMutation(graphene.Mutation):
    """Actualiza un estado de incidente existente. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)
        nombre = graphene.String()
        descripcion = graphene.String()
        color_hex = graphene.String()

    estado_incidente = graphene.Field(EstadoIncidenteType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('editar_estado_incidente')
    def mutate(self, info, id, **kwargs):
        try:
            estado = EstadoIncidente.objects.get(pk=id)
            for key, value in kwargs.items():
                if value is not None:
                    setattr(estado, key, value)
            estado.save()
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ACTUALIZAR_ESTADO_INCIDENTE',
                tabla_afectada='estado_incidente',
                registro_id=estado.id,
                datos=kwargs
            )
            return UpdateEstadoIncidenteMutation(estado_incidente=estado, success=True, message="Estado de incidente actualizado exitosamente.")
        except EstadoIncidente.DoesNotExist:
            return UpdateEstadoIncidenteMutation(estado_incidente=None, success=False, message="El estado de incidente no existe.")
        except IntegrityError:
            return UpdateEstadoIncidenteMutation(estado_incidente=None, success=False, message=f"El nombre '{kwargs.get('nombre')}' ya está en uso.")


class DeleteEstadoIncidenteMutation(graphene.Mutation):
    """Elimina un estado de incidente. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('eliminar_estado_incidente')
    def mutate(self, info, id):
        try:
            estado = EstadoIncidente.objects.get(pk=id)
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ELIMINAR_ESTADO_INCIDENTE',
                tabla_afectada='estado_incidente',
                registro_id=estado.id,
                datos={'nombre': estado.nombre}
            )
            estado.delete()
            return DeleteEstadoIncidenteMutation(success=True, message="Estado de incidente eliminado exitosamente.")
        except EstadoIncidente.DoesNotExist:
            return DeleteEstadoIncidenteMutation(success=False, message="El estado de incidente no existe.")
        except ProtectedError:
            return DeleteEstadoIncidenteMutation(success=False, message="No se puede eliminar porque está siendo utilizado por incidentes existentes.")
