# Sistema de Optimización de Horarios Académicos

Sistema completo de optimización de horarios académicos utilizando **Algoritmos Genéticos** con inicialización heurística, lógica difusa y principios SOLID.

## Descripción

Este proyecto implementa un optimizador de horarios que utiliza técnicas de computación evolutiva para asignar clases a aulas y franjas horarias, minimizando conflictos y maximizando la calidad del horario resultante.

## Características Principales

### Arquitectura SOLID
- **Single Responsibility**: Cada clase tiene una responsabilidad única
- **Open/Closed**: Extensible sin modificar código existente
- **Liskov Substitution**: Jerarquía de clases bien definida
- **Interface Segregation**: Interfaces específicas y cohesivas
- **Dependency Inversion**: Dependencias mediante abstracciones

### Inicialización Heurística
- Algoritmo **Greedy** para generar población inicial de calidad
- Asignación inteligente respetando disponibilidad de profesores
- Evita conflictos desde la inicialización
- **Acelera la convergencia** vs. inicialización aleatoria

### Lógica Difusa
Evaluación de restricciones blandas con valores 0-1:
- **Minimizar huecos** entre clases del mismo profesor
- **Evitar clases tardías** (después de las 18:00)
- **Distribución equilibrada** de carga por día

### Operadores Genéticos Inteligentes
- **Selección por Torneo**: Alta presión selectiva
- **Crossover por Bloques**: Intercambio de días completos
- **Mutación Inteligente**: Detecta y corrige conflictos
- **Elitismo**: Preserva mejores soluciones

## Arquitectura del Sistema

```
Horario/
├── models.py              # Modelos de datos (Materia, Profesor, Aula, Clase, Asignacion)
├── horario.py             # Clase Horario (individuo) con evaluación de fitness
├── algoritmo_genetico.py  # Controlador del AG con operadores genéticos
├── utils.py               # Funciones utilitarias
├── main.py                # Script principal de ejecución
└── README.md              # Esta documentación
```

### Clases Principales

#### `Materia`
```python
@dataclass
class Materia:
    id: str
    nombre: str
```

#### `Profesor`
```python
@dataclass
class Profesor:
    id: str
    nombre: str
    disponibilidad_horaria: Dict[str, List[int]]
```

#### `Aula`
```python
@dataclass
class Aula:
    id: str
    capacidad: int
    tipo: str
```

#### `Clase`
```python
@dataclass
class Clase:
    materia: Materia
    profesor: Profesor
    duracion: int
```

#### `Asignacion`
```python
@dataclass
class Asignacion:
    clase: Clase
    aula: Aula
    dia: str
    hora_inicio: int
```

#### `Horario` (Individuo)
- Inicialización heurística Greedy
- Evaluación de restricciones duras (conflictos)
- Evaluación de restricciones blandas (lógica difusa)
- Cálculo de fitness

#### `AlgoritmoGenetico` (Controlador)
- Gestión de población
- Selección por torneo
- Crossover inteligente
- Mutación con detección de conflictos
- Elitismo

## Instalación y Uso

### Requisitos
- Python 3.8+
- No requiere dependencias externas (solo biblioteca estándar)

### Ejecución

```bash
cd Horario
python main.py
```

### Salida Esperada

El programa mostrará:
1. **Configuración** del algoritmo genético
2. **Progreso** por generación (mejor, promedio, peor fitness)
3. **Comparativa** inicial vs final
4. **Estadísticas** del mejor horario
5. **Visualización** del horario en formato tabla
6. **Demostración** heurística vs aleatoria

## Restricciones

### Restricciones Duras (Penalización Alta)
- Sin solapamiento de aulas
- Sin solapamiento de profesores
- Respetar disponibilidad de profesores

### Restricciones Blandas (Lógica Difusa 0-1)
- Minimizar huecos entre clases
- Evitar clases muy tarde
- Distribución equilibrada por día

## Parámetros Configurables

| Parámetro | Valor por Defecto | Descripción |
|-----------|-------------------|-------------|
| `population_size` | 100 | Tamaño de la población |
| `mutation_rate` | 0.2 | Probabilidad de mutación |
| `crossover_rate` | 0.8 | Probabilidad de cruce |
| `elitism_rate` | 0.1 | Porcentaje de élite (10%) |
| `tournament_size` | 5 | Tamaño del torneo |
| `max_generations` | 500 | Generaciones máximas |
| `target_fitness` | 0.95 | Fitness objetivo |

## Función de Fitness

```
fitness = calidad_blanda - penalizaciones_duras

donde:
  calidad_blanda = 0.4 * factor_huecos + 
                   0.3 * factor_horario + 
                   0.3 * factor_distribucion
  
  penalizaciones_duras = número de violaciones de restricciones duras
```

**Objetivo**: Maximizar fitness (ideal = 1.0)

## Operadores Genéticos

### 1. Inicialización Heurística
```python
def inicializacion_heuristica(self):
    # Para cada clase:
    #   1. Buscar primera franja disponible del profesor
    #   2. Verificar ausencia de conflictos
    #   3. Asignar a primera aula disponible
```

