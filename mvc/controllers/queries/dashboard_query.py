import graphene
from django.db.models import Count, Q, F
from django.db.models.functions import TruncDay
from django.utils import timezone
from datetime import timedelta
from mvc.models import Usuario, Espacio, Edificio, BloqueoEspacio, Reserva
from utils.decorators import permission_required

# --- Definiciones de Tipos ---

class StatCardType(graphene.ObjectType):
    label = graphene.String()
    value = graphene.String()
    change = graphene.String()
    change_type = graphene.String()

class TimeSeriesPointType(graphene.ObjectType):
    date = graphene.String()
    value = graphene.Int()

class TimeSeriesGraphType(graphene.ObjectType):
    label = graphene.String()
    points = graphene.List(TimeSeriesPointType)

class RankingItemType(graphene.ObjectType):
    id = graphene.ID()
    name = graphene.String()
    value = graphene.Int()

class DashboardDataType(graphene.ObjectType):
    """Agrupa todos los datos (Legacy wrapper)."""
    stat_cards = graphene.List(StatCardType)
    reservations_over_time = graphene.Field(TimeSeriesGraphType)
    top_espacios = graphene.List(RankingItemType)
    top_edificios = graphene.List(RankingItemType)

class DashboardStatsType(graphene.ObjectType):
    """Estadísticas generales y gráficos temporal."""
    stat_cards = graphene.List(StatCardType)
    reservations_over_time = graphene.Field(TimeSeriesGraphType)

class DashboardQuery(graphene.ObjectType):
    """
    Query modular para el Dashboard.
    Permite consultar secciones por separado.
    """
    
    # 1. Estadísticas Generales (Tarjetas + Gráfico)
    dashboard_stats = graphene.Field(
        DashboardStatsType,
        days=graphene.Int(default_value=30, description="Días para análisis temporal.")
    )

    # 2. Ranking Separado: Top Espacios (Filtrado estricto)
    top_espacios_list = graphene.List(
        RankingItemType, 
        limit=graphene.Int(default_value=5),
        days=graphene.Int(default_value=30),
        description="Ranking de espacios individuales (excluyendo edificios)."
    )

    # 3. Ranking Separado: Top Edificios
    top_edificios_list = graphene.List(
        RankingItemType, 
        limit=graphene.Int(default_value=5),
        days=graphene.Int(default_value=30),
        description="Ranking de edificios más activos."
    )

    # --- CAMPOS LEGACY (Para compatibilidad con Frontend actual) ---
    dashboard_data = graphene.Field(
        "mvc.controllers.queries.dashboard_query.DashboardDataType", # Usamos string o definimos la clase abajo
        days=graphene.Int(default_value=30)
    )

    @permission_required('ver_dashboard')
    def resolve_dashboard_data(self, info, days):
        stats = self.resolve_dashboard_stats(info, days)
        top_espacios = self.resolve_top_espacios_list(info, 5, days)
        top_edificios = self.resolve_top_edificios_list(info, 5, days)
        
        return {
            'stat_cards': stats['stat_cards'],
            'reservations_over_time': stats['reservations_over_time'],
            'top_espacios': top_espacios,
            'top_edificios': top_edificios
        }


    @permission_required('ver_dashboard')
    def resolve_dashboard_stats(self, info, days):
        now = timezone.now()
        start_date = now - timedelta(days=days)
        previous_period_start = start_date - timedelta(days=days)

        # -- KPIs --
        total_users = Usuario.objects.count()
        
        # Reservas
        total_reservations = Reserva.objects.count()
        new_reservations_current = Reserva.objects.filter(fecha_solicitud__gte=start_date).count()
        new_reservations_previous = Reserva.objects.filter(fecha_solicitud__gte=previous_period_start, fecha_solicitud__lt=start_date).count()

        total_espacios = Espacio.objects.filter(activo=True).count()
        total_edificios = Edificio.objects.filter(activo=True).count()

        def get_change(current, previous):
            if previous == 0:
                return "100%" if current > 0 else "0%", 'increase' if current > 0 else 'neutral'
            change_percent = ((current - previous) / previous) * 100
            change_type = 'increase' if change_percent >= 0 else 'decrease'
            return f"{change_percent:.1f}%", change_type

        reservation_change, reservation_change_type = get_change(new_reservations_current, new_reservations_previous)

        stat_cards = [
            {'label': 'Total de Usuarios', 'value': str(total_users), 'change': 'N/A', 'change_type': 'neutral'},
            {'label': 'Total de Reservas', 'value': str(total_reservations), 'change': reservation_change, 'change_type': reservation_change_type},
            {'label': 'Espacios Activos', 'value': str(total_espacios), 'change': 'N/A', 'change_type': 'neutral'},
            {'label': 'Edificios Activos', 'value': str(total_edificios), 'change': 'N/A', 'change_type': 'neutral'},
        ]

        # -- Gráfico Temporal --
        reservations_by_day = (
            Reserva.objects
            .filter(fecha_solicitud__gte=start_date)
            .annotate(day=TruncDay('fecha_solicitud'))
            .values('day')
            .annotate(count=Count('id'))
            .order_by('day')
        )
        points = [{'date': item['day'].strftime('%Y-%m-%d'), 'value': item['count']} for item in reservations_by_day]

        return {
            'stat_cards': stat_cards,
            'reservations_over_time': {'label': f'Reservas últimos {days} días', 'points': points}
        }

    @permission_required('ver_dashboard')
    def resolve_top_espacios_list(self, info, limit, days):
        start_date = timezone.now() - timedelta(days=days)
        
        # Filtro estricto: Ignorar Edificios camuflados como Espacios
        data = (
            Reserva.objects
            .filter(fecha_solicitud__gte=start_date)
            .exclude(espacio__nombre=F('espacio__edificio__nombre'))
            .exclude(espacio__nombre__icontains='Edificio') # Use icontains instead of istartswith for broader safety
            .exclude(espacio__tipo_espacio__nombre__icontains='Edificio')
            .values('espacio__id', 'espacio__nombre')
            .annotate(total=Count('id'))
            .order_by('-total')[:limit]
        )
        return [{'id': i['espacio__id'], 'name': i['espacio__nombre'], 'value': i['total']} for i in data]

    @permission_required('ver_dashboard')
    def resolve_top_edificios_list(self, info, limit, days):
        start_date = timezone.now() - timedelta(days=days)
        
        data = (
            Reserva.objects
            .filter(fecha_solicitud__gte=start_date)
            .values('espacio__edificio__id', 'espacio__edificio__nombre')
            .annotate(total=Count('id'))
            .order_by('-total')[:limit]
        )
        return [{'id': i['espacio__edificio__id'], 'name': i['espacio__edificio__nombre'], 'value': i['total']} for i in data]