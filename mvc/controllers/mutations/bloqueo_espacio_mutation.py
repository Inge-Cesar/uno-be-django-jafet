import graphene
from django.utils import timezone
from mvc.models import BloqueoEspacio, Espacio, Auditoria, EncargadoEspacio, Usuario
from utils.decorators import permission_required
from .espacio_mutation import EspacioType
from .usuario_mutation import UserType

# Definimos un tipo de GraphQL para el BloqueoEspacio
class BloqueoEspacioType(graphene.ObjectType):
    id = graphene.ID()
    espacio = graphene.Field(EspacioType)
    fecha_inicio = graphene.DateTime()
    fecha_fin = graphene.DateTime()
    motivo = graphene.String()
    tipo_bloqueo = graphene.String()
    creado_por = graphene.Field(UserType)
    activo = graphene.Boolean()

    # Campos formateados por reporte (Excel/PDF)
    fecha_inicio_formateada = graphene.String()
    fecha_fin_formateada = graphene.String()

    def resolve_fecha_inicio_formateada(self, info):
        return self.fecha_inicio.strftime('%Y-%m-%d %H:%M')

    def resolve_fecha_fin_formateada(self, info):
        return self.fecha_fin.strftime('%Y-%m-%d %H:%M')


class CreateBloqueoEspacioMutation(graphene.Mutation):
    """Crea un nuevo bloqueo de espacio. Solo para administradores."""
    class Arguments:
        espacio_id = graphene.ID(required=True)
        fecha_inicio = graphene.DateTime(required=True)
        fecha_fin = graphene.DateTime(required=True)
        motivo = graphene.String(required=True)
        tipo_bloqueo = graphene.String(required=True)
        activo = graphene.Boolean()

    bloqueo = graphene.Field(BloqueoEspacioType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('crear_bloqueo_espacio')
    def mutate(self, info, espacio_id, fecha_inicio, fecha_fin, motivo, tipo_bloqueo, **kwargs):
        # Validar fechas
        if fecha_inicio >= fecha_fin:
            return CreateBloqueoEspacioMutation(bloqueo=None, success=False, message="La fecha de inicio debe ser anterior a la fecha de fin.")
        
        # Validar que el espacio existe
        try:
            espacio = Espacio.objects.get(pk=espacio_id, activo=True)
        except Espacio.DoesNotExist:
            return CreateBloqueoEspacioMutation(bloqueo=None, success=False, message="El espacio especificado no existe o no está activo.")
        
        # Validar permisos según rol
        current_user = Usuario.objects.select_related('rol').get(id=info.context.user_id)
        
        # Si es encargado (ID 2), validar que gestione este espacio
        if current_user.rol.id == 2:
            es_encargado = EncargadoEspacio.objects.filter(usuario=current_user, espacio=espacio).exists()
            if not es_encargado:
                return CreateBloqueoEspacioMutation(
                    bloqueo=None, 
                    success=False, 
                    message="No tiene permiso para crear bloqueos en este espacio. Solo puede gestionar los espacios asignados a usted."
                )
        # Admin (ID 1) puede crear bloqueos en cualquier espacio
        
        try:
            bloqueo = BloqueoEspacio.objects.create(
                espacio=espacio,
                fecha_inicio=fecha_inicio,
                fecha_fin=fecha_fin,
                motivo=motivo,
                tipo_bloqueo=tipo_bloqueo,
                creado_por_id=info.context.user_id,
                **kwargs
            )
            
            # Preparar datos para auditoría
            audit_data = {
                'espacio_id': espacio_id,
                'fecha_inicio': fecha_inicio.isoformat(),
                'fecha_fin': fecha_fin.isoformat(),
                'motivo': motivo,
                'tipo_bloqueo': tipo_bloqueo
            }
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='CREAR_BLOQUEO_ESPACIO',
                tabla_afectada='bloqueo_espacio',
                registro_id=bloqueo.id,
                datos=audit_data
            )
            return CreateBloqueoEspacioMutation(bloqueo=bloqueo, success=True, message="Bloqueo de espacio creado exitosamente.")
        except Exception as e:
            return CreateBloqueoEspacioMutation(bloqueo=None, success=False, message=f"Error al crear el bloqueo: {str(e)}")


