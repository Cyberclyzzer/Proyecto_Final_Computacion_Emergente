# Sistema de Resolución de Sudoku mediante Algoritmos Genéticos

Sistema completo en Python para resolver Sudokus de 9x9 utilizando Algoritmos Genéticos con una representación optimizada basada en bloques 3x3.

## Descripción

Este proyecto implementa un solver de Sudoku que utiliza técnicas de computación evolutiva para encontrar soluciones válidas. La característica principal es una **representación basada en bloques** que garantiza que cada bloque 3x3 siempre contenga los números del 1 al 9 sin repetir, reduciendo significativamente el espacio de búsqueda.

## Características Principales

- **Representación Optimizada**: Cada individuo mantiene bloques 3x3 válidos desde la inicialización
- **Función de Fitness Eficiente**: Solo cuenta colisiones en filas y columnas (bloques garantizados)
- **Operadores Genéticos Especializados**:
  - Selección por Torneo (Tournament Selection)
  - Cruce de Bloques Completos (Block Crossover)
  - Mutación Intra-Bloque (Swap Mutation)
  - Elitismo (5% de preservación)
- **Código Limpio**: POO, Type Hints, Docstrings en español
- **Optimización con NumPy**: Operaciones matriciales eficientes
- **Interfaz Visual**: Salida formateada y progreso en tiempo real

## Arquitectura

### Clase `SudokuIndividual`
Representa una solución candidata con:
- Grid 9x9 con bloques 3x3 válidos
- Máscara de celdas fijas
- Cálculo de fitness (colisiones en filas/columnas)

### Clase `SudokuSolver`
Implementa el algoritmo genético con:
- Inicialización de población
- Selección por torneo
- Cruce de bloques completos
- Mutación intra-bloque
- Preservación de élite
- Loop de evolución

## Instalación

### Requisitos
- Python 3.8+
- NumPy

### Instalación de dependencias

```bash
pip install numpy
```

## Uso

### Ejecución básica

```bash
python main.py
```

### Uso programático

```python
import numpy as np
from sudoku_genetic_solver import SudokuSolver, format_sudoku

# Definir el problema (0 = celda vacía)
sudoku = np.array([
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    # ... resto del sudoku
])

# Crear el solver
solver = SudokuSolver(
    problem=sudoku,
    population_size=1000,
    mutation_rate=0.3,
    crossover_rate=0.9
)

# Resolver
solution = solver.solve(max_generations=10000)

# Mostrar resultado
print(format_sudoku(solution.grid))
```

## Parámetros Configurables

| Parámetro | Descripción | Valor por Defecto | Rango Recomendado |
|-----------|-------------|-------------------|-------------------|
| `population_size` | Tamaño de la población | 1000 | 500-2000 |
| `mutation_rate` | Probabilidad de mutación | 0.3 | 0.1-0.5 |
| `crossover_rate` | Probabilidad de cruce | 0.9 | 0.7-0.95 |
| `elitism_rate` | Porcentaje de élite | 0.05 | 0.02-0.1 |
| `tournament_size` | Tamaño del torneo | 5 | 3-7 |
| `max_generations` | Generaciones máximas | 10000 | 5000-50000 |

## Ejemplo de Salida

```
============================================================
SUDOKU ORIGINAL (Problema a resolver):

┌───────┬───────┬───────┐
│ 5 3 0│ 0 7 0│ 0 0 0│
│ 6 0 0│ 1 9 5│ 0 0 0│
│ 0 9 8│ 0 0 0│ 0 6 0│
├───────┼───────┼───────┤
│ 8 0 0│ 0 6 0│ 0 0 3│
│ 4 0 0│ 8 0 3│ 0 0 1│
│ 7 0 0│ 0 2 0│ 0 0 6│
├───────┼───────┼───────┤
│ 0 6 0│ 0 0 0│ 2 8 0│
│ 0 0 0│ 4 1 9│ 0 0 5│
│ 0 0 0│ 0 8 0│ 0 7 9│
└───────┴───────┴───────┘

Generación   100 | Mejor Fitness:   8
Generación   200 | Mejor Fitness:   4
Generación   300 | Mejor Fitness:   2
Generación   387 | Mejor Fitness:   0

¡SOLUCIÓN ENCONTRADA!

SOLUCIÓN ENCONTRADA:

┌───────┬───────┬───────┐
│ 5 3 4│ 6 7 8│ 9 1 2│
│ 6 7 2│ 1 9 5│ 3 4 8│
│ 1 9 8│ 3 4 2│ 5 6 7│
├───────┼───────┼───────┤
│ 8 5 9│ 7 6 1│ 4 2 3│
│ 4 2 6│ 8 5 3│ 7 9 1│
│ 7 1 3│ 9 2 4│ 8 5 6│
├───────┼───────┼───────┤
│ 9 6 1│ 5 3 7│ 2 8 4│
│ 2 8 7│ 4 1 9│ 6 3 5│
│ 3 4 5│ 2 8 6│ 1 7 9│
└───────┴───────┴───────┘

La solución es VÁLIDA
Todos los números fijos fueron preservados
```

