# Asignación Masiva de Reservas - Guía de Uso

## Descripción

El módulo de **Asignación Masiva de Reservas** permite a los encargados y administradores crear múltiples reservas en una sola operación. Esto es especialmente útil para asignar la carga horaria semestral a docentes al inicio del período académico.

## Componentes

### 1. Mutation GraphQL: `asignacionMasivaReservas`

Crea múltiples reservas validando conflictos automáticamente.

**Permisos requeridos**: `aprobar_reserva` (Encargado o Admin)

**Argumentos**:
- `reservas`: Lista de objetos `ReservaInputType` (requerido)
- `autoAprobar`: Boolean (opcional, default: `true`)
  - `true`: Crea las reservas con estado "Confirmada"
  - `false`: Crea las reservas con estado "Pendiente"

**Retorna**:
- `success`: Boolean - Si se creó al menos una reserva
- `message`: String - Mensaje descriptivo del resultado
- `reservasCreadas`: Lista de reservas creadas exitosamente
- `errores`: Lista de mensajes de error para reservas que fallaron
- `totalCreadas`: Número de reservas creadas
- `totalErrores`: Número de reservas que fallaron

### 2. Función Helper: `generar_reservas_semestre()`

Ubicación: `utils/generador_reservas_semestre.py`

Genera automáticamente un array de reservas para un semestre completo basado en un día de la semana específico.

**Parámetros**:
```python
generar_reservas_semestre(
    usuario_id=5,              # ID del docente
    espacio_id=10,             # ID del aula/espacio
    dia_semana=0,              # 0=Lunes, 1=Martes, ..., 6=Domingo
    hora_inicio_str="08:00:00",
    hora_fin_str="10:00:00",
    fecha_inicio_semestre="2025-03-01",
    fecha_fin_semestre="2025-06-30",
    motivo="Programación I - Clase Regular",
    cantidad_personas=30
)
```

**Retorna**: Lista de diccionarios con los datos de cada reserva

## Ejemplos de Uso

### Ejemplo 1: Asignación Simple (2 Reservas Manuales)

```graphql
mutation {
  asignacionMasivaReservas(
    autoAprobar: true
    reservas: [
      {
        usuarioId: 5
        espacioId: 10
        horaInicio: "2025-03-03T08:00:00-04:00"
        horaFin: "2025-03-03T10:00:00-04:00"
        motivo: "Programación I - Clase Regular"
        cantidadPersonas: 30
      },
      {
        usuarioId: 5
        espacioId: 10
        horaInicio: "2025-03-10T08:00:00-04:00"
        horaFin: "2025-03-10T10:00:00-04:00"
        motivo: "Programación I - Clase Regular"
        cantidadPersonas: 30
      }
    ]
  ) {
    success
    message
    totalCreadas
    totalErrores
    errores
    reservasCreadas {
      id
      codigo
      horaInicio
      horaFin
      estadoReserva {
        nombre
      }
    }
  }
}
```

### Ejemplo 2: Asignación de Semestre Completo (Usando Python)

**Paso 1**: Generar el array de reservas usando Python

```python
from utils.generador_reservas_semestre import generar_reservas_semestre

# Generar reservas para "Programación I" todos los lunes del semestre
reservas_lunes = generar_reservas_semestre(
    usuario_id=5,
    espacio_id=10,
    dia_semana=0,  # Lunes
    hora_inicio_str="08:00:00",
    hora_fin_str="10:00:00",
    fecha_inicio_semestre="2025-03-01",
    fecha_fin_semestre="2025-06-30",
    motivo="Programación I - Clase Regular",
    cantidad_personas=30
)

# Generar reservas para "Programación I - Laboratorio" todos los jueves
reservas_jueves = generar_reservas_semestre(
    usuario_id=5,
    espacio_id=15,  # Laboratorio
    dia_semana=3,   # Jueves
    hora_inicio_str="14:00:00",
    hora_fin_str="16:00:00",
    fecha_inicio_semestre="2025-03-01",
    fecha_fin_semestre="2025-06-30",
    motivo="Programación I - Laboratorio",
    cantidad_personas=30
)

# Combinar todas las reservas
todas_reservas = reservas_lunes + reservas_jueves

print(f"Total de reservas a crear: {len(todas_reservas)}")
```

**Paso 2**: Convertir a formato GraphQL y ejecutar la mutation

```python
import json

# Convertir a formato GraphQL (simplificado)
# En producción, usar una librería GraphQL client como gql o requests
```

### Ejemplo 3: Múltiples Docentes y Materias

