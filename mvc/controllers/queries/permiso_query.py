import graphene
from mvc.models import Permiso
from utils.decorators import permission_required
from ..mutations.permiso_mutation import PermisoType

class PermisoQuery(graphene.ObjectType):
    """
    Queries para el modelo Permiso.
    """
    all_permisos = graphene.List(PermisoType, description="Devuelve una lista de todos los permisos.")
    permiso_by_id = graphene.Field(PermisoType, id=graphene.ID(required=True), description="Busca un permiso por su ID.")

    @permission_required('ver_permisos')
    def resolve_all_permisos(self, info):
        """Resuelve la query para obtener todos los permisos."""
        return Permiso.objects.all()

    @permission_required('ver_permisos')
    def resolve_permiso_by_id(self, info, id):
        """Resuelve la query para obtener un permiso por su ID."""
        return Permiso.objects.filter(pk=id).first()