## Algoritmo Genético - Detalles Técnicos

### 1. Representación (Individuo)
- **Estructura**: Matriz 9x9 con 9 bloques 3x3
- **Inicialización**: Cada bloque se llena con números 1-9 respetando celdas fijas
- **Invariante**: Los bloques 3x3 siempre contienen 1-9 sin repetir

### 2. Función de Fitness
```
fitness = colisiones_filas + colisiones_columnas
```
- **Objetivo**: Minimizar (fitness = 0 es solución válida)
- **Complejidad**: O(81) por evaluación

### 3. Selección por Torneo
- Selecciona `tournament_size` individuos aleatoriamente
- Retorna el de mejor fitness
- Mantiene presión selectiva alta

### 4. Cruce de Bloques
- Intercambia bloques 3x3 completos entre padres
- Cada bloque tiene 50% de probabilidad de venir de cada padre
- Preserva la integridad de los bloques

### 5. Mutación Intra-Bloque
- Selecciona un bloque aleatorio
- Intercambia dos celdas no fijas dentro del bloque
- Mantiene la validez del bloque

### 6. Elitismo
- Preserva el 5% mejor de la población
- Garantiza que no se pierdan buenas soluciones
- Acelera la convergencia

## Estructura del Proyecto

```
Sudoku/
├── sudoku_genetic_solver.py  # Clases principales y funciones
├── main.py                    # Script de ejecución
└── README.md                  # Esta documentación
```

## Uso Educativo

Este código está diseñado para ser utilizado en contextos educativos:

- **Código Modular**: Fácil de explicar clase por clase
- **Comentarios Detallados**: Cada función está documentada
- **Type Hints**: Facilita la comprensión de tipos de datos
- **Nombres Descriptivos**: Variables y funciones auto-explicativas
- **Separación de Responsabilidades**: Cada clase tiene un propósito claro

## Personalización

### Agregar un nuevo Sudoku

```python
mi_sudoku = np.array([
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    # ... 8 filas más
])

solver = SudokuSolver(problem=mi_sudoku)
solution = solver.solve()
```

### Ajustar parámetros para mejor rendimiento

```python
# Para Sudokus difíciles
solver = SudokuSolver(
    problem=sudoku,
    population_size=2000,    # Población más grande
    mutation_rate=0.4,       # Más exploración
    tournament_size=7        # Mayor presión selectiva
)
```

## Rendimiento

- **Sudokus fáciles**: ~100-500 generaciones
- **Sudokus medios**: ~500-2000 generaciones
- **Sudokus difíciles**: ~2000-10000 generaciones
- **Tiempo promedio**: 5-30 segundos (depende de la dificultad)

## Contribuciones

Este es un proyecto educativo. Algunas ideas para extenderlo:

- Implementar otros operadores de cruce
- Agregar visualización gráfica con matplotlib
- Implementar algoritmos híbridos (GA + búsqueda local)
- Comparar con otros métodos (backtracking, constraint propagation)
- Agregar soporte para Sudokus de diferentes tamaños

## Referencias

- Goldberg, D. E. (1989). *Genetic Algorithms in Search, Optimization, and Machine Learning*
- Mantere, T., & Koljonen, J. (2007). *Solving, rating and generating Sudoku puzzles with GA*
- Mitchell, M. (1998). *An Introduction to Genetic Algorithms*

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

Desarrollado usando Algoritmos Genéticos
