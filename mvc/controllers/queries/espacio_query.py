import graphene
from mvc.models import Espacio, EncargadoEspacio, Usuario
from utils.decorators import permission_required
from ..mutations.espacio_mutation import EspacioType

class EspacioQuery(graphene.ObjectType):
    """
    Queries para el modelo Espacio.
    """
    all_espacios = graphene.List(
        EspacioType,
        edificio_id=graphene.ID(description="Filtra los espacios por el ID de un edificio."),
        description="Devuelve una lista de todos los espacios, con filtros opcionales."
    )
    espacio_by_id = graphene.Field(EspacioType, id=graphene.ID(required=True), description="Busca un espacio por su ID.")

    @permission_required('ver_espacios')
    def resolve_all_espacios(self, info, edificio_id=None):
        """
        Resuelve la query para obtener todos los espacios, optimizando las consultas a la base de datos.
        Filtra según el rol del usuario:
        - Admin (ID 1): Ve todos los espacios
        - Encargado (ID 2): Solo ve sus espacios asignados
        - Docente (ID 3): Ve todos los espacios
        """
        queryset = Espacio.objects.select_related('edificio', 'tipo_espacio').filter(activo=True)
        
        # Obtener usuario actual
        try:
            current_user = Usuario.objects.select_related('rol').get(id=info.context.user_id)
            
            # Si es encargado (ID 2), filtrar solo sus espacios asignados
            if current_user.rol.id == 2:
                espacios_ids = EncargadoEspacio.objects.filter(usuario=current_user).values_list('espacio_id', flat=True)
                queryset = queryset.filter(id__in=list(espacios_ids))
        except Exception:
            # Si hay error obteniendo usuario (ej: no autenticado), no filtras (o devuelves vacío según política)
            # Por ahora dejaremos que el decorador maneje la autenticación
            pass
        
        if edificio_id:
            queryset = queryset.filter(edificio_id=edificio_id)
        return queryset

    @permission_required('ver_espacios')
    def resolve_espacio_by_id(self, info, id):
        """
        Resuelve la query para obtener un espacio por su ID.
        Valida que el encargado solo pueda ver sus espacios asignados.
        """
        espacio = Espacio.objects.select_related('edificio', 'tipo_espacio').filter(pk=id, activo=True).first()
        
        if not espacio:
            return None
        
        # Obtener usuario actual
        current_user = Usuario.objects.select_related('rol').get(id=info.context.user_id)
        
        # Si es encargado (ID 2), validar que gestione este espacio
        if current_user.rol.id == 2:
            es_encargado = EncargadoEspacio.objects.filter(usuario=current_user, espacio=espacio).exists()
            if not es_encargado:
                return None  # No tiene permiso para ver este espacio
        # Admin (ID 1) y Docente (ID 3) pueden ver cualquier espacio
        
        return espacio