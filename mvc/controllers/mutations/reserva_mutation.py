import graphene
from django.utils import timezone
from django.db import transaction
from django.db.models import Q
from datetime import timedelta
from mvc.models import Reserva, Espacio, EstadoReserva, Auditoria, BloqueoEspacio, HorarioEspacio, EncargadoEspacio, Usuario
from utils.decorators import permission_required, is_encargado_or_admin
from .usuario_mutation import UserType
from .espacio_mutation import EspacioType
from .estado_reserva_mutation import EstadoReservaType

class ReservaType(graphene.ObjectType):
    id = graphene.ID()
    codigo = graphene.String()
    fecha_solicitud = graphene.DateTime()
    usuario = graphene.Field(UserType)
    espacio = graphene.Field(EspacioType)
    estado_reserva = graphene.Field(EstadoReservaType)
    hora_inicio = graphene.DateTime()
    hora_fin = graphene.DateTime()
    motivo = graphene.String()
    aprobado_por = graphene.Field(UserType)
    fecha_aprobacion = graphene.DateTime()
    motivo_rechazo = graphene.String()
    cantidad_personas = graphene.Int()
    
    # Campos formateados para Reportes (Excel/PDF)
    fecha_inicio_formateada = graphene.String()
    fecha_fin_formateada = graphene.String()
    fecha_solicitud_formateada = graphene.String()

    def resolve_fecha_inicio_formateada(self, info):
        return self.hora_inicio.strftime('%Y-%m-%d %H:%M')

    def resolve_fecha_fin_formateada(self, info):
        return self.hora_fin.strftime('%Y-%m-%d %H:%M')

    def resolve_fecha_solicitud_formateada(self, info):
        return self.fecha_solicitud.strftime('%Y-%m-%d %H:%M')


class ReservaInputType(graphene.InputObjectType):
    """Input type para crear reservas en asignación masiva."""
    usuario_id = graphene.ID(required=True)
    espacio_id = graphene.ID(required=True)
    hora_inicio = graphene.DateTime(required=True)
    hora_fin = graphene.DateTime(required=True)
    motivo = graphene.String(required=True)
    cantidad_personas = graphene.Int(required=True)



