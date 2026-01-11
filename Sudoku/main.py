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
import os
import matplotlib
# matplotlib.use('Agg')  # Backend no interactivo (evita errores de Tk)
import matplotlib.pyplot as plt
from typing import Optional
from sudoku_genetic_solver import (
    SudokuSolver,
    format_sudoku,
    validate_solution,
    create_sample_sudoku
)


def _plot_sudoku_grid(ax, grid: np.ndarray, title: str, fixed_mask: Optional[np.ndarray] = None) -> None:
    # graficar una cuadrícula de Sudoku
    ax.set_title(title)
    ax.set_xlim(0, 9)
    ax.set_ylim(0, 9)
    ax.set_aspect('equal')
    ax.axis('off')

    # Fondo para celdas fijas
    if fixed_mask is not None:
        for i in range(9):
            for j in range(9):
                if fixed_mask[i, j]:
                    rect = plt.Rectangle((j, 8 - i), 1, 1, facecolor="#e8e8e8", edgecolor='none')
                    ax.add_patch(rect)

    # Líneas de la grilla
    for i in range(10):
        lw = 2 if i % 3 == 0 else 0.6
        # Líneas horizontales
        ax.plot([0, 9], [i, i], color='black', linewidth=lw)
        # Líneas verticales
        ax.plot([i, i], [0, 9], color='black', linewidth=lw)

    # Números en las celdas
    for i in range(9):
        for j in range(9):
            val = grid[i, j]
            if val != 0:
                color = 'black' if fixed_mask is not None and fixed_mask[i, j] else '#1f77b4'
                ax.text(j + 0.5, 8 - i + 0.5, str(int(val)), ha='center', va='center', fontsize=12, color=color)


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
    fixed_mask = (sudoku_problem != 0)

    # Configurar parámetros del algoritmo genético
    solver = SudokuSolver(
        problem=sudoku_problem,
        population_size=500,
        mutation_rate=0.15,
        crossover_rate=0.9,
        elitism_rate=0.05,
        tournament_size=5
    )

    # Mostrar parámetros primero (una sola línea)
    print(
        f"Tamaño de población: {solver.population_size} "
        f"Tasa de mutación: {solver.mutation_rate} "
        f"Tasa de cruce: {solver.crossover_rate} "
        f"Elitismo: {solver.elitism_rate*100:.1f}% "
        f"Tamaño de torneo: {solver.tournament_size}"
    )

        # --- Figura 1: Sudoku Original --- (se muestra primero y bloquea hasta cerrar)
    fig_orig, ax_orig = plt.subplots(figsize=(5, 5))
    _plot_sudoku_grid(ax_orig, sudoku_problem, "Sudoku Original", fixed_mask)
    fig_orig.tight_layout()
    plt.show()

    # Medir tiempo de ejecución
    start_time = time.time()

    # Ejecutar el algoritmo genético con progreso en consola
    solution = solver.solve(
        max_generations=5000,
        target_fitness=0,
        stagnation_limit=50,
        display_interval=10,
        verbose=True
    )

    # Calcular tiempo transcurrido
    elapsed_time = time.time() - start_time
    
    # --- Figura 2: Curva de Fitness --- (se muestra después de resolver)
    if hasattr(solver, 'fitness_history') and len(solver.fitness_history) > 0:
        fig_fit, ax_fit = plt.subplots(figsize=(8, 5))
        generations = list(range(len(solver.fitness_history)))
        ax_fit.plot(generations, solver.fitness_history, color="#d62728", linewidth=1.5)
        ax_fit.set_title("Evolución del Mejor Fitness")
        ax_fit.set_xlabel("Generaciones")
        ax_fit.set_ylabel("Mejor Fitness")
        ax_fit.grid(True, linestyle=":", alpha=0.6)
        fig_fit.tight_layout()
        plt.show()

    # --- Figura 3: Solución Encontrada --- (se muestra al final)
    fig_sol, ax_sol = plt.subplots(figsize=(6, 7))
    _plot_sudoku_grid(ax_sol, solution.grid, "Solución Encontrada", fixed_mask)

    
    # Validar la solución
    print("\n🔍 VALIDACIÓN DE LA SOLUCIÓN:")
    print("="*60)
    
    # Nueva firma: devuelve (is_valid, errors)
    is_valid, errors = validate_solution(solution.grid)
    
    if is_valid:
        print("✅ La solución es VÁLIDA")
        print("   - Todas las filas contienen números del 1 al 9 sin repetir")
        print("   - Todas las columnas contienen números del 1 al 9 sin repetir")
        print("   - Todos los bloques 3x3 contienen números del 1 al 9 sin repetir")
    else:
        print(f"❌ La solución NO es válida - Fitness final: {solution.fitness} (colisiones restantes)")
        if errors.get("rows"):
            print("   - Filas con duplicados:")
            for r, d in errors["rows"].items():
                print(f"     Fila {r}: {d}")
        if errors.get("cols"):
            print("   - Columnas con duplicados:")
            for c, d in errors["cols"].items():
                print(f"     Columna {c}: {d}")
    
    # Verificar que los números fijos no fueron modificados
    fixed_preserved = np.all(solution.grid[sudoku_problem != 0] == sudoku_problem[sudoku_problem != 0])
    
    if fixed_preserved:
        print("✅ Todos los números fijos fueron preservados")
    else:
        print("❌ ADVERTENCIA: Algunos números fijos fueron modificados")
    
    # Estadísticas finales (mostrar en la figura de la solución)
    stats_text = (
        f"Generaciones: {solver.generation}\n"
        f"Fitness final: {solution.fitness}\n"
        f"Tiempo: {elapsed_time:.2f} s\n"
        f"Población: {solver.population_size}\n"
        f"Mutación: {solver.mutation_rate}\n"
        f"Cruce: {solver.crossover_rate}"
    )

    fig_sol.suptitle(
        "✅ Solución VÁLIDA" if is_valid else f"❌ Solución NO válida (fitness {solution.fitness})",
        fontsize=12,
        y=0.98
    )

    fig_sol.text(0.5, 0.02, stats_text, ha="center", va="bottom", fontsize=10, bbox=dict(boxstyle="round", facecolor="#f0f0f0"))

    fig_sol.tight_layout(rect=[0, 0.1, 1, 0.95])
    
    # Mostrar la figura final de solución (bloquea hasta cerrar)
    plt.show()


if __name__ == "__main__":
    main()