```python
from utils.generador_reservas_semestre import generar_multiples_cargas_semestre

# Configurar múltiples cargas horarias
cargas_config = [
    # Docente 1 - Programación I
    {
        'usuario_id': 5,
        'espacio_id': 10,
        'dia_semana': 0,  # Lunes
        'hora_inicio_str': "08:00:00",
        'hora_fin_str': "10:00:00",
        'fecha_inicio_semestre': "2025-03-01",
        'fecha_fin_semestre': "2025-06-30",
        'motivo': "Programación I",
        'cantidad_personas': 30
    },
    # Docente 1 - Programación I (Jueves)
    {
        'usuario_id': 5,
        'espacio_id': 10,
        'dia_semana': 3,  # Jueves
        'hora_inicio_str': "08:00:00",
        'hora_fin_str': "10:00:00",
        'fecha_inicio_semestre': "2025-03-01",
        'fecha_fin_semestre': "2025-06-30",
        'motivo': "Programación I",
        'cantidad_personas': 30
    },
    # Docente 2 - Base de Datos
    {
        'usuario_id': 7,
        'espacio_id': 12,
        'dia_semana': 1,  # Martes
        'hora_inicio_str': "10:00:00",
        'hora_fin_str': "12:00:00",
        'fecha_inicio_semestre': "2025-03-01",
        'fecha_fin_semestre': "2025-06-30",
        'motivo': "Base de Datos I",
        'cantidad_personas': 25
    }
]

# Generar todas las reservas
todas_reservas = generar_multiples_cargas_semestre(cargas_config)
print(f"Total de reservas generadas: {len(todas_reservas)}")
```

## Validaciones Automáticas

La mutation valida automáticamente:

1. ✓ **Fechas válidas**: Hora inicio < hora fin, no en el pasado
2. ✓ **Anticipación mínima**: Respeta los días de anticipación del espacio
3. ✓ **Horario de funcionamiento**: Dentro del horario del espacio
4. ✓ **Horario del día**: Respeta los horarios específicos por día de la semana
5. ✓ **Conflictos con reservas**: No se solapa con otras reservas confirmadas/pendientes
6. ✓ **Conflictos con bloqueos**: No se solapa con bloqueos activos del espacio
7. ✓ **Capacidad**: No excede la capacidad del espacio
8. ✓ **Cantidad de personas**: Mayor a 0

## Manejo de Errores

La mutation tiene dos estrategias de manejo de errores:

### Estrategia Actual: "Crear lo que se pueda"

- Si una reserva falla, se registra el error y continúa con las siguientes
- Al final retorna:
  - Las reservas creadas exitosamente
  - Lista de errores con el número de reserva y descripción
  - Totales de creadas y errores

**Ventaja**: Maximiza las reservas creadas, útil cuando hay conflictos puntuales

### Ejemplo de Respuesta con Errores Parciales

```json
{
  "data": {
    "asignacionMasivaReservas": {
      "success": true,
      "message": "⚠ Asignación masiva parcial. 15 reservas creadas, 2 con errores.",
      "totalCreadas": 15,
      "totalErrores": 2,
      "errores": [
        "Reserva #5: El espacio ya está reservado o pendiente de aprobación en este horario (2025-03-31 08:00 - 10:00).",
        "Reserva #12: El espacio está bloqueado en el horario solicitado (2025-05-19 08:00 - 10:00)."
      ],
      "reservasCreadas": [...]
    }
  }
}
```

## Flujo de Trabajo Recomendado

### Para Encargados

1. **Preparar datos**: Crear un Excel/CSV con la carga horaria del semestre
   - Columnas: Docente ID, Espacio ID, Día Semana, Hora Inicio, Hora Fin, Materia, Cantidad Personas

2. **Generar reservas**: Usar `generar_reservas_semestre()` para cada fila del Excel

3. **Ejecutar mutation**: Llamar a `asignacionMasivaReservas` con todas las reservas

4. **Revisar resultados**: 
   - Si `totalErrores > 0`, revisar la lista de errores
   - Corregir conflictos (cambiar horario, espacio, etc.)
   - Volver a ejecutar solo las que fallaron

5. **Verificar en base de datos**: Consultar las reservas creadas

## Consultas Útiles

### Ver todas las reservas de un docente en un semestre

```graphql
query {
  allReservas(usuarioId: 5) {
    id
    codigo
    horaInicio
    horaFin
    motivo
    espacio {
      nombre
    }
    estadoReserva {
      nombre
    }
  }
}
```

### Ver reservas de un espacio específico

```graphql
query {
  allReservas(espacioId: 10) {
    id
    codigo
    horaInicio
    horaFin
    usuario {
      nombre
      apellido
    }
    motivo
  }
}
```

## Notas Importantes

- **Auto-aprobación**: Por defecto, las reservas se crean con estado "Confirmada" ya que es el encargado quien las asigna
- **Auditoría**: Cada reserva creada se registra en la tabla de auditoría con acción `ASIGNACION_MASIVA_RESERVA`
- **Timezone**: Todas las fechas se manejan en timezone `America/La_Paz`
- **Permisos**: Solo usuarios con permiso `aprobar_reserva` (Encargado/Admin) pueden usar esta mutation

## Troubleshooting

### Error: "El estado 'Confirmada' no está configurado"
**Solución**: Asegurarse de que existe un registro en la tabla `estado_reserva` con nombre "Confirmada"

### Error: "No tiene permiso para ejecutar esta acción"
**Solución**: Verificar que el usuario tenga el permiso `aprobar_reserva` asignado a su rol

### Error: "El espacio no está disponible en este horario para el día seleccionado"
**Solución**: Verificar que exista un registro en `horario_espacio` para ese día de la semana y horario

### Muchos errores de conflictos
**Solución**: 
1. Verificar que no haya reservas existentes en esos horarios
2. Verificar que no haya bloqueos activos en el espacio
3. Considerar usar diferentes espacios o horarios