class CreateReservaMutation(graphene.Mutation):
    """Crea una nueva solicitud de reserva."""
    class Arguments:
        espacio_id = graphene.ID(required=True)
        hora_inicio = graphene.DateTime(required=True)
        hora_fin = graphene.DateTime(required=True)
        motivo = graphene.String(required=True)
        cantidad_personas = graphene.Int(required=True)

    reserva = graphene.Field(ReservaType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('crear_reserva')
    def mutate(self, info, espacio_id, hora_inicio, hora_fin, motivo, cantidad_personas):
        with transaction.atomic():
            # 0. Convertir a TIMEZONE AWARE (America/La_Paz) si son naive
            import pytz
            local_tz = pytz.timezone('America/La_Paz')

            if timezone.is_naive(hora_inicio):
                hora_inicio = timezone.make_aware(hora_inicio, local_tz)
            
            if timezone.is_naive(hora_fin):
                hora_fin = timezone.make_aware(hora_fin, local_tz)

            # 1. Validaciones de tiempo
            if hora_inicio >= hora_fin:
                return CreateReservaMutation(success=False, message="La hora de inicio debe ser anterior a la hora de fin.")
            if hora_inicio < timezone.now():
                return CreateReservaMutation(success=False, message="No se puede reservar en una fecha/hora pasada.")
            
            if cantidad_personas <= 0:
                 return CreateReservaMutation(success=False, message="La cantidad de personas debe ser mayor a 0.")

            try:
                espacio = Espacio.objects.get(pk=espacio_id, activo=True)
            except Espacio.DoesNotExist:
                return CreateReservaMutation(success=False, message="El espacio no existe o no está activo.")

            # Determinar estado según Rol: Admin (1) o Encargado (2) del espacio -> Confirmada
            user = info.context.user
            es_admin = user.rol.id == 1
            es_encargado_espacio = False
            if user.rol.id == 2:
                es_encargado_espacio = EncargadoEspacio.objects.filter(usuario=user, espacio=espacio).exists()
            
            estado_nombre = 'Confirmada' if (es_admin or es_encargado_espacio) else 'Pendiente'

            try:
                estado_reserva = EstadoReserva.objects.get(nombre__iexact=estado_nombre)
            except EstadoReserva.DoesNotExist:
                return CreateReservaMutation(success=False, message=f"El estado '{estado_nombre}' no está configurado en el sistema.")

            # 2. Validación de anticipación mínima
            anticipacion_requerida = timezone.now() + timedelta(days=espacio.anticipacion_min_dias)
            if hora_inicio < anticipacion_requerida:
                return CreateReservaMutation(success=False, message=f"La reserva debe hacerse con al menos {espacio.anticipacion_min_dias} día(s) de anticipación.")

            # 3. Validación de horario de funcionamiento del espacio
            if not (espacio.horario_inicio <= hora_inicio.time() and hora_fin.time() <= espacio.horario_fin):
                return CreateReservaMutation(success=False, message=f"El horario solicitado está fuera del horario de funcionamiento del espacio ({espacio.horario_inicio.strftime('%H:%M')} - {espacio.horario_fin.strftime('%H:%M')}).")

            # 4. Validación de horario específico del día de la semana
            dia_semana = hora_inicio.weekday()  # Lunes=0, Domingo=6
            horarios_disponibles = HorarioEspacio.objects.filter(espacio=espacio, dia_semana=dia_semana, activo=True)
            if not horarios_disponibles.filter(horario_inicio__lte=hora_inicio.time(), horario_fin__gte=hora_fin.time()).exists():
                return CreateReservaMutation(success=False, message="El espacio no está disponible en este horario para el día seleccionado.")

            # 5. Validación de conflictos (otras reservas y bloqueos)
            conflictos_bloqueos = BloqueoEspacio.objects.filter(
                espacio=espacio,
                activo=True,
                fecha_inicio__lt=hora_fin,
                fecha_fin__gt=hora_inicio
            ).exists()
            if conflictos_bloqueos:
                return CreateReservaMutation(success=False, message="El espacio está bloqueado en el horario solicitado.")

            conflictos_reservas = Reserva.objects.filter(
                espacio=espacio,
                estado_reserva__nombre__in=['Confirmada', 'Pendiente'],
                hora_inicio__lt=hora_fin,
                hora_fin__gt=hora_inicio
            ).exists()

            es_lista_espera = False
            if conflictos_reservas:
                # LÓGICA DE LISTA DE ESPERA (EN ESPERA)
                # Verificar si ya hay alguien en espera para este rango/espacio
                waitlist_count = Reserva.objects.filter(
                    espacio=espacio,
                    estado_reserva__nombre__iexact='En Espera',
                    hora_inicio__lt=hora_fin,
                    hora_fin__gt=hora_inicio
                ).count()
                
                if waitlist_count >= 1: # Límite de 1 en espera
                    return CreateReservaMutation(success=False, message="El espacio está ocupado y la lista de espera (1 turno) ya está llena.")
                
                # Si hay espacio en la waitlist, forzamos el estado a 'En Espera'
                # IMPORTANTE: Sobreescribe cualquier lógica anterior de Admin/Encargado
                es_lista_espera = True
                estado_nombre = 'En Espera'
                try:
                    estado_reserva = EstadoReserva.objects.get(nombre__iexact=estado_nombre)
                except EstadoReserva.DoesNotExist:
                     return CreateReservaMutation(success=False, message="El estado 'En Espera' no está configurado.")

            # 6. Validación de Capacidad (Nueva)
            if cantidad_personas > espacio.capacidad:
                return CreateReservaMutation(success=False, message=f"La cantidad de personas ({cantidad_personas}) excede la capacidad del espacio ({espacio.capacidad}).")

            # Creación de la reserva
            reserva = Reserva.objects.create(
                usuario_id=info.context.user_id,
                espacio=espacio,
                estado_reserva=estado_reserva,
                hora_inicio=hora_inicio,
                hora_fin=hora_fin,
                motivo=motivo,
                cantidad_personas=cantidad_personas,
                aprobado_por_id=user.id if estado_nombre == 'Confirmada' else None,
                fecha_aprobacion=timezone.now() if estado_nombre == 'Confirmada' else None
            )

            # Auditoría
            audit_data = {'espacio_id': espacio_id, 'hora_inicio': hora_inicio.isoformat(), 'hora_fin': hora_fin.isoformat(), 'motivo': motivo, 'cantidad_personas': cantidad_personas}
            Auditoria.objects.create(usuario_id=info.context.user_id, accion='CREAR_RESERVA', tabla_afectada='reserva', registro_id=reserva.id, datos=audit_data)

            msg = "Reserva creada y confirmada exitosamente." if estado_nombre == 'Confirmada' else \
                  "Has sido puesto en la lista de espera (En Espera) ya que el horario estaba ocupado." if es_lista_espera else \
                  "Solicitud de reserva creada exitosamente. Está pendiente de aprobación."
            
            return CreateReservaMutation(reserva=reserva, success=True, message=msg)


class ApproveReservaMutation(graphene.Mutation):
    """Aprueba una solicitud de reserva. Requiere ser admin o encargado del espacio."""
    class Arguments:
        id = graphene.ID(required=True)

    reserva = graphene.Field(ReservaType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('aprobar_reserva')
    @is_encargado_or_admin
    def mutate(self, info, id, **kwargs): # kwargs contendrá el espacio_id inyectado por el decorador
        try:
            reserva = Reserva.objects.get(pk=id, espacio_id=kwargs['espacio_id'])
            estado_confirmada = EstadoReserva.objects.get(nombre__iexact='Confirmada')

            if reserva.estado_reserva.nombre.lower() != 'pendiente':
                return ApproveReservaMutation(success=False, message=f"Solo se pueden aprobar reservas en estado 'Pendiente'. Estado actual: {reserva.estado_reserva.nombre}")

            reserva.estado_reserva = estado_confirmada
            reserva.aprobado_por_id = info.context.user_id
            reserva.fecha_aprobacion = timezone.now()
            reserva.save()

            Auditoria.objects.create(usuario_id=info.context.user_id, accion='APROBAR_RESERVA', tabla_afectada='reserva', registro_id=reserva.id)
            return ApproveReservaMutation(reserva=reserva, success=True, message="Reserva aprobada exitosamente.")
        except Reserva.DoesNotExist:
            return ApproveReservaMutation(success=False, message="La reserva no existe o no pertenece al espacio gestionado.")
        except EstadoReserva.DoesNotExist:
            return ApproveReservaMutation(success=False, message="El estado 'Confirmada' no está configurado.")


class RejectReservaMutation(graphene.Mutation):
    """Rechaza una solicitud de reserva. Requiere ser admin o encargado del espacio."""
    class Arguments:
        id = graphene.ID(required=True)
        motivo_rechazo = graphene.String(required=True)

    reserva = graphene.Field(ReservaType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('rechazar_reserva')
    @is_encargado_or_admin
    def mutate(self, info, id, motivo_rechazo, **kwargs):
        try:
            reserva = Reserva.objects.get(pk=id, espacio_id=kwargs['espacio_id'])
            estado_rechazada = EstadoReserva.objects.get(nombre__iexact='Rechazada')

            if reserva.estado_reserva.nombre.lower() not in ['pendiente', 'en espera']:
                return RejectReservaMutation(success=False, message=f"Solo se pueden rechazar reservas en estado 'Pendiente' o 'En Espera'. Estado actual: {reserva.estado_reserva.nombre}")

            reserva.estado_reserva = estado_rechazada
            reserva.aprobado_por_id = info.context.user_id
            reserva.fecha_aprobacion = timezone.now()
            reserva.motivo_rechazo = motivo_rechazo
            reserva.save()

            Auditoria.objects.create(usuario_id=info.context.user_id, accion='RECHAZAR_RESERVA', tabla_afectada='reserva', registro_id=reserva.id, datos={'motivo_rechazo': motivo_rechazo})
            
            # --- START AUTO-PROMOCIÓN LISTA DE ESPERA ---
            # Buscar una reserva 'En Espera' que solape con el horario liberado
            reserva_espera = Reserva.objects.filter(
                espacio=reserva.espacio,
                estado_reserva__nombre__iexact='En Espera',
                hora_inicio__lt=reserva.hora_fin,
                hora_fin__gt=reserva.hora_inicio
            ).order_by('fecha_solicitud').first() # Prioridad al que pidió primero

            msg_extra = ""
            if reserva_espera:
                 try:
                     st_conf = EstadoReserva.objects.get(nombre__iexact='Confirmada')
                     reserva_espera.estado_reserva = st_conf
                     reserva_espera.aprobado_por_id = None # Auto-sistema
                     reserva_espera.fecha_aprobacion = timezone.now()
                     reserva_espera.save()
                     msg_extra = " Una reserva en espera ha sido promovida automáticamente a Confirmada."
                     
                     Auditoria.objects.create(
                        usuario_id=info.context.user_id, 
                        accion='AUTO_PROMOCION_ESPERA', 
                        tabla_afectada='reserva', 
                        registro_id=reserva_espera.id, 
                        datos={'motivo': f'Liberado por rechazo de reserva {reserva.id}'}
                     )
                 except:
                     pass
            # --- END AUTO-PROMOCIÓN ---

            return RejectReservaMutation(reserva=reserva, success=True, message=f"Reserva rechazada exitosamente.{msg_extra}")
        except Reserva.DoesNotExist:
            return RejectReservaMutation(success=False, message="La reserva no existe o no pertenece al espacio gestionado.")
        except EstadoReserva.DoesNotExist:
            return RejectReservaMutation(success=False, message="El estado 'Rechazada' no está configurado.")


class CancelReservaMutation(graphene.Mutation):
    """Cancela una reserva (por el usuario o un admin)."""
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('cancelar_reserva')
    def mutate(self, info, id):
        try:
            reserva = Reserva.objects.select_related('usuario', 'estado_reserva').get(pk=id)
            current_user = info.context.user

            # Verificar si es encargado del espacio
            is_encargado = EncargadoEspacio.objects.filter(usuario=current_user, espacio=reserva.espacio).exists()

            # Permitir si el usuario es admin (ID 1), dueño de la reserva o encargado del espacio
            if not (current_user.rol.id == 1 or reserva.usuario_id == current_user.id or is_encargado):
                return CancelReservaMutation(success=False, message="No tiene permiso para cancelar esta reserva.")

            # Definir qué estados se pueden cancelar
            if reserva.estado_reserva.nombre.lower() not in ['pendiente', 'confirmada', 'en espera']:
                return CancelReservaMutation(success=False, message=f"No se puede cancelar una reserva en estado '{reserva.estado_reserva.nombre}'.")

            # No permitir cancelar reservas que ya pasaron o con menos de 24h de antelación
            if reserva.hora_inicio < timezone.now():
                return CancelReservaMutation(success=False, message="No se puede cancelar una reserva que ya ha comenzado o pasado.")
            
            # Validación de 24 horas de antelación
            horas_restantes = (reserva.hora_inicio - timezone.now()).total_seconds() / 3600
            if horas_restantes < 24:
                 return CancelReservaMutation(success=False, message="Solo se pueden cancelar reservas con al menos 24 horas de anticipación.")

            estado_cancelada = EstadoReserva.objects.get(nombre__iexact='Cancelada')
            
            # Guardar el estado anterior para la auditoría
            estado_anterior = reserva.estado_reserva.nombre
            
            reserva.estado_reserva = estado_cancelada
            reserva.save()

            Auditoria.objects.create(
                usuario_id=current_user.id,
                accion='CANCELAR_RESERVA',
                tabla_afectada='reserva',
                registro_id=reserva.id,
                datos={'estado_anterior': estado_anterior}
            )

            # --- START AUTO-PROMOCIÓN LISTA DE ESPERA ---
            reserva_espera = Reserva.objects.filter(
                espacio=reserva.espacio,
                estado_reserva__nombre__iexact='En Espera',
                hora_inicio__lt=reserva.hora_fin,
                hora_fin__gt=reserva.hora_inicio
            ).order_by('fecha_solicitud').first()

            msg_extra = ""
            if reserva_espera:
                 try:
                     st_conf = EstadoReserva.objects.get(nombre__iexact='Confirmada')
                     reserva_espera.estado_reserva = st_conf
                     reserva_espera.aprobado_por_id = None # Sistema
                     reserva_espera.fecha_aprobacion = timezone.now()
                     reserva_espera.save()
                     msg_extra = " Una reserva en espera ha sido promovida a Confirmada."
                     
                     Auditoria.objects.create(
                        usuario_id=current_user.id, 
                        accion='AUTO_PROMOCION_ESPERA', 
                        tabla_afectada='reserva', 
                        registro_id=reserva_espera.id, 
                        datos={'motivo': f'Liberado por cancelación de reserva {reserva.id}'}
                     )
                 except:
                     pass
            # --- END AUTO-PROMOCIÓN ---

            return CancelReservaMutation(success=True, message=f"Reserva cancelada exitosamente.{msg_extra}")
        except Reserva.DoesNotExist:
            return CancelReservaMutation(success=False, message="La reserva no existe.")
        except EstadoReserva.DoesNotExist:
            return CancelReservaMutation(success=False, message="El estado 'Cancelada' no está configurado en el sistema.")


class MarkReservaInasistencia(graphene.Mutation):
    """Marca una reserva como Inasistencia si el usuario no se presentó (20 min después del inicio)."""
    class Arguments:
        id = graphene.ID(required=True)
        motivo = graphene.String()

    reserva = graphene.Field(ReservaType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('aprobar_reserva') # Usamos permiso de encargado/admin
    @is_encargado_or_admin
    def mutate(self, info, id, motivo=None, **kwargs):
        try:
            reserva = Reserva.objects.get(pk=id, espacio_id=kwargs['espacio_id'])
            
            # Verificar tiempo: Debe haber pasado al menos 20 minutos desde el inicio
            limite_tiempo = reserva.hora_inicio + timedelta(minutes=20)
            if timezone.now() < limite_tiempo:
               return MarkReservaInasistencia(success=False, message=f"Aún no han pasado 20 minutos desde el inicio de la reserva ({reserva.hora_inicio.strftime('%H:%M')}).")

            # Solo si está en un estado válido (Pendiente o Confirmada)
            if reserva.estado_reserva.nombre.lower() not in ['pendiente', 'confirmada']:
                 return MarkReservaInasistencia(success=False, message=f"No se puede marcar inasistencia en estado '{reserva.estado_reserva.nombre}'.")

            estado_inasistencia = EstadoReserva.objects.get(nombre__iexact='Inasistencia')
            
            reserva.estado_reserva = estado_inasistencia
            if motivo:
                reserva.motivo_rechazo = motivo # Usamos este campo o creamos uno nuevo si fuera necesario, reusando motivo_rechazo por simplicidad o nota.
            reserva.save()

            Auditoria.objects.create(
                usuario_id=info.context.user_id, 
                accion='MARCAR_INASISTENCIA', 
                tabla_afectada='reserva', 
                registro_id=reserva.id, 
                datos={'motivo': motivo}
            )
            return MarkReservaInasistencia(reserva=reserva, success=True, message="Reserva marcada como inasistencia.")

        except Reserva.DoesNotExist:
            return MarkReservaInasistencia(success=False, message="La reserva no existe o no pertenece al espacio gestionado.")
        except EstadoReserva.DoesNotExist:
             return MarkReservaInasistencia(success=False, message="El estado 'Inasistencia' no está configurado.")


class AsignacionMasivaReservasMutation(graphene.Mutation):
    """
    Crea múltiples reservas en una sola operación.
    Útil para asignar carga horaria semestral a docentes.
    """
    class Arguments:
        reservas = graphene.List(ReservaInputType, required=True)
        auto_aprobar = graphene.Boolean(default_value=True)
    
    success = graphene.Boolean()
    message = graphene.String()
    reservas_creadas = graphene.List(ReservaType)
    errores = graphene.List(graphene.String)
    total_creadas = graphene.Int()
    total_errores = graphene.Int()
    
    @permission_required('aprobar_reserva')  # Solo encargados/admins
    def mutate(self, info, reservas, auto_aprobar=True):
        """
        Crea múltiples reservas validando conflictos.
        Si auto_aprobar=True, las crea como "Confirmada".
        Si auto_aprobar=False, las crea como "Pendiente".
        """
        import pytz
        local_tz = pytz.timezone('America/La_Paz')
        
        reservas_creadas = []
        errores = []
        
        # Determinar el estado según auto_aprobar
        try:
            if auto_aprobar:
                estado = EstadoReserva.objects.get(nombre__iexact='Confirmada')
            else:
                estado = EstadoReserva.objects.get(nombre__iexact='Pendiente')
        except EstadoReserva.DoesNotExist:
            estado_nombre = 'Confirmada' if auto_aprobar else 'Pendiente'
            return AsignacionMasivaReservasMutation(
                success=False,
                message=f"El estado '{estado_nombre}' no está configurado en el sistema.",
                reservas_creadas=[],
                errores=[],
                total_creadas=0,
                total_errores=0
            )
        
        # Procesar cada reserva
        for idx, reserva_input in enumerate(reservas):
            try:
                # Convertir a TIMEZONE AWARE si son naive
                hora_inicio = reserva_input.hora_inicio
                hora_fin = reserva_input.hora_fin
                
                if timezone.is_naive(hora_inicio):
                    hora_inicio = timezone.make_aware(hora_inicio, local_tz)
                
                if timezone.is_naive(hora_fin):
                    hora_fin = timezone.make_aware(hora_fin, local_tz)
                
                # 1. Validaciones básicas de tiempo
                if hora_inicio >= hora_fin:
                    errores.append(f"Reserva #{idx+1}: La hora de inicio debe ser anterior a la hora de fin.")
                    continue
                
                if hora_inicio < timezone.now():
                    errores.append(f"Reserva #{idx+1}: No se puede reservar en una fecha/hora pasada ({hora_inicio.strftime('%Y-%m-%d %H:%M')}).")
                    continue
                
                if reserva_input.cantidad_personas <= 0:
                    errores.append(f"Reserva #{idx+1}: La cantidad de personas debe ser mayor a 0.")
                    continue
                
                # 2. Validar que el espacio y usuario existan
                try:
                    espacio = Espacio.objects.get(pk=reserva_input.espacio_id, activo=True)
                    
                    # Validar credenciales de Encargado (ID 2)
                    # Si es encargado, solo puede reservar en espacios que tenga asignados
                    if info.context.user.rol.id == 2:
                        es_encargado = EncargadoEspacio.objects.filter(usuario=info.context.user, espacio=espacio).exists()
                        if not es_encargado:
                            errores.append(f"Reserva #{idx+1}: Permiso denegado. Usted es encargado pero no tiene asignado el espacio '{espacio.nombre}'.")
                            continue

                except Espacio.DoesNotExist:
                    errores.append(f"Reserva #{idx+1}: El espacio ID {reserva_input.espacio_id} no existe o no está activo.")
                    continue
                
                # 3. Validación de anticipación mínima
                anticipacion_requerida = timezone.now() + timedelta(days=espacio.anticipacion_min_dias)
                if hora_inicio < anticipacion_requerida:
                    errores.append(f"Reserva #{idx+1}: La reserva debe hacerse con al menos {espacio.anticipacion_min_dias} día(s) de anticipación.")
                    continue
                
                # 4. Validación de horario de funcionamiento del espacio
                if not (espacio.horario_inicio <= hora_inicio.time() and hora_fin.time() <= espacio.horario_fin):
                    errores.append(f"Reserva #{idx+1}: El horario solicitado está fuera del horario de funcionamiento del espacio ({espacio.horario_inicio.strftime('%H:%M')} - {espacio.horario_fin.strftime('%H:%M')}).")
                    continue
                
                # 5. Validación de horario específico del día de la semana
                dia_semana = hora_inicio.weekday()
                horarios_disponibles = HorarioEspacio.objects.filter(espacio=espacio, dia_semana=dia_semana, activo=True)
                if not horarios_disponibles.filter(horario_inicio__lte=hora_inicio.time(), horario_fin__gte=hora_fin.time()).exists():
                    errores.append(f"Reserva #{idx+1}: El espacio no está disponible en este horario para el día seleccionado ({hora_inicio.strftime('%A %Y-%m-%d')}).")
                    continue
                
                # 6. Validación de conflictos con otras reservas
                conflictos_reservas = Reserva.objects.filter(
                    espacio=espacio,
                    estado_reserva__nombre__in=['Confirmada', 'Pendiente'],
                    hora_inicio__lt=hora_fin,
                    hora_fin__gt=hora_inicio
                ).exists()
                if conflictos_reservas:
                    errores.append(f"Reserva #{idx+1}: El espacio ya está reservado o pendiente de aprobación en este horario ({hora_inicio.strftime('%Y-%m-%d %H:%M')} - {hora_fin.strftime('%H:%M')}).")
                    continue
                
                # 7. Validación de conflictos con bloqueos
                conflictos_bloqueos = BloqueoEspacio.objects.filter(
                    espacio=espacio,
                    activo=True,
                    fecha_inicio__lt=hora_fin,
                    fecha_fin__gt=hora_inicio
                ).exists()
                if conflictos_bloqueos:
                    errores.append(f"Reserva #{idx+1}: El espacio está bloqueado en el horario solicitado ({hora_inicio.strftime('%Y-%m-%d %H:%M')} - {hora_fin.strftime('%H:%M')}).")
                    continue
                
                # 8. Validación de capacidad
                if reserva_input.cantidad_personas > espacio.capacidad:
                    errores.append(f"Reserva #{idx+1}: La cantidad de personas ({reserva_input.cantidad_personas}) excede la capacidad del espacio ({espacio.capacidad}).")
                    continue
                
                # Si pasó todas las validaciones, crear la reserva
                reserva = Reserva.objects.create(
                    usuario_id=reserva_input.usuario_id,
                    espacio=espacio,
                    estado_reserva=estado,
                    hora_inicio=hora_inicio,
                    hora_fin=hora_fin,
                    motivo=reserva_input.motivo,
                    cantidad_personas=reserva_input.cantidad_personas,
                    aprobado_por_id=info.context.user_id if auto_aprobar else None,
                    fecha_aprobacion=timezone.now() if auto_aprobar else None
                )
                
                reservas_creadas.append(reserva)
                
                # Auditoría
                audit_data = {
                    'espacio_id': reserva_input.espacio_id,
                    'hora_inicio': hora_inicio.isoformat(),
                    'hora_fin': hora_fin.isoformat(),
                    'motivo': reserva_input.motivo,
                    'cantidad_personas': reserva_input.cantidad_personas,
                    'auto_aprobada': auto_aprobar
                }
                Auditoria.objects.create(
                    usuario_id=info.context.user_id,
                    accion='ASIGNACION_MASIVA_RESERVA',
                    tabla_afectada='reserva',
                    registro_id=reserva.id,
                    datos=audit_data
                )
                
            except Exception as e:
                errores.append(f"Reserva #{idx+1}: Error inesperado - {str(e)}")
                continue
        
        # Preparar mensaje de respuesta
        total_creadas = len(reservas_creadas)
        total_errores = len(errores)
        
        if total_creadas > 0 and total_errores == 0:
            message = f"✓ Asignación masiva completada exitosamente. {total_creadas} reservas creadas."
        elif total_creadas > 0 and total_errores > 0:
            message = f"⚠ Asignación masiva parcial. {total_creadas} reservas creadas, {total_errores} con errores."
        else:
            message = f"✗ No se pudo crear ninguna reserva. {total_errores} errores encontrados."
        
        return AsignacionMasivaReservasMutation(
            success=total_creadas > 0,
            message=message,
            reservas_creadas=reservas_creadas,
            errores=errores,
            total_creadas=total_creadas,
            total_errores=total_errores
        )

def procesar_reservas_vencidas(usuario_id):
    """
    Lógica reutilizable para vencer reservas.
    Puede ser llamada por la mutación o por una tarea programada (Cron/Celery).
    """
    try:
        # Verificar estados
        try:
            estado_pendiente = EstadoReserva.objects.get(nombre__iexact='Pendiente')
            estado_vencida = EstadoReserva.objects.get(nombre__iexact='Vencida')
        except EstadoReserva.DoesNotExist:
            return {"success": False, "message": "Estados 'Pendiente' o 'Vencida' no configurados.", "count": 0}

        # Buscar reservas pendientes que ya pasaron su hora de inicio
        now = timezone.now()
        reservas_vencidas = Reserva.objects.filter(
            estado_reserva=estado_pendiente,
            hora_inicio__lt=now
        )
        
        cantidad = reservas_vencidas.count()
        
        if cantidad > 0:
            ids_afectados = list(reservas_vencidas.values_list('id', flat=True))
            reservas_vencidas.update(estado_reserva=estado_vencida)
            
            # Auditoría
            Auditoria.objects.create(
                usuario_id=usuario_id,
                accion='VENCER_RESERVAS',
                tabla_afectada='reserva',
                registro_id=0,
                datos={'cantidad': cantidad, 'ids': ids_afectados}
            )
            
        return {"success": True, "message": f"Proceso completado. {cantidad} reservas marcadas como 'Vencida'.", "count": cantidad}
    except Exception as e:
        return {"success": False, "message": f"Error interno: {str(e)}", "count": 0}


class ExpireReservasMutation(graphene.Mutation):
    """
    Busca reservas en estado 'Pendiente' cuya hora de inicio ya ha pasado
    y las actualiza al estado 'Vencida'.
    Esto es útil para limpiar solicitudes que no fueron atendidas a tiempo.
    """
    success = graphene.Boolean()
    message = graphene.String()
    count = graphene.Int()

    
    def mutate(self, info):
        resultado = procesar_reservas_vencidas(info.context.user_id)
        return ExpireReservasMutation(
            success=resultado['success'],
            message=resultado['message'],
            count=resultado['count']
        )
