import graphene
from mvc.models import Edificio
from utils.decorators import permission_required
from ..mutations.edificio_mutation import EdificioType

class EdificioQuery(graphene.ObjectType):
    """
    Queries para el modelo Edificio.
    """
    all_edificios = graphene.List(EdificioType, description="Devuelve una lista de todos los edificios.")
    edificio_by_id = graphene.Field(EdificioType, id=graphene.ID(required=True), description="Busca un edificio por su ID.")

    @permission_required('ver_edificios')
    def resolve_all_edificios(self, info):
        """
        Resuelve la query para obtener todos los edificios.
        """
        return Edificio.objects.all()

    @permission_required('ver_edificios')
    def resolve_edificio_by_id(self, info, id):
        """
        Resuelve la query para obtener un edificio por su ID.
        """
        return Edificio.objects.filter(pk=id).first()