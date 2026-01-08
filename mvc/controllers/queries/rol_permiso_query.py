import graphene
from mvc.models import Permiso
from utils.decorators import permission_required
from ..mutations.permiso_mutation import PermisoType

class RolPermisoQuery(graphene.ObjectType):
    """
    Queries para las relaciones entre Roles y Permisos.
    """
    permisos_by_rol = graphene.List(
        PermisoType,
        rol_id=graphene.ID(required=True),
        description="Devuelve una lista de todos los permisos asignados a un rol específico."
    )

    @permission_required('ver_roles')
    def resolve_permisos_by_rol(self, info, rol_id):
        """Resuelve la query para obtener los permisos de un rol."""
        # Usamos el ORM de Django para consultar a través de la relación inversa.
        return Permiso.objects.filter(rolpermiso__rol_id=rol_id)