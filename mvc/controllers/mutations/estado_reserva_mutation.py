import graphene
from django.db import IntegrityError
from django.db.models import ProtectedError
from mvc.models import EstadoReserva, Auditoria
from utils.decorators import permission_required

# Definimos un tipo de GraphQL para el EstadoReserva
class EstadoReservaType(graphene.ObjectType):
    id = graphene.ID()
    nombre = graphene.String()
    descripcion = graphene.String()
    color_hex = graphene.String()


class CreateEstadoReservaMutation(graphene.Mutation):
    """Crea un nuevo estado de reserva. Solo para administradores."""
    class Arguments:
        nombre = graphene.String(required=True)
        descripcion = graphene.String()
        color_hex = graphene.String(required=True, description="Color en formato #RRGGBB.")

    estado_reserva = graphene.Field(EstadoReservaType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('crear_estado_reserva')
    def mutate(self, info, **kwargs):
        try:
            estado = EstadoReserva.objects.create(**kwargs)
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='CREAR_ESTADO_RESERVA',
                tabla_afectada='estado_reserva',
                registro_id=estado.id,
                datos=kwargs
            )
            return CreateEstadoReservaMutation(estado_reserva=estado, success=True, message="Estado de reserva creado exitosamente.")
        except IntegrityError:
            return CreateEstadoReservaMutation(estado_reserva=None, success=False, message=f"El estado de reserva '{kwargs.get('nombre')}' ya existe.")


class UpdateEstadoReservaMutation(graphene.Mutation):
    """Actualiza un estado de reserva existente. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)
        nombre = graphene.String()
        descripcion = graphene.String()
        color_hex = graphene.String()

    estado_reserva = graphene.Field(EstadoReservaType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('editar_estado_reserva')
    def mutate(self, info, id, **kwargs):
        try:
            estado = EstadoReserva.objects.get(pk=id)
            for key, value in kwargs.items():
                if value is not None:
                    setattr(estado, key, value)
            estado.save()
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ACTUALIZAR_ESTADO_RESERVA',
                tabla_afectada='estado_reserva',
                registro_id=estado.id,
                datos=kwargs
            )
            return UpdateEstadoReservaMutation(estado_reserva=estado, success=True, message="Estado de reserva actualizado exitosamente.")
        except EstadoReserva.DoesNotExist:
            return UpdateEstadoReservaMutation(estado_reserva=None, success=False, message="El estado de reserva no existe.")
        except IntegrityError:
            return UpdateEstadoReservaMutation(estado_reserva=None, success=False, message=f"El nombre '{kwargs.get('nombre')}' ya está en uso.")


class DeleteEstadoReservaMutation(graphene.Mutation):
    """Elimina un estado de reserva. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('eliminar_estado_reserva')
    def mutate(self, info, id):
        try:
            estado = EstadoReserva.objects.get(pk=id)
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ELIMINAR_ESTADO_RESERVA',
                tabla_afectada='estado_reserva',
                registro_id=estado.id,
                datos={'nombre': estado.nombre}
            )
            estado.delete()
            return DeleteEstadoReservaMutation(success=True, message="Estado de reserva eliminado exitosamente.")
        except EstadoReserva.DoesNotExist:
            return DeleteEstadoReservaMutation(success=False, message="El estado de reserva no existe.")
        except ProtectedError:
            return DeleteEstadoReservaMutation(success=False, message="No se puede eliminar porque está siendo utilizado por reservas existentes.")