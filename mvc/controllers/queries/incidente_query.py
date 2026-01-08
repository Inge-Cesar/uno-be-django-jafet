import graphene
from mvc.models import Incidente
from utils.decorators import permission_required
from ..mutations.incidente_mutation import IncidenteType

class IncidenteQuery(graphene.ObjectType):
    """
    Queries para el modelo Incidente.
    """
    all_incidentes = graphene.List(IncidenteType, description="Devuelve una lista de todos los incidentes.")
    incidente_by_id = graphene.Field(IncidenteType, id=graphene.ID(required=True), description="Busca un incidente por su ID.")
    incidentes_by_reserva = graphene.List(IncidenteType, reserva_id=graphene.ID(required=True), description="Busca incidentes por ID de reserva.")

    @permission_required('ver_incidentes')
    def resolve_all_incidentes(self, info):
        return Incidente.objects.all().order_by('-fecha_reporte')

    @permission_required('ver_incidentes')
    def resolve_incidente_by_id(self, info, id):
        return Incidente.objects.filter(pk=id).first()
        
    @permission_required('ver_incidentes')
    def resolve_incidentes_by_reserva(self, info, reserva_id):
        return Incidente.objects.filter(reserva_id=reserva_id).order_by('-fecha_reporte')