### 2. Selección por Torneo
```python
def tournament_selection(self):
    # Seleccionar 5 individuos aleatorios
    # Retornar el de mejor fitness
```

### 3. Crossover por Bloques
```python
def crossover(parent1, parent2):
    # Para cada día:
    #   Tomar asignaciones del padre1 o padre2 (50% cada uno)
    # Completar clases faltantes
```

### 4. Mutación Inteligente
```python
def mutate(individual):
    # Si hay conflictos:
    #   Mover asignación conflictiva a nueva posición sin conflictos
    # Si no:
    #   Mutación aleatoria
```

## Ejemplo de Uso Programático

```python
from algoritmo_genetico import AlgoritmoGenetico
from utils import generar_datos_prueba

# Generar datos
clases, aulas = generar_datos_prueba()

# Crear optimizador
ag = AlgoritmoGenetico(
    clases=clases,
    aulas=aulas,
    population_size=100,
    mutation_rate=0.2
)

# Optimizar
mejor_horario = ag.solve(max_generations=500)

# Obtener estadísticas
stats = ag.get_fitness_statistics()
print(f"Mejora: {stats['mejora_mejor']:.4f}")
```

## Principios SOLID Aplicados

### Single Responsibility Principle (SRP)
- `Materia`, `Profesor`, `Aula`: Solo datos
- `Horario`: Gestión de asignaciones y fitness
- `AlgoritmoGenetico`: Control de evolución

### Open/Closed Principle (OCP)
- Fácil agregar nuevas restricciones sin modificar código existente
- Nuevos operadores genéticos mediante herencia

### Liskov Substitution Principle (LSP)
- Dataclasses intercambiables donde sea apropiado

### Interface Segregation Principle (ISP)
- Interfaces específicas para cada componente

### Dependency Inversion Principle (DIP)
- `AlgoritmoGenetico` depende de abstracciones (`Horario`)

## Resultados Esperados

### Comparativa Heurística vs Aleatoria

```
Fitness promedio (Heurística): 0.7500
Fitness promedio (Aleatoria):  0.4200
Ventaja de heurística: +0.3300 (+78.57%)
```

### Evolución Típica

```
Gen    0 | Mejor:  0.7500 | Promedio:  0.7200 | Peor:  0.6800
Gen   50 | Mejor:  0.8500 | Promedio:  0.8100 | Peor:  0.7500
Gen  100 | Mejor:  0.9200 | Promedio:  0.8800 | Peor:  0.8200
Gen  150 | Mejor:  0.9500 | Promedio:  0.9100 | Peor:  0.8700
```

## Personalización

### Agregar Nuevas Restricciones

```python
# En horario.py
def _evaluar_restricciones_blandas(self):
    # ... código existente ...
    
    # Nueva restricción: preferir aulas grandes
    factor_capacidad = self._calcular_factor_capacidad()
    
    calidad = (0.3 * factor_huecos + 
              0.3 * factor_horario + 
              0.2 * factor_distribucion +
              0.2 * factor_capacidad)
```

### Modificar Datos de Prueba

```python
# En utils.py - generar_datos_prueba()
materias.append(Materia("NEW101", "Nueva Materia"))
profesores.append(Profesor("P005", "Nuevo Profesor", {...}))
```

## Documentación del Código

Todo el código incluye:
- ✅ **Type Hints** completos
- ✅ **Docstrings** detallados en español
- ✅ **Comentarios** explicativos
- ✅ **Nombres descriptivos**

## Extensiones Sugeridas

1. Interfaz Gráfica: Visualización interactiva con Tkinter
2. Más Restricciones: Preferencias de estudiantes, capacidad de aulas
3. Algoritmos Híbridos: Combinar GA con búsqueda local
4. Análisis Estadístico: Múltiples ejecuciones y análisis de convergencia
5. Exportación: Formatos PDF, Excel, iCal

## Referencias

- Goldberg, D. E. (1989). *Genetic Algorithms in Search, Optimization, and Machine Learning*
- Martin, R. C. (2000). *Design Principles and Design Patterns*
- Burke, E. K., et al. (2007). *A Survey of Search Methodologies and Automated System Development for Examination Timetabling*

## Autores

Christopher Granadillo
- GitHub: [Cyberclyzzer] (https://github.com/Cyberclyzzer)

Irisbel 
- GitHub: [irisruip] (https://github.com/irisruip)

Jessica Betancourt
- GitHub: [jabetancourtubac] (https://github.com/jabetancourtubac)

Manuel Hernández
- GitHub: [Manu140103] (https://github.com/Manu140103)

Nicolas Millan
- GitHub: [nlas22] (https://github.com/nlas22)

Jesus Silva
- GitHub: [Politi23] (https://github.com/Politi23)



## Licencia

Este proyecto es de código abierto y está disponible para uso educativo.

---

Desarrollado con tecnología y Algoritmos Genéticos
