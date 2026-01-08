import graphene
from mvc.models import EncargadoEspacio, Usuario, Espacio
from utils.decorators import permission_required, login_required
from ..mutations.encargado_espacio_mutation import EncargadoEspacioType
from ..mutations.usuario_mutation import UserType
from ..mutations.espacio_mutation import EspacioType

class EncargadoEspacioQuery(graphene.ObjectType):
    """
    Queries para el modelo EncargadoEspacio.
    """
    all_encargados_espacio = graphene.List(
        EncargadoEspacioType,
        description="Devuelve una lista de todas las asignaciones de encargados a espacios."
    )
    encargados_by_espacio = graphene.List(
        UserType,
        espacio_id=graphene.ID(required=True),
        description="Devuelve la lista de usuarios encargados de un espacio específico."
    )
    espacios_by_encargado = graphene.List(
        EspacioType,
        usuario_id=graphene.ID(required=True),
        description="Devuelve la lista de espacios asignados a un usuario encargado específico."
    )
    my_managed_spaces = graphene.List(
        EspacioType,
        description="Devuelve la lista de espacios de los cuales el usuario autenticado es encargado."
    )

    @permission_required('ver_encargados_espacio')
    def resolve_all_encargados_espacio(self, info):
        """Resuelve la query para obtener todas las asignaciones."""
        return EncargadoEspacio.objects.select_related('usuario', 'espacio').all()

    @permission_required('ver_encargados_espacio')
    def resolve_encargados_by_espacio(self, info, espacio_id):
        """Resuelve la query para obtener los usuarios encargados de un espacio."""
        return Usuario.objects.filter(encargadoespacio__espacio_id=espacio_id)

    @login_required
    def resolve_espacios_by_encargado(self, info, usuario_id):
        """
        Resuelve la query para obtener los espacios de un encargado.
        Permite que un usuario consulte sus propios espacios asignados sin permisos especiales.
        Para consultar los espacios de otro usuario, requiere el permiso 'ver_encargados_espacio'.
        """
        current_user = info.context.user
        
        # Si el usuario consulta sus propios espacios, permitir acceso
        if str(current_user.id) == str(usuario_id):
            return Espacio.objects.filter(encargadoespacio__usuario_id=usuario_id)
            
        # Si consulta espacios de otro, verificar permiso
        from mvc.models import RolPermiso
        tiene_permiso = RolPermiso.objects.filter(
            rol=current_user.rol,
            permiso__codigo='ver_encargados_espacio'
        ).exists()
        
        if not tiene_permiso:
            raise Exception("Permiso denegado. Se requiere el permiso 'Ver Encargados de Espacio' (ver_encargados_espacio) para ver asignaciones de otros usuarios.")
            
        return Espacio.objects.filter(encargadoespacio__usuario_id=usuario_id)

    @login_required
    def resolve_my_managed_spaces(self, info):
        # El decorador login_required se encarga de verificar el token 
        # y poblar info.context.user
        user = info.context.user
        return Espacio.objects.filter(encargadoespacio__usuario=user)