# 📦 Paquete de Documentación: Asignación Masiva de Reservas

## 📄 Documentos Incluidos

### Para el Equipo de Frontend

1. **[FRONTEND_ASIGNACION_MASIVA.md](./FRONTEND_ASIGNACION_MASIVA.md)** ⭐ PRINCIPAL
   - Documentación técnica completa
   - Ejemplos de código React + Apollo Client
   - Ejemplos con Fetch API
   - Tipos TypeScript
   - Flujos de usuario recomendados
   - Manejo de errores
   - Casos de uso

2. **[plantilla_carga_horaria.csv](./plantilla_carga_horaria.csv)**
   - Plantilla CSV de ejemplo
   - Datos de muestra
   - Para importación masiva

3. **[INSTRUCCIONES_PLANTILLA.md](./INSTRUCCIONES_PLANTILLA.md)**
   - Instrucciones de uso de la plantilla
   - Descripción de columnas
   - Cómo obtener IDs

### Para el Equipo de Backend

4. **[asignacion_masiva_reservas.md](./asignacion_masiva_reservas.md)**
   - Documentación técnica backend
   - Guía de uso de la mutation
   - Ejemplos de queries
   - Troubleshooting

---

## 🚀 Quick Start para Frontend

### 1. Endpoint GraphQL
```
http://localhost:8000/graphql
```

### 2. Mutation Principal
```graphql
mutation {
  asignacionMasivaReservas(
    reservas: [...]
    autoAprobar: true
  ) {
    success
    message
    totalCreadas
    totalErrores
    errores
  }
}
```

### 3. Input Type
```typescript
interface ReservaInputType {
  usuarioId: string;
  espacioId: string;
  horaInicio: string;  // ISO 8601
  horaFin: string;     // ISO 8601
  motivo: string;
  cantidadPersonas: number;
}
```

### 4. Ejemplo Mínimo
```typescript
const reservas = [{
  usuarioId: "5",
  espacioId: "10",
  horaInicio: "2025-03-03T08:00:00-04:00",
  horaFin: "2025-03-03T10:00:00-04:00",
  motivo: "Programación I",
  cantidadPersonas: 30
}];

await asignacionMasivaReservas(reservas);
```

---

## 📋 Checklist de Implementación

### Backend ✅ COMPLETADO
- [x] Mutation GraphQL implementada
- [x] Validaciones de conflictos
- [x] Función helper para generar reservas
- [x] Documentación técnica
- [x] Ejemplos de uso

### Frontend 🔄 PENDIENTE
- [ ] Leer documentación `FRONTEND_ASIGNACION_MASIVA.md`
- [ ] Crear componente de formulario
- [ ] Implementar mutation GraphQL
- [ ] Agregar manejo de errores
- [ ] Implementar preview de reservas
- [ ] (Opcional) Importación desde Excel
- [ ] Probar con datos reales

---

## 🎯 Casos de Uso Principales

### Caso 1: Asignación Simple
**Escenario**: Un docente, una materia, dos días a la semana
**Resultado**: ~34 reservas (semestre completo)

### Caso 2: Asignación Múltiple
**Escenario**: 5 docentes, 5 materias diferentes
**Resultado**: ~85 reservas

### Caso 3: Importación Excel
**Escenario**: Carga horaria completa desde archivo
**Resultado**: 100+ reservas en segundos

---

## 🔧 Configuración Requerida

### Permisos
- Usuario debe tener permiso `aprobar_reserva`
- Roles válidos: Encargado, Administrador

### Estados de Reserva
- `autoAprobar: true` → Crea como "Confirmada"
- `autoAprobar: false` → Crea como "Pendiente"

---

## 📞 Soporte

### Dudas sobre Backend
- Revisar: `asignacion_masiva_reservas.md`
- Endpoint de prueba: `http://localhost:8000/graphql`

### Dudas sobre Frontend
- Revisar: `FRONTEND_ASIGNACION_MASIVA.md`
- Ejemplos de código incluidos

### Dudas sobre Plantilla CSV
- Revisar: `INSTRUCCIONES_PLANTILLA.md`
- Plantilla de ejemplo: `plantilla_carga_horaria.csv`

---

## 📊 Estructura de Respuesta

### Éxito Total
```json
{
  "success": true,
  "totalCreadas": 45,
  "totalErrores": 0
}
```

### Éxito Parcial
```json
{
  "success": true,
  "totalCreadas": 43,
  "totalErrores": 2,
  "errores": ["...", "..."]
}
```

### Fallo Total
```json
{
  "success": false,
  "totalCreadas": 0,
  "totalErrores": 45,
  "errores": ["...", "..."]
}
```

---

## 🎨 UI/UX Recomendado

### Flujo Sugerido
1. **Configurar semestre** (fechas inicio/fin)
2. **Agregar cargas horarias** (formulario o Excel)
3. **Preview** (mostrar cuántas reservas se crearán)
4. **Ejecutar** (llamar mutation)
5. **Resultado** (mostrar estadísticas y errores)

### Componentes Sugeridos
- `AsignacionMasivaForm` - Formulario principal
- `CargaHorariaItem` - Item individual de carga
- `PreviewReservas` - Vista previa antes de ejecutar
- `ResultadoAsignacion` - Modal con resultado

---

## ⚠️ Validaciones Automáticas del Backend

El backend valida automáticamente:
- ✓ Fechas válidas
- ✓ Anticipación mínima
- ✓ Horarios de funcionamiento
- ✓ Conflictos con otras reservas
- ✓ Bloqueos de espacios
- ✓ Capacidad del espacio

**No es necesario duplicar estas validaciones en frontend**, pero puedes agregar validaciones preventivas para mejor UX.

---

## 📈 Métricas Esperadas

- **Tiempo de ejecución**: < 5 segundos para 100 reservas
- **Tasa de éxito esperada**: > 95% (con datos correctos)
- **Casos de error comunes**: Conflictos de horario, espacios bloqueados

---

## 🔗 Enlaces Rápidos

- [Documentación Frontend](./FRONTEND_ASIGNACION_MASIVA.md)
- [Documentación Backend](./asignacion_masiva_reservas.md)
- [Plantilla CSV](./plantilla_carga_horaria.csv)
- [Instrucciones Plantilla](./INSTRUCCIONES_PLANTILLA.md)

---

**Versión**: 1.0  
**Fecha**: 2025-12-19  
**Estado**: ✅ Implementación Backend Completa | 🔄 Frontend Pendiente
