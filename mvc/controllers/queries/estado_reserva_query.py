import graphene
from mvc.models import EstadoReserva
from utils.decorators import login_required
from ..mutations.estado_reserva_mutation import EstadoReservaType

class EstadoReservaQuery(graphene.ObjectType):
    """
    Queries para el modelo EstadoReserva.
    """
    all_estados_reserva = graphene.List(EstadoReservaType, description="Devuelve una lista de todos los estados de reserva.")
    estado_reserva_by_id = graphene.Field(EstadoReservaType, id=graphene.ID(required=True), description="Busca un estado de reserva por su ID.")

    @login_required
    def resolve_all_estados_reserva(self, info):
        """
        Resuelve la query para obtener todos los estados de reserva.
        Accesible para cualquier usuario autenticado.
        """
        return EstadoReserva.objects.all()

    @login_required
    def resolve_estado_reserva_by_id(self, info, id):
        """
        Resuelve la query para obtener un estado de reserva por su ID.
        Accesible para cualquier usuario autenticado.
        """
        return EstadoReserva.objects.filter(pk=id).first()