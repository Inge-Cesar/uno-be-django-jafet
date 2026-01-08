import graphene
from mvc.models import TipoEspacio
from utils.decorators import permission_required
from ..mutations.tipo_espacio_mutation import TipoEspacioType

class TipoEspacioQuery(graphene.ObjectType):
    """
    Queries para el modelo TipoEspacio.
    """
    all_tipos_espacio = graphene.List(TipoEspacioType, description="Devuelve una lista de todos los tipos de espacio.")
    tipo_espacio_by_id = graphene.Field(TipoEspacioType, id=graphene.ID(required=True), description="Busca un tipo de espacio por su ID.")

    @permission_required('ver_tipos_espacio')
    def resolve_all_tipos_espacio(self, info):
        """
        Resuelve la query para obtener todos los tipos de espacio.
        """
        return TipoEspacio.objects.all()

    @permission_required('ver_tipos_espacio')
    def resolve_tipo_espacio_by_id(self, info, id):
        """
        Resuelve la query para obtener un tipo de espacio por su ID.
        """
        return TipoEspacio.objects.filter(pk=id).first()