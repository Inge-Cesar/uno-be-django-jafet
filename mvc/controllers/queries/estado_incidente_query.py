import graphene
from mvc.models import EstadoIncidente
from utils.decorators import permission_required
from ..mutations.estado_incidente_mutation import EstadoIncidenteType

class EstadoIncidenteQuery(graphene.ObjectType):
    """
    Queries para el modelo EstadoIncidente.
    """
    all_estados_incidente = graphene.List(EstadoIncidenteType, description="Devuelve una lista de todos los estados de incidente.")
    estado_incidente_by_id = graphene.Field(EstadoIncidenteType, id=graphene.ID(required=True), description="Busca un estado de incidente por su ID.")

    @permission_required('ver_estados_incidente')
    def resolve_all_estados_incidente(self, info):
        """
        Resuelve la query para obtener todos los estados de incidente.
        """
        return EstadoIncidente.objects.all()

    @permission_required('ver_estados_incidente')
    def resolve_estado_incidente_by_id(self, info, id):
        """
        Resuelve la query para obtener un estado de incidente por su ID.
        """
        return EstadoIncidente.objects.filter(pk=id).first()
