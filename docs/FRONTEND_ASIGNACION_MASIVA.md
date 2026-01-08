# Documentación Frontend: Módulo de Asignación Masiva de Reservas

## 📋 Índice
1. [Resumen Ejecutivo](#resumen-ejecutivo)
2. [Endpoint GraphQL](#endpoint-graphql)
3. [Tipos de Datos](#tipos-de-datos)
4. [Ejemplos de Implementación](#ejemplos-de-implementación)
5. [Flujo de Usuario Recomendado](#flujo-de-usuario-recomendado)
6. [Manejo de Errores](#manejo-de-errores)
7. [Validaciones del Backend](#validaciones-del-backend)
8. [Casos de Uso](#casos-de-uso)

---

## Resumen Ejecutivo

### ¿Qué es?
Un módulo que permite a los **Encargados** y **Administradores** crear múltiples reservas en una sola operación, ideal para asignar la carga horaria semestral a docentes.

### ¿Para quién?
- **Rol**: Encargado, Administrador
- **Permiso requerido**: `aprobar_reserva`

### ¿Qué resuelve?
Elimina la necesidad de crear reservas una por una al inicio del semestre. Un encargado puede asignar 30+ reservas de un semestre completo en segundos.

---

## Endpoint GraphQL

### URL Base
```
http://localhost:8000/graphql
```

### Mutation Principal

```graphql
mutation AsignacionMasivaReservas(
  $reservas: [ReservaInputType!]!
  $autoAprobar: Boolean
) {
  asignacionMasivaReservas(
    reservas: $reservas
    autoAprobar: $autoAprobar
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
      motivo
      cantidadPersonas
      usuario {
        id
        nombre
        apellido
      }
      espacio {
        id
        nombre
        codigo
      }
      estadoReserva {
        id
        nombre
      }
    }
  }
}
```

---

## Tipos de Datos

### Input: `ReservaInputType`

```typescript
interface ReservaInputType {
  usuarioId: string;           // ID del docente (requerido)
  espacioId: string;           // ID del aula/espacio (requerido)
  horaInicio: string;          // ISO 8601 DateTime (requerido)
  horaFin: string;             // ISO 8601 DateTime (requerido)
  motivo: string;              // Descripción/materia (requerido)
  cantidadPersonas: number;    // Número de estudiantes (requerido)
}
```

**Ejemplo de objeto**:
```typescript
{
  usuarioId: "5",
  espacioId: "10",
  horaInicio: "2025-03-03T08:00:00-04:00",
  horaFin: "2025-03-03T10:00:00-04:00",
  motivo: "Programación I - Clase Regular",
  cantidadPersonas: 30
}
```

### Output: `AsignacionMasivaReservasResponse`

```typescript
interface AsignacionMasivaReservasResponse {
  success: boolean;              // true si se creó al menos una reserva
  message: string;               // Mensaje descriptivo del resultado
  totalCreadas: number;          // Número de reservas creadas exitosamente
  totalErrores: number;          // Número de reservas que fallaron
  errores: string[];             // Lista de mensajes de error
  reservasCreadas: Reserva[];    // Array de reservas creadas
}

interface Reserva {
  id: string;
  codigo: string;
  horaInicio: string;
  horaFin: string;
  motivo: string;
  cantidadPersonas: number;
  usuario: {
    id: string;
    nombre: string;
    apellido: string;
  };
  espacio: {
    id: string;
    nombre: string;
    codigo: string;
  };
  estadoReserva: {
    id: string;
    nombre: string;  // "Confirmada" o "Pendiente"
  };
}
```

---

## Ejemplos de Implementación

### Ejemplo 1: React + Apollo Client

#### 1.1 Definir la Mutation

```typescript
// mutations/asignacionMasiva.ts
import { gql } from '@apollo/client';

export const ASIGNACION_MASIVA_RESERVAS = gql`
  mutation AsignacionMasivaReservas(
    $reservas: [ReservaInputType!]!
    $autoAprobar: Boolean
  ) {
    asignacionMasivaReservas(
      reservas: $reservas
      autoAprobar: $autoAprobar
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
        motivo
        usuario {
          nombre
          apellido
        }
        espacio {
          nombre
        }
        estadoReserva {
          nombre
        }
      }
    }
  }
`;
```

#### 1.2 Hook Personalizado

```typescript
// hooks/useAsignacionMasiva.ts
import { useMutation } from '@apollo/client';
import { ASIGNACION_MASIVA_RESERVAS } from '../mutations/asignacionMasiva';

interface ReservaInput {
  usuarioId: string;
  espacioId: string;
  horaInicio: string;
  horaFin: string;
  motivo: string;
  cantidadPersonas: number;
}

export const useAsignacionMasiva = () => {
  const [asignarReservas, { loading, error, data }] = useMutation(
    ASIGNACION_MASIVA_RESERVAS
  );

  const ejecutarAsignacion = async (
    reservas: ReservaInput[],
    autoAprobar: boolean = true
  ) => {
    try {
      const result = await asignarReservas({
        variables: {
          reservas,
          autoAprobar
        }
      });
      return result.data.asignacionMasivaReservas;
    } catch (err) {
      console.error('Error en asignación masiva:', err);
      throw err;
    }
  };

  return {
    ejecutarAsignacion,
    loading,
    error,
    resultado: data?.asignacionMasivaReservas
  };
};
```

#### 1.3 Componente de UI

```typescript
// components/AsignacionMasivaForm.tsx
import React, { useState } from 'react';
import { useAsignacionMasiva } from '../hooks/useAsignacionMasiva';

interface CargaHoraria {
  docenteId: string;
  espacioId: string;
  diaSemana: number;
  horaInicio: string;
  horaFin: string;
  materia: string;
  cantidadPersonas: number;
}

export const AsignacionMasivaForm: React.FC = () => {
  const [cargas, setCargas] = useState<CargaHoraria[]>([]);
  const [fechaInicio, setFechaInicio] = useState('2025-03-01');
  const [fechaFin, setFechaFin] = useState('2025-06-30');
  const { ejecutarAsignacion, loading, resultado } = useAsignacionMasiva();

  const generarReservasSemestre = (carga: CargaHoraria) => {
    const reservas = [];
    const inicio = new Date(fechaInicio);
    const fin = new Date(fechaFin);
    
    let fechaActual = new Date(inicio);
    
    while (fechaActual <= fin) {
      if (fechaActual.getDay() === carga.diaSemana) {
        const fechaStr = fechaActual.toISOString().split('T')[0];
        reservas.push({
          usuarioId: carga.docenteId,
          espacioId: carga.espacioId,
          horaInicio: `${fechaStr}T${carga.horaInicio}:00-04:00`,
          horaFin: `${fechaStr}T${carga.horaFin}:00-04:00`,
          motivo: carga.materia,
          cantidadPersonas: carga.cantidadPersonas
        });
      }
      fechaActual.setDate(fechaActual.getDate() + 1);
    }
    
    return reservas;
  };

  const handleSubmit = async () => {
    // Generar todas las reservas de todas las cargas
    const todasReservas = cargas.flatMap(carga => 
      generarReservasSemestre(carga)
    );
    
    console.log(`Generando ${todasReservas.length} reservas...`);
    
    try {
      const resultado = await ejecutarAsignacion(todasReservas, true);
      
      if (resultado.success) {
        alert(`✓ ${resultado.message}\n\nCreadas: ${resultado.totalCreadas}\nErrores: ${resultado.totalErrores}`);
        
        if (resultado.errores.length > 0) {
          console.error('Errores:', resultado.errores);
        }
      }
    } catch (error) {
      alert('Error al ejecutar la asignación masiva');
    }
  };

  return (
    <div className="asignacion-masiva-container">
      <h2>Asignación Masiva de Carga Horaria</h2>
      
      {/* Formulario para agregar cargas */}
      {/* ... */}
      
      <button 
        onClick={handleSubmit} 
        disabled={loading || cargas.length === 0}
      >
        {loading ? 'Procesando...' : `Crear ${cargas.length} Cargas Horarias`}
      </button>
      
      {/* Mostrar resultados */}
      {resultado && (
        <div className="resultado">
          <h3>{resultado.message}</h3>
          <p>Reservas creadas: {resultado.totalCreadas}</p>
          <p>Errores: {resultado.totalErrores}</p>
          
          {resultado.errores.length > 0 && (
            <div className="errores">
              <h4>Errores encontrados:</h4>
              <ul>
                {resultado.errores.map((error, idx) => (
                  <li key={idx}>{error}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
```

### Ejemplo 2: Fetch API (Vanilla JS)

```javascript
// api/asignacionMasiva.js

async function asignacionMasivaReservas(reservas, autoAprobar = true) {
  const query = `
    mutation AsignacionMasivaReservas(
      $reservas: [ReservaInputType!]!
      $autoAprobar: Boolean
    ) {
      asignacionMasivaReservas(
        reservas: $reservas
        autoAprobar: $autoAprobar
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
        }
      }
    }
  `;

  const response = await fetch('http://localhost:8000/graphql', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${localStorage.getItem('token')}`
    },
    body: JSON.stringify({
      query,
      variables: {
        reservas,
        autoAprobar
      }
    })
  });

  const result = await response.json();
  
  if (result.errors) {
    throw new Error(result.errors[0].message);
  }
  
  return result.data.asignacionMasivaReservas;
}

// Uso
const reservas = [
  {
    usuarioId: "5",
    espacioId: "10",
    horaInicio: "2025-03-03T08:00:00-04:00",
    horaFin: "2025-03-03T10:00:00-04:00",
    motivo: "Programación I",
    cantidadPersonas: 30
  }
];

asignacionMasivaReservas(reservas)
  .then(resultado => {
    console.log('Resultado:', resultado);
    alert(`${resultado.message}\nCreadas: ${resultado.totalCreadas}`);
  })
  .catch(error => {
    console.error('Error:', error);
  });
```

---

## Flujo de Usuario Recomendado

### Opción 1: Formulario Paso a Paso

```
┌─────────────────────────────────────────┐
│  Paso 1: Configuración del Semestre    │
│  - Fecha inicio: [2025-03-01]          │
│  - Fecha fin: [2025-06-30]             │
│  [Siguiente]                            │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Paso 2: Agregar Cargas Horarias       │
│  ┌───────────────────────────────────┐ │
│  │ Docente: [Seleccionar ▼]         │ │
│  │ Espacio: [Seleccionar ▼]         │ │
│  │ Día: [Lunes ▼]                   │ │
│  │ Hora inicio: [08:00]             │ │
│  │ Hora fin: [10:00]                │ │
│  │ Materia: [Programación I]        │ │
│  │ Estudiantes: [30]                │ │
│  │ [+ Agregar Carga]                │ │
│  └───────────────────────────────────┘ │
│                                         │
│  Cargas agregadas: 3                   │
│  [Ver Preview] [Ejecutar Asignación]   │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Paso 3: Preview                        │
│  Se crearán 45 reservas:               │
│  - Programación I: 17 reservas         │
│  - Base de Datos: 17 reservas          │
│  - Redes: 11 reservas                  │
│                                         │
│  [Cancelar] [Confirmar]                │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Paso 4: Resultado                      │
│  ✓ Asignación completada               │
│  43 reservas creadas                   │
│  2 errores encontrados                 │
│                                         │
│  Errores:                              │
│  - Reserva #15: Conflicto en horario   │
│  - Reserva #28: Espacio bloqueado      │
│                                         │
│  [Ver Reservas] [Nueva Asignación]     │
└─────────────────────────────────────────┘
```

### Opción 2: Importación desde Excel/CSV

```
┌─────────────────────────────────────────┐
│  Importar Carga Horaria                │
│                                         │
│  1. Descargar plantilla Excel          │
│     [📥 Descargar Plantilla]           │
│                                         │
│  2. Subir archivo completado           │
│     [📤 Subir Excel/CSV]               │
│                                         │
│  3. Preview y confirmación             │
│     [Vista previa de 45 reservas]      │
│     [Ejecutar Asignación]              │
└─────────────────────────────────────────┘
```

**Formato de Excel/CSV**:
```csv
docente_id,espacio_id,dia_semana,hora_inicio,hora_fin,materia,cantidad_personas
5,10,0,08:00,10:00,Programación I,30
5,10,3,08:00,10:00,Programación I,30
7,12,1,10:00,12:00,Base de Datos,25
```

---

## Manejo de Errores

### Tipos de Respuesta

#### ✅ Éxito Total
```json
{
  "success": true,
  "message": "✓ Asignación masiva completada exitosamente. 45 reservas creadas.",
  "totalCreadas": 45,
  "totalErrores": 0,
  "errores": []
}
```

**UI Recomendada**: 
- Toast/Snackbar verde con mensaje de éxito
- Mostrar número de reservas creadas
- Botón para ver las reservas creadas

#### ⚠️ Éxito Parcial
```json
{
  "success": true,
  "message": "⚠ Asignación masiva parcial. 43 reservas creadas, 2 con errores.",
  "totalCreadas": 43,
  "totalErrores": 2,
  "errores": [
    "Reserva #15: El espacio ya está reservado en este horario (2025-04-14 08:00 - 10:00).",
    "Reserva #28: El espacio está bloqueado en el horario solicitado (2025-05-26 08:00 - 10:00)."
  ]
}
```

**UI Recomendada**:
- Modal/Dialog con resumen
- Lista de errores expandible
- Opción para corregir y reintentar solo las que fallaron
- Botón para ver las reservas creadas exitosamente

#### ❌ Fallo Total
```json
{
  "success": false,
  "message": "✗ No se pudo crear ninguna reserva. 45 errores encontrados.",
  "totalCreadas": 0,
  "totalErrores": 45,
  "errores": [
    "Reserva #1: El espacio ID 999 no existe o no está activo.",
    "Reserva #2: El espacio ID 999 no existe o no está activo.",
    ...
  ]
}
```

**UI Recomendada**:
- Alert/Modal rojo con mensaje de error
- Mostrar primeros 5 errores
- Botón "Ver todos los errores"
- Sugerencia de revisar los datos

### Ejemplo de Componente de Resultado

```typescript
// components/ResultadoAsignacion.tsx
interface Props {
  resultado: AsignacionMasivaReservasResponse;
  onClose: () => void;
}

export const ResultadoAsignacion: React.FC<Props> = ({ resultado, onClose }) => {
  const [mostrarTodosErrores, setMostrarTodosErrores] = useState(false);
  
  const getTipo = () => {
    if (resultado.totalErrores === 0) return 'exito';
    if (resultado.totalCreadas > 0) return 'parcial';
    return 'fallo';
  };
  
  const tipo = getTipo();
  
  return (
    <div className={`resultado-modal ${tipo}`}>
      <h2>{resultado.message}</h2>
      
      <div className="stats">
        <div className="stat success">
          <span className="label">Creadas:</span>
          <span className="value">{resultado.totalCreadas}</span>
        </div>
        <div className="stat error">
          <span className="label">Errores:</span>
          <span className="value">{resultado.totalErrores}</span>
        </div>
      </div>
      
      {resultado.errores.length > 0 && (
        <div className="errores-section">
          <h3>Errores Encontrados</h3>
          <ul>
            {(mostrarTodosErrores 
              ? resultado.errores 
              : resultado.errores.slice(0, 5)
            ).map((error, idx) => (
              <li key={idx}>{error}</li>
            ))}
          </ul>
          
          {resultado.errores.length > 5 && (
            <button onClick={() => setMostrarTodosErrores(!mostrarTodosErrores)}>
              {mostrarTodosErrores 
                ? 'Mostrar menos' 
                : `Ver ${resultado.errores.length - 5} errores más`}
            </button>
          )}
        </div>
      )}
      
      <div className="actions">
        {resultado.totalCreadas > 0 && (
          <button onClick={() => window.location.href = '/reservas'}>
            Ver Reservas Creadas
          </button>
        )}
        <button onClick={onClose}>Cerrar</button>
      </div>
    </div>
  );
};
```

---

## Validaciones del Backend

El backend valida automáticamente cada reserva. **No es necesario validar en el frontend**, pero puedes mostrar advertencias preventivas.

### Lista de Validaciones

| Validación | Mensaje de Error | Sugerencia Frontend |
|------------|------------------|---------------------|
| Hora inicio ≥ hora fin | "La hora de inicio debe ser anterior a la hora de fin" | Validar en formulario |
| Fecha en el pasado | "No se puede reservar en una fecha/hora pasada" | Deshabilitar fechas pasadas |
| Anticipación mínima | "La reserva debe hacerse con al menos X día(s) de anticipación" | Mostrar días mínimos requeridos |
| Fuera de horario | "El horario está fuera del horario de funcionamiento del espacio" | Mostrar horario del espacio |
| Día no disponible | "El espacio no está disponible en este horario para el día seleccionado" | Mostrar días disponibles |
| Conflicto con reserva | "El espacio ya está reservado en este horario" | Mostrar calendario de disponibilidad |
| Espacio bloqueado | "El espacio está bloqueado en el horario solicitado" | Mostrar bloqueos activos |
| Excede capacidad | "La cantidad de personas excede la capacidad del espacio" | Mostrar capacidad máxima |

---

## Casos de Uso

### Caso 1: Asignación Simple (Un Docente, Una Materia)

**Escenario**: Asignar "Programación I" todos los lunes y jueves de 8:00-10:00 en Aula 101

**Datos**:
- Docente ID: 5
- Espacio ID: 10
- Días: Lunes (0) y Jueves (3)
- Horario: 08:00 - 10:00
- Semestre: 01/03/2025 - 30/06/2025

**Código**:
```typescript
const reservasLunes = generarReservasDia(5, 10, 0, "08:00", "10:00", "Programación I", 30);
const reservasJueves = generarReservasDia(5, 10, 3, "08:00", "10:00", "Programación I", 30);
const todasReservas = [...reservasLunes, ...reservasJueves];

await ejecutarAsignacion(todasReservas);
// Resultado: ~34 reservas (17 lunes + 17 jueves)
```

### Caso 2: Múltiples Docentes y Materias

**Escenario**: Asignar carga horaria completa del semestre para 5 docentes

**Datos**:
```typescript
const cargas = [
  { docenteId: "5", espacioId: "10", dia: 0, inicio: "08:00", fin: "10:00", materia: "Programación I" },
  { docenteId: "5", espacioId: "10", dia: 3, inicio: "08:00", fin: "10:00", materia: "Programación I" },
  { docenteId: "7", espacioId: "12", dia: 1, inicio: "10:00", fin: "12:00", materia: "Base de Datos" },
  { docenteId: "7", espacioId: "12", dia: 4, inicio: "10:00", fin: "12:00", materia: "Base de Datos" },
  { docenteId: "9", espacioId: "15", dia: 2, inicio: "14:00", fin: "16:00", materia: "Redes" },
];

const todasReservas = cargas.flatMap(carga => 
  generarReservasDia(
    carga.docenteId,
    carga.espacioId,
    carga.dia,
    carga.inicio,
    carga.fin,
    carga.materia,
    30
  )
);

await ejecutarAsignacion(todasReservas);
// Resultado: ~85 reservas
```

### Caso 3: Importación desde Excel

**Escenario**: El encargado tiene un Excel con toda la carga horaria

**Flujo**:
1. Usuario descarga plantilla Excel
2. Completa datos en Excel
3. Sube archivo
4. Frontend parsea Excel y genera array de reservas
5. Ejecuta mutation

**Código (usando SheetJS)**:
```typescript
import * as XLSX from 'xlsx';

function parseExcelToReservas(file: File, fechaInicio: string, fechaFin: string) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    
    reader.onload = (e) => {
      const data = new Uint8Array(e.target.result);
      const workbook = XLSX.read(data, { type: 'array' });
      const sheet = workbook.Sheets[workbook.SheetNames[0]];
      const rows = XLSX.utils.sheet_to_json(sheet);
      
      const todasReservas = rows.flatMap(row => 
        generarReservasDia(
          row.docente_id,
          row.espacio_id,
          row.dia_semana,
          row.hora_inicio,
          row.hora_fin,
          row.materia,
          row.cantidad_personas,
          fechaInicio,
          fechaFin
        )
      );
      
      resolve(todasReservas);
    };
    
    reader.onerror = reject;
    reader.readAsArrayBuffer(file);
  });
}

