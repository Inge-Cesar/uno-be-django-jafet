import graphene
from mvc.models import Rol
from utils.decorators import permission_required

# Para evitar duplicar código, importamos el RolType que ya definimos en las mutaciones.
# En un proyecto más grande, este tipo estaría en un archivo `types.py` compartido.
from ..mutations.rol_mutation import RolType

class RolQuery(graphene.ObjectType):
    """
    Queries para el modelo Rol.
    """
    all_roles = graphene.List(RolType, description="Devuelve una lista de todos los roles.")
    rol_by_id = graphene.Field(RolType, id=graphene.ID(required=True), description="Busca un rol por su ID.")

    @permission_required('ver_roles')
    def resolve_all_roles(self, info):
        """
        Resuelve la query para obtener todos los roles.
        """
        return Rol.objects.all()

    @permission_required('ver_roles')
    def resolve_rol_by_id(self, info, id):
        """
        Resuelve la query para obtener un rol por su ID.
        """
        return Rol.objects.filter(pk=id).first()