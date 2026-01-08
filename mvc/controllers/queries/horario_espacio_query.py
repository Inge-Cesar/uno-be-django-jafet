import graphene
from mvc.models import HorarioEspacio
from utils.decorators import permission_required
from ..mutations.horario_espacio_mutation import HorarioEspacioType

class HorarioEspacioQuery(graphene.ObjectType):
    """
    Queries para el modelo HorarioEspacio.
    """
    all_horarios_espacio = graphene.List(
        HorarioEspacioType,
        espacio_id=graphene.ID(description="Filtra los horarios por el ID de un espacio."),
        description="Devuelve una lista de todos los horarios de espacio, con filtros opcionales."
    )
    horario_espacio_by_id = graphene.Field(HorarioEspacioType, id=graphene.ID(required=True), description="Busca un horario de espacio por su ID.")

    @permission_required('ver_horarios_espacio')
    def resolve_all_horarios_espacio(self, info, espacio_id=None):
        """
        Resuelve la query para obtener todos los horarios de espacio, optimizando las consultas.
        """
        queryset = HorarioEspacio.objects.select_related('espacio').all()
        if espacio_id:
            queryset = queryset.filter(espacio_id=espacio_id)
        return queryset.order_by('dia_semana', 'horario_inicio')

    @permission_required('ver_horarios_espacio')
    def resolve_horario_espacio_by_id(self, info, id):
        """
        Resuelve la query para obtener un horario de espacio por su ID.
        """
        return HorarioEspacio.objects.select_related('espacio').filter(pk=id).first()