class UpdateBloqueoEspacioMutation(graphene.Mutation):
    """Actualiza un bloqueo de espacio existente. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)
        fecha_inicio = graphene.DateTime()
        fecha_fin = graphene.DateTime()
        motivo = graphene.String()
        tipo_bloqueo = graphene.String()
        activo = graphene.Boolean()

    bloqueo = graphene.Field(BloqueoEspacioType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('editar_bloqueo_espacio')
    def mutate(self, info, id, **kwargs):
        try:
            bloqueo = BloqueoEspacio.objects.select_related('espacio').get(pk=id)
            
            # Validar permisos según rol
            current_user = Usuario.objects.select_related('rol').get(id=info.context.user_id)
            
            # Si es encargado (ID 2), validar que gestione este espacio
            if current_user.rol.id == 2:
                es_encargado = EncargadoEspacio.objects.filter(usuario=current_user, espacio=bloqueo.espacio).exists()
                if not es_encargado:
                    return UpdateBloqueoEspacioMutation(
                        bloqueo=None, 
                        success=False, 
                        message="No tiene permiso para editar este bloqueo. Solo puede gestionar bloqueos de los espacios asignados a usted."
                    )
            # Admin (ID 1) puede editar cualquier bloqueo
            
            # Validar fechas si se están actualizando
            if 'fecha_inicio' in kwargs and 'fecha_fin' in kwargs:
                if kwargs['fecha_inicio'] >= kwargs['fecha_fin']:
                    return UpdateBloqueoEspacioMutation(bloqueo=None, success=False, message="La fecha de inicio debe ser anterior a la fecha de fin.")
            
            for key, value in kwargs.items():
                if value is not None:
                    setattr(bloqueo, key, value)
            bloqueo.save()
            
            audit_data = {k: (v.isoformat() if hasattr(v, 'isoformat') else v) for k, v in kwargs.items()}
            Auditoria.objects.create(usuario_id=info.context.user_id, accion='ACTUALIZAR_BLOQUEO_ESPACIO', tabla_afectada='bloqueo_espacio', registro_id=bloqueo.id, datos=audit_data)
            return UpdateBloqueoEspacioMutation(bloqueo=bloqueo, success=True, message="Bloqueo de espacio actualizado exitosamente.")
        except BloqueoEspacio.DoesNotExist:
            return UpdateBloqueoEspacioMutation(bloqueo=None, success=False, message="El bloqueo de espacio no existe.")


class DeleteBloqueoEspacioMutation(graphene.Mutation):
    """Elimina un bloqueo de espacio. Solo para administradores."""
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('eliminar_bloqueo_espacio')
    def mutate(self, info, id):
        try:
            bloqueo = BloqueoEspacio.objects.select_related('espacio').get(pk=id)
            
            # Validar permisos según rol
            current_user = Usuario.objects.select_related('rol').get(id=info.context.user_id)
            
            # Si es encargado (ID 2), validar que gestione este espacio
            if current_user.rol.id == 2:
                es_encargado = EncargadoEspacio.objects.filter(usuario=current_user, espacio=bloqueo.espacio).exists()
                if not es_encargado:
                    return DeleteBloqueoEspacioMutation(
                        success=False, 
                        message="No tiene permiso para eliminar este bloqueo. Solo puede gestionar bloqueos de los espacios asignados a usted."
                    )
            # Admin (ID 1) puede eliminar cualquier bloqueo
            
            Auditoria.objects.create(
                usuario_id=info.context.user_id, 
                accion='ELIMINAR_BLOQUEO_ESPACIO', 
                tabla_afectada='bloqueo_espacio', 
                registro_id=bloqueo.id, 
                datos={'motivo': bloqueo.motivo, 'espacio_id': bloqueo.espacio.id}
            )
            bloqueo.delete()
            return DeleteBloqueoEspacioMutation(success=True, message="Bloqueo de espacio eliminado exitosamente.")
        except BloqueoEspacio.DoesNotExist:
            return DeleteBloqueoEspacioMutation(success=False, message="El bloqueo de espacio no existe.")