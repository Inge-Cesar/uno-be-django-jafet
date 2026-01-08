import graphene

class StatCardType(graphene.ObjectType):
    """Representa una tarjeta con un valor principal y una tendencia."""
    label = graphene.String(description="El título de la métrica (ej: 'Total de Usuarios').")
    value = graphene.String(description="El valor principal de la métrica.")
    change = graphene.String(description="El cambio porcentual o absoluto respecto al período anterior.")
    change_type = graphene.String(description="Indica si el cambio es 'increase' (positivo) o 'decrease' (negativo).")


class TimeSeriesPointType(graphene.ObjectType):
    """Representa un punto de datos en un gráfico de series de tiempo."""
    date = graphene.String(description="La fecha o período para este punto de datos (ej: '2023-10-26').")
    value = graphene.Int(description="El valor numérico para esa fecha.")


class TimeSeriesGraphType(graphene.ObjectType):
    """Representa los datos completos para un gráfico de series de tiempo."""
    label = graphene.String(description="El título del gráfico (ej: 'Reservas por Día').")
    points = graphene.List(TimeSeriesPointType, description="La lista de puntos de datos.")


class RankingItemType(graphene.ObjectType):
    """Representa un elemento en una lista de ranking."""
    id = graphene.ID(description="El ID del elemento (ej: ID del espacio o edificio).")
    name = graphene.String(description="El nombre del elemento.")
    value = graphene.Int(description="El valor por el cual se está rankeando (ej: número de reservas).")


class DashboardDataType(graphene.ObjectType):
    """
    Agrupa todos los datos necesarios para renderizar el dashboard principal.
    """
    stat_cards = graphene.List(StatCardType, description="Una lista de tarjetas de estadísticas clave.")
    reservations_over_time = graphene.Field(TimeSeriesGraphType, description="Datos para el gráfico de reservas en el tiempo.")
    top_espacios = graphene.List(RankingItemType, description="Ranking de los espacios más reservados.")
    top_edificios = graphene.List(RankingItemType, description="Ranking de los edificios con más reservas.")
    # Puedes añadir más campos aquí a medida que el dashboard crezca.
    # Por ejemplo:
    # recent_activity = graphene.List(ActivityFeedItemType)
    # space_occupancy_rate = graphene.Field(GaugeType)