import graphene
from mvc.models import BloqueoEspacio, EncargadoEspacio, Usuario
from utils.decorators import permission_required
from ..mutations.bloqueo_espacio_mutation import BloqueoEspacioType

class BloqueoEspacioQuery(graphene.ObjectType):
    """
    Queries para el modelo BloqueoEspacio.
    """
    all_bloqueos_espacio = graphene.List(
        BloqueoEspacioType,
        espacio_id=graphene.ID(description="Filtra los bloqueos por el ID de un espacio."),
        description="Devuelve una lista de todos los bloqueos de espacio, con filtros opcionales."
    )
    bloqueo_espacio_by_id = graphene.Field(BloqueoEspacioType, id=graphene.ID(required=True), description="Busca un bloqueo de espacio por su ID.")

    # @permission_required('ver_bloqueos_espacio') -> Comentado para permitir que todos vean disponibilidad
    def resolve_all_bloqueos_espacio(self, info, espacio_id=None):
        """
        Resuelve la query para obtener todos los bloqueos de espacio, optimizando las consultas.
        Filtra según el rol del usuario:
        - Admin (ID 1): Ve todos los bloqueos
        - Encargado (ID 2): Solo ve bloqueos de sus espacios asignados
        - Docente (ID 3): Ve todos los bloqueos (para verificar disponibilidad)
        """
        queryset = BloqueoEspacio.objects.select_related('espacio', 'creado_por', 'espacio__edificio').all()
        
        # Obtener usuario actual
        current_user = Usuario.objects.select_related('rol').get(id=info.context.user_id)
        
        # Si es encargado (ID 2), filtrar solo sus espacios
        if current_user.rol.id == 2:
            espacios_ids = EncargadoEspacio.objects.filter(usuario=current_user).values_list('espacio_id', flat=True)
            queryset = queryset.filter(espacio_id__in=list(espacios_ids))
        # Admin (ID 1) y Docente (ID 3) ven todos los bloqueos
        
        if espacio_id:
            queryset = queryset.filter(espacio_id=espacio_id)
        return queryset

    @permission_required('ver_bloqueos_espacio')
    def resolve_bloqueo_espacio_by_id(self, info, id):
        """
        Resuelve la query para obtener un bloqueo de espacio por su ID.
        Valida que el encargado solo pueda ver bloqueos de sus espacios.
        """
        bloqueo = BloqueoEspacio.objects.select_related('espacio', 'creado_por', 'espacio__edificio').filter(pk=id).first()
        
        if not bloqueo:
            return None
        
        # Obtener usuario actual
        current_user = Usuario.objects.select_related('rol').get(id=info.context.user_id)
        
        # Si es encargado (ID 2), validar que gestione este espacio
        if current_user.rol.id == 2:
            es_encargado = EncargadoEspacio.objects.filter(usuario=current_user, espacio=bloqueo.espacio).exists()
            if not es_encargado:
                return None  # No tiene permiso para ver este bloqueo
        # Admin (ID 1) y Docente (ID 3) pueden ver cualquier bloqueo
        
        return bloqueo