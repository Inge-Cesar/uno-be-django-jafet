from datetime import datetime, timedelta
import pytz


def generar_reservas_semestre(
    usuario_id,
    espacio_id,
    dia_semana,  # 0=Lunes, 1=Martes, ..., 6=Domingo
    hora_inicio_str,  # "08:00:00"
    hora_fin_str,     # "10:00:00"
    fecha_inicio_semestre,  # "2025-03-01"
    fecha_fin_semestre,     # "2025-06-30"
    motivo,
    cantidad_personas
):
    """
    Genera un array de objetos de reserva para todas las fechas
    que coincidan con el día de la semana especificado dentro del rango semestral.
    
    Args:
        usuario_id: ID del usuario (docente) que tendrá las reservas
        espacio_id: ID del espacio a reservar
        dia_semana: Día de la semana (0=Lunes, 6=Domingo)
        hora_inicio_str: Hora de inicio en formato "HH:MM:SS"
        hora_fin_str: Hora de fin en formato "HH:MM:SS"
        fecha_inicio_semestre: Fecha de inicio del semestre en formato "YYYY-MM-DD"
        fecha_fin_semestre: Fecha de fin del semestre en formato "YYYY-MM-DD"
        motivo: Motivo de la reserva (ej: "Programación I - Clase Regular")
        cantidad_personas: Cantidad de personas esperadas
    
    Returns:
        List[dict]: Lista de diccionarios con los datos de cada reserva
        
    Ejemplo:
        >>> reservas = generar_reservas_semestre(
        ...     usuario_id=5,
        ...     espacio_id=10,
        ...     dia_semana=0,  # Lunes
        ...     hora_inicio_str="08:00:00",
        ...     hora_fin_str="10:00:00",
        ...     fecha_inicio_semestre="2025-03-01",
        ...     fecha_fin_semestre="2025-06-30",
        ...     motivo="Programación I - Clase Regular",
        ...     cantidad_personas=30
        ... )
        >>> len(reservas)  # Número de lunes entre marzo y junio
        17
    """
    reservas = []
    local_tz = pytz.timezone('America/La_Paz')
    
    # Parsear fechas
    fecha_actual = datetime.strptime(fecha_inicio_semestre, '%Y-%m-%d').date()
    fecha_fin = datetime.strptime(fecha_fin_semestre, '%Y-%m-%d').date()
    
    # Parsear horas
    hora_inicio = datetime.strptime(hora_inicio_str, '%H:%M:%S').time()
    hora_fin = datetime.strptime(hora_fin_str, '%H:%M:%S').time()
    
    # Iterar por cada día del semestre
    while fecha_actual <= fecha_fin:
        # Si el día coincide con el día de la semana deseado
        if fecha_actual.weekday() == dia_semana:
            # Crear datetime combinando fecha y hora
            dt_inicio = local_tz.localize(datetime.combine(fecha_actual, hora_inicio))
            dt_fin = local_tz.localize(datetime.combine(fecha_actual, hora_fin))
            
            reservas.append({
                'usuario_id': usuario_id,
                'espacio_id': espacio_id,
                'hora_inicio': dt_inicio,
                'hora_fin': dt_fin,
                'motivo': motivo,
                'cantidad_personas': cantidad_personas
            })
        
        fecha_actual += timedelta(days=1)
    
    return reservas


def generar_multiples_cargas_semestre(cargas_config):
    """
    Genera reservas para múltiples configuraciones de carga horaria.
    
    Args:
        cargas_config: Lista de diccionarios con la configuración de cada carga
        
    Ejemplo:
        >>> cargas = [
        ...     {
        ...         'usuario_id': 5,
        ...         'espacio_id': 10,
        ...         'dia_semana': 0,  # Lunes
        ...         'hora_inicio_str': "08:00:00",
        ...         'hora_fin_str': "10:00:00",
        ...         'fecha_inicio_semestre': "2025-03-01",
        ...         'fecha_fin_semestre': "2025-06-30",
        ...         'motivo': "Programación I",
        ...         'cantidad_personas': 30
        ...     },
        ...     {
        ...         'usuario_id': 5,
        ...         'espacio_id': 10,
        ...         'dia_semana': 3,  # Jueves
        ...         'hora_inicio_str': "14:00:00",
        ...         'hora_fin_str': "16:00:00",
        ...         'fecha_inicio_semestre': "2025-03-01",
        ...         'fecha_fin_semestre': "2025-06-30",
        ...         'motivo': "Programación I - Laboratorio",
        ...         'cantidad_personas': 30
        ...     }
        ... ]
        >>> todas_reservas = generar_multiples_cargas_semestre(cargas)
    """
    todas_reservas = []
    
    for config in cargas_config:
        reservas = generar_reservas_semestre(**config)
        todas_reservas.extend(reservas)
    
    return todas_reservas
