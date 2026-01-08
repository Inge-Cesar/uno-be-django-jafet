import graphene
from django.db.models import Q, Count, Sum
from mvc.models import Reserva, Incidente, EncargadoEspacio, Espacio, BloqueoEspacio
from .reserva_query import ReservaType
from ..mutations.incidente_mutation import IncidenteType
from ..mutations.bloqueo_espacio_mutation import BloqueoEspacioType
from ..mutations.espacio_mutation import EspacioType
from utils.decorators import permission_required

# Tipos de Datos para Reportes Tabulares

class EspacioReporteType(graphene.ObjectType):
    """
    Representación tabular de la ocupación de un espacio.
    No es un gráfico, es una fila de reporte.
    """
    id = graphene.ID()
    nombre = graphene.String()
    total_reservas = graphene.Int()
    total_horas = graphene.Float() # Aproximación si se requiere
    ubicacion = graphene.String() # Edificio - Piso

class ReporteQuery(graphene.ObjectType):
    """
    Queries específicas para generar reportes en formato lista/tabla.
    Estrictamente filtrado por roles.
    """
    
    reporte_reservas = graphene.List(
        ReservaType,
        start_date=graphene.String(), # ISO Format
        end_date=graphene.String(),   # ISO Format
        espacio_id=graphene.ID(),
        estado_id=graphene.ID(),
        description="Lista de reservas filtradas por fecha y rol (Admin/Encargado/Docente)."
    )

    reporte_incidentes = graphene.List(
        IncidenteType,
        start_date=graphene.String(),
        end_date=graphene.String(),
        espacio_id=graphene.ID(),
        severidad=graphene.String(),
        estado_id=graphene.ID(),
        description="Lista de incidentes filtrados por fecha y rol (Admin/Encargado/Docente)."
    )

    reporte_ocupacion_espacios = graphene.List(
        EspacioReporteType,
        espacio_id=graphene.ID(),
        tipo_espacio_id=graphene.ID(),
        start_date=graphene.String(),
        end_date=graphene.String(),
        description="Reporte tabular de ocupación de espacios. Solo para Admin y Encargado."
    )

    reporte_bloqueos = graphene.List(
        BloqueoEspacioType,
        start_date=graphene.String(),
        end_date=graphene.String(),
        espacio_id=graphene.ID(),
        tipo_bloqueo=graphene.String(),
        description="Lista de bloqueos de espacios. Admin y Encargado."
    )

    @permission_required('ver_reportes') # Asumiendo un permiso genérico o usar 'ver_reservas'
    def resolve_reporte_reservas(self, info, **kwargs):
        user = info.context.user
        queryset = Reserva.objects.select_related('usuario', 'espacio', 'estado_reserva').all()

        # --- Filtro de Roles ---
        es_admin = user.rol.id == 1
        es_encargado = user.rol.id == 2
        es_docente = user.rol.id == 3

        if not es_admin:
            if es_docente:
                # Docente: SOLO sus reservas
                queryset = queryset.filter(usuario=user)
            elif es_encargado:
                # Encargado: Sus reservas + Reservas en espacios que gestiona
                espacios_ids = EncargadoEspacio.objects.filter(usuario=user).values_list('espacio_id', flat=True)
                queryset = queryset.filter(
                    Q(usuario=user) | Q(espacio_id__in=list(espacios_ids))
                )
            else:
                # Otros roles (si existieran) sin acceso por defecto
                 return Reserva.objects.none()

        # --- Filtros Generales ---
        if kwargs.get('start_date'):
            queryset = queryset.filter(fecha_solicitud__gte=kwargs['start_date'])
        if kwargs.get('end_date'):
            queryset = queryset.filter(fecha_solicitud__lte=kwargs['end_date'])
        
        if kwargs.get('espacio_id'):
            # Validar si el encargado tiene permiso sobre este espacio específico si intenta filtrar
            if es_encargado and not es_admin:
                 espacios_ids = EncargadoEspacio.objects.filter(usuario=user).values_list('espacio_id', flat=True)
                 if int(kwargs['espacio_id']) not in espacios_ids:
                     # Si filtra por un espacio que no es suyo, y no es su propia reserva...
                     # Simplificación: Dejamos que el filtro Q principal maneje la seguridad, 
                     # pero aquí restringimos el filtro explícito.
                     pass 
            queryset = queryset.filter(espacio_id=kwargs['espacio_id'])
            
        if kwargs.get('estado_id'):
            queryset = queryset.filter(estado_reserva_id=kwargs['estado_id'])

        return queryset.order_by('-fecha_solicitud')

    @permission_required('ver_reportes')
    def resolve_reporte_incidentes(self, info, **kwargs):
        user = info.context.user
        queryset = Incidente.objects.select_related('reserva', 'reserva__espacio', 'estado_incidente').all()

        es_admin = user.rol.id == 1
        es_encargado = user.rol.id == 2
        es_docente = user.rol.id == 3

        if not es_admin:
            if es_docente:
                # Docente: SOLO incidentes reportados por él o de sus reservas
                queryset = queryset.filter(
                    Q(reportado_por=user) | Q(reserva__usuario=user)
                )
            elif es_encargado:
                # Encargado: Sus incidentes + Incidentes en sus espacios
                espacios_ids = EncargadoEspacio.objects.filter(usuario=user).values_list('espacio_id', flat=True)
                queryset = queryset.filter(
                    Q(reportado_por=user) | 
                    Q(reserva__usuario=user) |
                    Q(reserva__espacio_id__in=list(espacios_ids))
                )
            else:
                return Incidente.objects.none()

        # --- Filtros ---
        if kwargs.get('start_date'):
            queryset = queryset.filter(fecha_reporte__gte=kwargs['start_date'])
        if kwargs.get('end_date'):
            queryset = queryset.filter(fecha_reporte__lte=kwargs['end_date'])
        
        if kwargs.get('espacio_id'):
            queryset = queryset.filter(reserva__espacio_id=kwargs['espacio_id'])
            
        if kwargs.get('severidad'):
            queryset = queryset.filter(severidad=kwargs['severidad'])
            
        if kwargs.get('estado_id'):
            queryset = queryset.filter(estado_incidente_id=kwargs['estado_id'])

        return queryset.order_by('-fecha_reporte')

    @permission_required('ver_reportes')
    def resolve_reporte_ocupacion_espacios(self, info, **kwargs):
        """
        Reporte exclusivo para Admin y Encargado.
        El docente NO tiene acceso a ver ocupación global ni parcial de espacios.
        """
        user = info.context.user
        es_admin = user.rol.id == 1
        es_encargado = user.rol.id == 2

        if not (es_admin or es_encargado):
            return [] # Docentes returns empty

        # Base Query
        espacios = Espacio.objects.filter(activo=True)

        if es_encargado and not es_admin:
            espacios_ids = EncargadoEspacio.objects.filter(usuario=user).values_list('espacio_id', flat=True)
            espacios = espacios.filter(id__in=espacios_ids)

        if kwargs.get('espacio_id'):
            espacios = espacios.filter(id=kwargs['espacio_id'])
        
        if kwargs.get('tipo_espacio_id'):
            espacios = espacios.filter(tipo_espacio_id=kwargs['tipo_espacio_id'])

        # Annotate con conteo de reservas en el rango
        filter_kwargs = {}
        if kwargs.get('start_date'):
            filter_kwargs['reservas_asociadas__fecha_solicitud__gte'] = kwargs['start_date']
        if kwargs.get('end_date'):
            filter_kwargs['reservas_asociadas__fecha_solicitud__lte'] = kwargs['end_date']
        
        # Nota: 'reservas_asociadas' asume un related_name en el modelo Reserva hacia Espacio. 
        # Verifiqué modelo Reserva: space_field es 'espacio', el related_name por defecto es 'reserva_set'.
        # Voy a usar 'reserva_set' o verificar si tiene related_name.
        # En el archivo reserva.py visto anteriormente:
        # espacio = models.ForeignKey(..., related_name='reservas_solicitadas' ? NO, related_name en usuario.)
        # El campo espacio NO tiene related_name explícito, así que es 'reserva_set'.
        
        # Mejor hacemos la iteración manual o prefetch para evitar complejidad con Count filter
        # Pero Count con filter es más eficiente.
        
        results = []
        for espacio in espacios:
            reservas_qs = espacio.reserva_set.all()
            if kwargs.get('start_date'):
                reservas_qs = reservas_qs.filter(fecha_solicitud__gte=kwargs['start_date'])
            if kwargs.get('end_date'):
                reservas_qs = reservas_qs.filter(fecha_solicitud__lte=kwargs['end_date'])
            
            count = reservas_qs.count()
            
            # Ubicacion simple
            ubicacion = f"{espacio.edificio.nombre} - {espacio.piso}"
            
            results.append({
                'id': espacio.id,
                'nombre': espacio.nombre,
                'total_reservas': count,
                'total_horas': 0.0, # Placeholder, lógica de horas requiere diff fechas
                'ubicacion': ubicacion
            })
            
        return [EspacioReporteType(**r) for r in results]

    @permission_required('ver_reportes')
    def resolve_reporte_bloqueos(self, info, **kwargs):
        """
        Reporte de bloqueos.
        - Admin: Ve todo.
        - Encargado: Ve bloqueos de sus espacios.
        - Docente: No tiene acceso (vacío o denegado).
        """
        user = info.context.user
        queryset = BloqueoEspacio.objects.select_related('espacio', 'creado_por').all()

        es_admin = user.rol.id == 1
        es_encargado = user.rol.id == 2

        if not (es_admin or es_encargado):
            return BloqueoEspacio.objects.none()

        if es_encargado and not es_admin:
            espacios_ids = EncargadoEspacio.objects.filter(usuario=user).values_list('espacio_id', flat=True)
            queryset = queryset.filter(espacio_id__in=list(espacios_ids))
        
        # Filtros
        if kwargs.get('start_date'):
            queryset = queryset.filter(fecha_inicio__gte=kwargs['start_date'])
        if kwargs.get('end_date'):
            queryset = queryset.filter(fecha_inicio__lte=kwargs['end_date'])
        
        if kwargs.get('espacio_id'):
            queryset = queryset.filter(espacio_id=kwargs['espacio_id'])
        
        if kwargs.get('tipo_bloqueo'):
            queryset = queryset.filter(tipo_bloqueo=kwargs['tipo_bloqueo'])
            
        return queryset.order_by('-fecha_inicio')
