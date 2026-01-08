import graphene
from mvc.models import Reserva, EncargadoEspacio
from utils.decorators import permission_required, login_required
from ..mutations.reserva_mutation import ReservaType
from django.db.models import Q

class ReservaQuery(graphene.ObjectType):
    """
    Queries para el modelo Reserva.
    """
    all_reservas = graphene.List(
        ReservaType,
        espacio_id=graphene.ID(),
        usuario_id=graphene.ID(),
        estado_id=graphene.ID(),
        description="Devuelve una lista de reservas. Los admins ven todo, los encargados ven las de sus espacios, y los usuarios ven las suyas."
    )
    reserva_by_id = graphene.Field(ReservaType, id=graphene.ID(required=True), description="Busca una reserva por su ID.")
    my_reservas = graphene.List(ReservaType, description="Devuelve las reservas del usuario autenticado.")
    my_managed_space_reservations = graphene.List(
        ReservaType,
        description="Devuelve las reservas asociadas a los espacios que el usuario gestiona."
    )

    @permission_required('ver_reservas')
    def resolve_all_reservas(self, info, **kwargs):
        user = info.context.user
        queryset = Reserva.objects.select_related('usuario', 'espacio', 'estado_reserva', 'aprobado_por').all()

        # Si el usuario no es admin (1) ni docente (3) ni encargado (2), filtramos lo que puede ver
        allowed_role_ids = [1, 2, 3]  # admin, encargado, docente
        if user.rol.id not in allowed_role_ids:
            # Obtenemos los IDs de los espacios de los que es encargado
            espacios_encargado_ids = EncargadoEspacio.objects.filter(usuario=user).values_list('espacio_id', flat=True)
            
            # Filtramos para que vea solo sus reservas o las de los espacios que gestiona
            queryset = queryset.filter(
                Q(usuario=user) | Q(espacio_id__in=list(espacios_encargado_ids))
            )

        # Aplicar filtros adicionales de la query
        if kwargs.get('espacio_id'):
            queryset = queryset.filter(espacio_id=kwargs['espacio_id'])
        if kwargs.get('usuario_id'):
            # Un no-admin/no-privileged solo puede filtrar por su propio ID de usuario
            if user.rol.id not in [1, 2, 3] and str(user.id) != kwargs.get('usuario_id'):
                 return Reserva.objects.none() # Devuelve un queryset vacío
            queryset = queryset.filter(usuario_id=kwargs['usuario_id'])
        if kwargs.get('estado_id'):
            queryset = queryset.filter(estado_reserva_id=kwargs['estado_id'])

        return queryset.order_by('-fecha_solicitud')

    @permission_required('ver_detalle_reserva')
    def resolve_reserva_by_id(self, info, id):
        user = info.context.user
        reserva = Reserva.objects.select_related('usuario', 'espacio', 'estado_reserva', 'aprobado_por').filter(pk=id).first()
        if not reserva:
            return None
        
        # Validar permisos de acceso
        es_admin = user.rol.id == 1
        es_docente = user.rol.id == 3
        es_encargado_rol = user.rol.id == 2
        es_dueño = reserva.usuario_id == user.id
        es_encargado_espacio = EncargadoEspacio.objects.filter(usuario=user, espacio=reserva.espacio).exists()

        if es_admin or es_docente or es_encargado_rol or es_dueño or es_encargado_espacio:
            return reserva
        return None

    @permission_required('ver_reservas')
    def resolve_my_reservas(self, info):
        return Reserva.objects.filter(usuario_id=info.context.user_id).select_related('espacio', 'estado_reserva').order_by('-fecha_solicitud')

    @login_required
    def resolve_my_managed_space_reservations(self, info):
        user = info.context.user
        
        # 1. Encontrar los espacios que gestiona este usuario
        espacios_ids = EncargadoEspacio.objects.filter(usuario=user).values_list('espacio_id', flat=True)
        
        # 2. Devolver las reservas de esos espacios
        return Reserva.objects.select_related('usuario', 'espacio', 'estado_reserva').filter(
            espacio_id__in=list(espacios_ids)
        ).order_by('-fecha_solicitud')