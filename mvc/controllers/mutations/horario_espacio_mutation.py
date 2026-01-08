import graphene
from django.db import IntegrityError
from mvc.models import HorarioEspacio, Espacio, Auditoria
from django.db.models import Q
from utils.decorators import permission_required
from .espacio_mutation import EspacioType

# Definimos un tipo de GraphQL para el HorarioEspacio
class HorarioEspacioType(graphene.ObjectType):
    id = graphene.ID()
    espacio = graphene.Field(EspacioType)
    dia_semana = graphene.Int()
    dia_semana_display = graphene.String()
    horario_inicio = graphene.Time()
    horario_fin = graphene.Time()
    activo = graphene.Boolean()

    def resolve_dia_semana_display(self, info):
        # Devuelve el nombre del día (ej: "Lunes") en lugar del número
        return self.get_dia_semana_display()


class CreateHorarioEspacioMutation(graphene.Mutation):
    """Crea un nuevo horario para un espacio. Solo para administradores."""
    class Arguments:
        espacio_id = graphene.ID(required=True)
        dia_semana = graphene.Int(required=True)
        horario_inicio = graphene.Time(required=True)
        horario_fin = graphene.Time(required=True)
        activo = graphene.Boolean()

    horario = graphene.Field(HorarioEspacioType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('crear_horario_espacio')
    def mutate(self, info, **kwargs):
        horario_inicio = kwargs.get('horario_inicio')
        horario_fin = kwargs.get('horario_fin')
        dia_semana = kwargs.get('dia_semana')
        espacio_id = kwargs.get('espacio_id')

        # 1. Validación de hora de inicio y fin
        if horario_inicio >= horario_fin:
            return CreateHorarioEspacioMutation(horario=None, success=False, message="La hora de inicio debe ser anterior a la hora de fin.")

        # 2. Validación de día de la semana
        if not (0 <= dia_semana <= 6):
            return CreateHorarioEspacioMutation(horario=None, success=False, message="El día de la semana debe estar entre 0 (Lunes) y 6 (Domingo).")

        try:
            espacio = Espacio.objects.get(pk=espacio_id)

            # 3. Validación contra el horario general del espacio
            if horario_inicio < espacio.horario_inicio or horario_fin > espacio.horario_fin:
                return CreateHorarioEspacioMutation(
                    horario=None, success=False,
                    message=f"El horario debe estar dentro del horario general del espacio ({espacio.horario_inicio.strftime('%H:%M')} - {espacio.horario_fin.strftime('%H:%M')})."
                )

            # 4. Validación de superposición de horarios
            overlapping_horarios = HorarioEspacio.objects.filter(
                espacio_id=espacio_id,
                dia_semana=dia_semana,
                horario_inicio__lt=horario_fin,
                horario_fin__gt=horario_inicio
            )
            if overlapping_horarios.exists():
                return CreateHorarioEspacioMutation(horario=None, success=False, message="El horario se superpone con otro horario existente para este espacio y día.")

            horario = HorarioEspacio.objects.create(**kwargs)
            
            audit_data = {k: (v.isoformat() if hasattr(v, 'isoformat') else v) for k, v in kwargs.items()}
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='CREAR_HORARIO_ESPACIO',
                tabla_afectada='horario_espacio',
                registro_id=horario.id,
                datos=audit_data
            )
            return CreateHorarioEspacioMutation(horario=horario, success=True, message="Horario creado exitosamente.")
        except IntegrityError:
            return CreateHorarioEspacioMutation(horario=None, success=False, message="Este horario ya existe para este espacio y día.")
        except Espacio.DoesNotExist:
            return CreateHorarioEspacioMutation(horario=None, success=False, message="El espacio especificado no existe.")


class UpdateHorarioEspacioMutation(graphene.Mutation):
    """Actualiza un horario de espacio existente. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)
        dia_semana = graphene.Int()
        horario_inicio = graphene.Time()
        horario_fin = graphene.Time()
        activo = graphene.Boolean()

    horario = graphene.Field(HorarioEspacioType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('editar_horario_espacio')
    def mutate(self, info, id, **kwargs):
        try:
            horario = HorarioEspacio.objects.select_related('espacio').get(pk=id)

            # Obtener los valores finales para la validación
            horario_inicio = kwargs.get('horario_inicio', horario.horario_inicio)
            horario_fin = kwargs.get('horario_fin', horario.horario_fin)
            dia_semana = kwargs.get('dia_semana', horario.dia_semana)

            # 1. Validación de hora de inicio y fin
            if horario_inicio >= horario_fin:
                return UpdateHorarioEspacioMutation(horario=None, success=False, message="La hora de inicio debe ser anterior a la hora de fin.")

            # 2. Validación de día de la semana
            if 'dia_semana' in kwargs and not (0 <= dia_semana <= 6):
                return UpdateHorarioEspacioMutation(horario=None, success=False, message="El día de la semana debe estar entre 0 (Lunes) y 6 (Domingo).")

            # 3. Validación contra el horario general del espacio
            espacio = horario.espacio
            if horario_inicio < espacio.horario_inicio or horario_fin > espacio.horario_fin:
                return UpdateHorarioEspacioMutation(
                    horario=None, success=False,
                    message=f"El horario debe estar dentro del horario general del espacio ({espacio.horario_inicio.strftime('%H:%M')} - {espacio.horario_fin.strftime('%H:%M')})."
                )

            # 4. Validación de superposición de horarios (excluyendo el propio horario que se está actualizando)
            overlapping_horarios = HorarioEspacio.objects.filter(
                espacio_id=horario.espacio_id,
                dia_semana=dia_semana,
                horario_inicio__lt=horario_fin,
                horario_fin__gt=horario_inicio
            ).exclude(pk=id)

            if overlapping_horarios.exists():
                return UpdateHorarioEspacioMutation(horario=None, success=False, message="El horario se superpone con otro horario existente para este espacio y día.")

            # Aplicar los cambios
            for key, value in kwargs.items():
                if value is not None:
                    setattr(horario, key, value)
            horario.save()

            audit_data = {k: (v.isoformat() if hasattr(v, 'isoformat') else v) for k, v in kwargs.items()}
            Auditoria.objects.create(usuario_id=info.context.user_id, accion='ACTUALIZAR_HORARIO_ESPACIO', tabla_afectada='horario_espacio', registro_id=horario.id, datos=audit_data)
            return UpdateHorarioEspacioMutation(horario=horario, success=True, message="Horario actualizado exitosamente.")
        except HorarioEspacio.DoesNotExist:
            return UpdateHorarioEspacioMutation(horario=None, success=False, message="El horario no existe.")
        except IntegrityError:
            return UpdateHorarioEspacioMutation(horario=None, success=False, message="Este horario ya existe para este espacio y día.")


class DeleteHorarioEspacioMutation(graphene.Mutation):
    """Elimina un horario de espacio. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('eliminar_horario_espacio')
    def mutate(self, info, id):
        try:
            horario = HorarioEspacio.objects.get(pk=id)
            Auditoria.objects.create(usuario_id=info.context.user_id, accion='ELIMINAR_HORARIO_ESPACIO', tabla_afectada='horario_espacio', registro_id=horario.id, datos={'espacio_id': horario.espacio_id, 'dia': horario.get_dia_semana_display()})
            horario.delete()
            return DeleteHorarioEspacioMutation(success=True, message="Horario eliminado exitosamente.")
        except HorarioEspacio.DoesNotExist:
            return DeleteHorarioEspacioMutation(success=False, message="El horario no existe.")