// Uso
const reservas = await parseExcelToReservas(file, "2025-03-01", "2025-06-30");
await ejecutarAsignacion(reservas);
```

---

## Queries Complementarias

### Obtener Docentes

```graphql
query {
  allUsuarios(rolNombre: "docente") {
    id
    nombre
    apellido
    email
  }
}
```

### Obtener Espacios Disponibles

```graphql
query {
  allEspacios(activo: true) {
    id
    nombre
    codigo
    capacidad
    horarioInicio
    horarioFin
    edificio {
      nombre
    }
  }
}
```

### Verificar Disponibilidad de un Espacio

```graphql
query {
  allReservas(
    espacioId: "10"
    estadoId: "1"  # Confirmada
  ) {
    horaInicio
    horaFin
    usuario {
      nombre
    }
  }
}
```

---

## Checklist de Implementación Frontend

- [ ] Crear componente de formulario de asignación masiva
- [ ] Implementar función para generar reservas por día de semana
- [ ] Integrar mutation GraphQL
- [ ] Implementar manejo de errores con UI clara
- [ ] Agregar preview antes de ejecutar
- [ ] Mostrar loading state durante ejecución
- [ ] Implementar componente de resultado con estadísticas
- [ ] Agregar validaciones preventivas en formulario
- [ ] (Opcional) Implementar importación desde Excel
- [ ] (Opcional) Agregar calendario de preview
- [ ] Probar con datos reales
- [ ] Documentar componentes

---

## Soporte y Contacto

Para dudas sobre la implementación backend, contactar al equipo de backend.

**Endpoint de prueba**: `http://localhost:8000/graphql`

**Documentación completa backend**: Ver archivo `docs/asignacion_masiva_reservas.md`
