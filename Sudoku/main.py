"""
Script principal para ejecutar el solver de Sudoku mediante Algoritmos Genéticos.

Este script demuestra el uso del sistema completo:
1. Carga un Sudoku de ejemplo
2. Muestra el problema original
3. Ejecuta el algoritmo genético
4. Muestra la solución encontrada
5. Valida la solución

Autor: El mejor grupo de computacion emergente
Fecha: 2025-12-30
"""

import numpy as np
import time
from sudoku_genetic_solver import (
    SudokuSolver,
    format_sudoku,
    validate_solution,
    create_sample_sudoku
)


def main():
    """
    Función principal que ejecuta el solver de Sudoku.
    """
    # Crear un Sudoku de ejemplo
    print("\n" + "="*60)
    print("SISTEMA DE RESOLUCIÓN DE SUDOKU - ALGORITMOS GENÉTICOS")
    print("="*60)
    
    # Problema de Sudoku (0 = celda vacía)
    sudoku_problem = create_sample_sudoku()
    
    # Mostrar el Sudoku original
    print("\n📋 SUDOKU ORIGINAL (Problema a resolver):\n")
    print(format_sudoku(sudoku_problem))
    
    # Configurar parámetros del algoritmo genético
    solver = SudokuSolver(
        problem=sudoku_problem,
        population_size=1000,      # Tamaño de la población
        mutation_rate=0.3,          # 30% de probabilidad de mutación
        crossover_rate=0.9,         # 90% de probabilidad de cruce
        elitism_rate=0.05,          # Preservar el 5% mejor
        tournament_size=5           # Torneo de 5 individuos
    )
    
    # Medir tiempo de ejecución
    start_time = time.time()
    
    # Ejecutar el algoritmo genético
    solution = solver.solve(
        max_generations=10000,      # Máximo de generaciones
        target_fitness=0,           # Fitness objetivo (0 = solución perfecta)
        display_interval=100        # Mostrar progreso cada 100 generaciones
    )
    
    # Calcular tiempo transcurrido
    elapsed_time = time.time() - start_time
    
    # Mostrar la solución encontrada
    print("\n🎯 SOLUCIÓN ENCONTRADA:\n")
    print(format_sudoku(solution.grid))
    
    # Validar la solución
    print("\n🔍 VALIDACIÓN DE LA SOLUCIÓN:")
    print("="*60)
    
    is_valid = validate_solution(solution.grid)
    
    if is_valid:
        print("✅ La solución es VÁLIDA")
        print("   - Todas las filas contienen números del 1 al 9 sin repetir")
        print("   - Todas las columnas contienen números del 1 al 9 sin repetir")
        print("   - Todos los bloques 3x3 contienen números del 1 al 9 sin repetir")
    else:
        print("❌ La solución NO es válida")
        print(f"   - Fitness final: {solution.fitness} (colisiones restantes)")
    
    # Verificar que los números fijos no fueron modificados
    fixed_preserved = np.all(solution.grid[sudoku_problem != 0] == sudoku_problem[sudoku_problem != 0])
    
    if fixed_preserved:
        print("✅ Todos los números fijos fueron preservados")
    else:
        print("❌ ADVERTENCIA: Algunos números fijos fueron modificados")
    
    # Estadísticas finales
    print("\n📊 ESTADÍSTICAS FINALES:")
    print("="*60)
    print(f"Generaciones ejecutadas: {solver.generation}")
    print(f"Fitness final: {solution.fitness}")
    print(f"Tiempo de ejecución: {elapsed_time:.2f} segundos")
    print(f"Tamaño de población: {solver.population_size}")
    print(f"Tasa de mutación: {solver.mutation_rate}")
    print(f"Tasa de cruce: {solver.crossover_rate}")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
