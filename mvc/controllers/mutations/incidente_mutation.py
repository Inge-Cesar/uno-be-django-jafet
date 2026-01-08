import graphene
from django.db import IntegrityError
from django.db.models import ProtectedError
from mvc.models import Incidente, Auditoria, Reserva, EstadoIncidente, Usuario
from utils.decorators import permission_required
from .reserva_mutation import ReservaType
from .estado_incidente_mutation import EstadoIncidenteType
from .usuario_mutation import UserType

class IncidenteType(graphene.ObjectType):
    id = graphene.ID()
    reserva = graphene.Field(ReservaType)
    descripcion = graphene.String()
    fecha_reporte = graphene.String() # DateTime
    reportado_por = graphene.Field(UserType)
    responsabilidad = graphene.String()
    estado_incidente = graphene.Field(EstadoIncidenteType)
    severidad = graphene.String()
    costo_estimado = graphene.Float()
    fecha_cierre = graphene.String() # DateTime
    resuelto_por = graphene.Field(UserType)
    acciones_tomadas = graphene.String()
    observaciones = graphene.String()

    # Campos formateados por reporte (Excel/PDF)
    fecha_reporte_formateada = graphene.String()

    def resolve_fecha_reporte_formateada(self, info):
        return self.fecha_reporte.strftime('%Y-%m-%d %H:%M')

class CreateIncidenteMutation(graphene.Mutation):
    """Crea un nuevo incidente."""
    class Arguments:
        reserva_codigo = graphene.String(required=True)
        descripcion = graphene.String(required=True)
        responsabilidad = graphene.String(required=True)
        estado_incidente_id = graphene.ID(required=True)
        severidad = graphene.String(required=True)
        costo_estimado = graphene.Float()
        acciones_tomadas = graphene.String()
        observaciones = graphene.String()

    incidente = graphene.Field(IncidenteType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('crear_incidente')
    def mutate(self, info, reserva_codigo, estado_incidente_id, **kwargs):
        try:
            # Obtener objetos relacionados por código
            reserva = Reserva.objects.get(codigo=reserva_codigo)
            estado = EstadoIncidente.objects.get(pk=estado_incidente_id)
            
            # El usuario que reporta es el usuario autenticado
            usuario_actual = Usuario.objects.get(pk=info.context.user_id)

            incidente = Incidente.objects.create(
                reserva=reserva,
                estado_incidente=estado,
                reportado_por=usuario_actual,
                **kwargs
            )
            
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='CREAR_INCIDENTE',
                tabla_afectada='incidente',
                registro_id=incidente.id,
                datos=kwargs
            )
            return CreateIncidenteMutation(incidente=incidente, success=True, message="Incidente reportado exitosamente.")
        except Reserva.DoesNotExist:
            return CreateIncidenteMutation(success=False, message=f"La reserva con código '{reserva_codigo}' no existe.")
        except EstadoIncidente.DoesNotExist:
            return CreateIncidenteMutation(success=False, message="El estado de incidente especificado no existe.")
        except Exception as e:
            return CreateIncidenteMutation(success=False, message=f"Error al crear incidente: {str(e)}")


class UpdateIncidenteMutation(graphene.Mutation):
    """Actualiza un incidente existente."""
    class Arguments:
        id = graphene.ID(required=True)
        descripcion = graphene.String()
        responsabilidad = graphene.String()
        estado_incidente_id = graphene.ID()
        severidad = graphene.String()
        costo_estimado = graphene.Float()
        resuelto_por_id = graphene.ID()
        acciones_tomadas = graphene.String()
        observaciones = graphene.String()
        fecha_cierre = graphene.String() # Opcional: pasar como string ISO

    incidente = graphene.Field(IncidenteType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('editar_incidente')
    def mutate(self, info, id, estado_incidente_id=None, resuelto_por_id=None, **kwargs):
        try:
            incidente = Incidente.objects.get(pk=id)
            
            if estado_incidente_id:
                incidente.estado_incidente = EstadoIncidente.objects.get(pk=estado_incidente_id)
            
            if resuelto_por_id:
                incidente.resuelto_por = Usuario.objects.get(pk=resuelto_por_id)
                
            for key, value in kwargs.items():
                if value is not None:
                    setattr(incidente, key, value)
            
            incidente.save()
            
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ACTUALIZAR_INCIDENTE',
                tabla_afectada='incidente',
                registro_id=incidente.id,
                datos=kwargs
            )
            return UpdateIncidenteMutation(incidente=incidente, success=True, message="Incidente actualizado exitosamente.")
        except Incidente.DoesNotExist:
            return UpdateIncidenteMutation(success=False, message="El incidente no existe.")
        except Exception as e:
            return UpdateIncidenteMutation(success=False, message=f"Error al actualizar incidente: {str(e)}")


class DeleteIncidenteMutation(graphene.Mutation):
    """Elimina un incidente."""
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('eliminar_incidente')
    def mutate(self, info, id):
        try:
            incidente = Incidente.objects.get(pk=id)
            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ELIMINAR_INCIDENTE',
                tabla_afectada='incidente',
                registro_id=incidente.id,
                datos={'reserva_id': incidente.reserva.id}
            )
            incidente.delete()
            return DeleteIncidenteMutation(success=True, message="Incidente eliminado exitosamente.")
        except Incidente.DoesNotExist:
            return DeleteIncidenteMutation(success=False, message="El incidente no existe.")
