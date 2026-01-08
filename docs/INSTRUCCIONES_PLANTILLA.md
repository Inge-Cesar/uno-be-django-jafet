# Instrucciones: Plantilla de Carga Horaria

## Descripción de Columnas

| Columna | Descripción | Ejemplo | Obligatorio |
|---------|-------------|---------|-------------|
| `docente_id` | ID del docente en el sistema | 5 | Sí |
| `espacio_id` | ID del aula/espacio | 10 | Sí |
| `dia_semana` | Día de la semana (0=Lunes, 6=Domingo) | 0 | Sí |
| `hora_inicio` | Hora de inicio (HH:MM) | 08:00 | Sí |
| `hora_fin` | Hora de fin (HH:MM) | 10:00 | Sí |
| `materia` | Nombre de la materia | Programación I | Sí |
| `cantidad_personas` | Número de estudiantes | 30 | Sí |

## Días de la Semana

- `0` = Lunes
- `1` = Martes
- `2` = Miércoles
- `3` = Jueves
- `4` = Viernes
- `5` = Sábado
- `6` = Domingo

## Ejemplo de Uso

Para asignar "Programación I" los lunes y jueves de 8:00 a 10:00 en el Aula 101:

```csv
docente_id,espacio_id,dia_semana,hora_inicio,hora_fin,materia,cantidad_personas
5,10,0,08:00,10:00,Programación I,30
5,10,3,08:00,10:00,Programación I,30
```

Esto generará automáticamente todas las reservas para cada lunes y jueves del semestre.

## Notas Importantes

1. **IDs válidos**: Asegúrate de que los IDs de docente y espacio existan en el sistema
2. **Formato de hora**: Usar formato 24 horas (HH:MM)
3. **Sin encabezados duplicados**: La primera fila debe ser el encabezado
4. **Codificación**: Guardar el archivo en UTF-8
5. **Extensión**: Puede ser .csv o .xlsx

## Cómo Obtener IDs

### Docentes
Consultar en GraphQL:
```graphql
query {
  allUsuarios(rolNombre: "docente") {
    id
    nombre
    apellido
  }
}
```

### Espacios
Consultar en GraphQL:
```graphql
query {
  allEspacios(activo: true) {
    id
    nombre
    codigo
  }
}
```
