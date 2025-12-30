"""
Script de pruebas adicionales para el solver de Sudoku.

Prueba el sistema con múltiples Sudokus de diferentes niveles de dificultad
para validar la robustez del algoritmo genético.

Autor: El mejor grupo de computacion emergente
Fecha: 2025-12-30
"""

import numpy as np
import time
from sudoku_genetic_solver import (
    SudokuSolver,
    format_sudoku,
    validate_solution
)


def test_sudoku(name: str, sudoku: np.ndarray, max_gen: int = 10000) -> dict:
    """
    Prueba el solver con un Sudoku específico.
    
    Args:
        name (str): Nombre del test
        sudoku (np.ndarray): Problema de Sudoku
        max_gen (int): Generaciones máximas
    
    Returns:
        dict: Resultados del test
    """
    print("\n" + "="*70)
    print(f"TEST: {name}")
    print("="*70)
    print("\n📋 SUDOKU ORIGINAL:\n")
    print(format_sudoku(sudoku))
    
    solver = SudokuSolver(
        problem=sudoku,
        population_size=1000,
        mutation_rate=0.3,
        crossover_rate=0.9,
        elitism_rate=0.05,
        tournament_size=5
    )
    
    start_time = time.time()
    solution = solver.solve(max_generations=max_gen, display_interval=500)
    elapsed_time = time.time() - start_time
    
    is_valid = validate_solution(solution.grid)
    
    print(f"\n🎯 SOLUCIÓN ({name}):\n")
    print(format_sudoku(solution.grid))
    
    result = {
        'name': name,
        'generations': solver.generation,
        'fitness': solution.fitness,
        'time': elapsed_time,
        'valid': is_valid,
        'solved': solution.fitness == 0
    }
    
    print(f"\n📊 RESULTADO:")
    print(f"   Generaciones: {result['generations']}")
    print(f"   Fitness final: {result['fitness']}")
    print(f"   Tiempo: {result['time']:.2f}s")
    print(f"   Válido: {'✅ SÍ' if result['valid'] else '❌ NO'}")
    print(f"   Resuelto: {'✅ SÍ' if result['solved'] else '❌ NO'}")
    
    return result


def main():
    """
    Ejecuta múltiples tests con diferentes Sudokus.
    """
    print("\n" + "="*70)
    print("SUITE DE PRUEBAS - SUDOKU GENETIC ALGORITHM SOLVER")
    print("="*70)
    
    # Test 1: Sudoku Fácil
    sudoku_facil = np.array([
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ])
    
    # Test 2: Sudoku Medio
    sudoku_medio = np.array([
        [0, 0, 0, 6, 0, 0, 4, 0, 0],
        [7, 0, 0, 0, 0, 3, 6, 0, 0],
        [0, 0, 0, 0, 9, 1, 0, 8, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 5, 0, 1, 8, 0, 0, 0, 3],
        [0, 0, 0, 3, 0, 6, 0, 4, 5],
        [0, 4, 0, 2, 0, 0, 0, 6, 0],
        [9, 0, 3, 0, 0, 0, 0, 0, 0],
        [0, 2, 0, 0, 0, 0, 1, 0, 0]
    ])
    
    # Test 3: Sudoku Difícil
    sudoku_dificil = np.array([
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 3, 0, 8, 5],
        [0, 0, 1, 0, 2, 0, 0, 0, 0],
        [0, 0, 0, 5, 0, 7, 0, 0, 0],
        [0, 0, 4, 0, 0, 0, 1, 0, 0],
        [0, 9, 0, 0, 0, 0, 0, 0, 0],
        [5, 0, 0, 0, 0, 0, 0, 7, 3],
        [0, 0, 2, 0, 1, 0, 0, 0, 0],
        [0, 0, 0, 0, 4, 0, 0, 0, 9]
    ])
    
    # Test 4: Sudoku con más pistas
    sudoku_muchas_pistas = np.array([
        [5, 3, 4, 6, 7, 8, 9, 1, 2],
        [6, 7, 2, 1, 9, 5, 3, 4, 8],
        [1, 9, 8, 3, 4, 2, 5, 6, 7],
        [8, 5, 9, 7, 6, 1, 4, 2, 3],
        [4, 2, 6, 8, 5, 3, 7, 9, 1],
        [7, 1, 3, 9, 2, 4, 8, 5, 6],
        [9, 6, 1, 5, 3, 7, 2, 8, 4],
        [2, 8, 7, 4, 1, 9, 6, 3, 5],
        [3, 4, 5, 2, 8, 6, 0, 0, 0]  # Solo faltan 3 números
    ])
    
    # Ejecutar tests
    results = []
    
    results.append(test_sudoku("Sudoku Fácil", sudoku_facil))
    results.append(test_sudoku("Sudoku Medio", sudoku_medio))
    results.append(test_sudoku("Sudoku Difícil", sudoku_dificil, max_gen=15000))
    results.append(test_sudoku("Sudoku con Muchas Pistas", sudoku_muchas_pistas))
    
    # Resumen final
    print("\n\n" + "="*70)
    print("RESUMEN DE RESULTADOS")
    print("="*70)
    print(f"\n{'Test':<30} {'Gen':>8} {'Fitness':>8} {'Tiempo':>10} {'Resuelto':>10}")
    print("-"*70)
    
    for r in results:
        solved_str = "✅ SÍ" if r['solved'] else "❌ NO"
        print(f"{r['name']:<30} {r['generations']:>8} {r['fitness']:>8} {r['time']:>9.2f}s {solved_str:>10}")
    
    # Estadísticas
    solved_count = sum(1 for r in results if r['solved'])
    avg_generations = np.mean([r['generations'] for r in results if r['solved']])
    avg_time = np.mean([r['time'] for r in results if r['solved']])
    
    print("\n" + "="*70)
    print("ESTADÍSTICAS GENERALES")
    print("="*70)
    print(f"Tests ejecutados: {len(results)}")
    print(f"Tests resueltos: {solved_count}/{len(results)} ({solved_count/len(results)*100:.1f}%)")
    if solved_count > 0:
        print(f"Promedio de generaciones (resueltos): {avg_generations:.0f}")
        print(f"Promedio de tiempo (resueltos): {avg_time:.2f}s")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
