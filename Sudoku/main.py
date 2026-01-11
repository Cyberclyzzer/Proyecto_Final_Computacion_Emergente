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
matplotlib.use('Agg')  # Backend no interactivo (evita errores de Tk)
import matplotlib.pyplot as plt
from typing import Optional
from sudoku_genetic_solver import (
    SudokuSolver,
    format_sudoku,
    validate_solution,
    create_sample_sudoku
)


def _plot_sudoku_grid(ax, grid: np.ndarray, title: str, fixed_mask: Optional[np.ndarray] = None) -> None:
    """
    Dibuja un tablero de Sudoku en un eje de matplotlib.

    Args:
        ax: Eje de matplotlib donde dibujar
        grid: Matriz 9x9 con los valores del Sudoku
        title: Título del subplot
        fixed_mask: Matriz booleana 9x9 indicando celdas fijas del problema
    """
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
    
    # Visualizar con matplotlib: dos tableros arriba + curva de fitness abajo
    fixed_mask = (sudoku_problem != 0)
    fig = plt.figure(figsize=(10, 8))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.2])
    ax_orig = fig.add_subplot(gs[0, 0])
    ax_sol = fig.add_subplot(gs[0, 1])
    ax_fit = fig.add_subplot(gs[1, :])
    _plot_sudoku_grid(ax_orig, sudoku_problem, "Sudoku Original", fixed_mask)
    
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
        display_interval=100,       # Mostrar progreso cada 100 generaciones
        verbose=False               # No imprimir evolución en consola
    )
    
    # Calcular tiempo transcurrido
    elapsed_time = time.time() - start_time
    
    # Visualizar la solución encontrada con matplotlib
    _plot_sudoku_grid(ax_sol, solution.grid, "Solución Encontrada", fixed_mask)

    # Curva de fitness por generación
    if hasattr(solver, 'fitness_history') and len(solver.fitness_history) > 0:
        generations = list(range(len(solver.fitness_history)))
        ax_fit.plot(generations, solver.fitness_history, color="#d62728", linewidth=1.5)
        ax_fit.set_title("Evolución del Mejor Fitness")
        ax_fit.set_xlabel("Generaciones")
        ax_fit.set_ylabel("Mejor Fitness")
        ax_fit.grid(True, linestyle=":", alpha=0.6)
    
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
    
    # Estadísticas finales (mostrar en la figura)
    stats_text = (
        f"Generaciones: {solver.generation}\n"
        f"Fitness final: {solution.fitness}\n"
        f"Tiempo: {elapsed_time:.2f} s\n"
        f"Población: {solver.population_size}\n"
        f"Mutación: {solver.mutation_rate}\n"
        f"Cruce: {solver.crossover_rate}"
    )

    fig.suptitle(
        "✅ Solución VÁLIDA" if is_valid else f"❌ Solución NO válida (fitness {solution.fitness})",
        fontsize=12,
        y=0.98
    )

    fig.text(0.5, 0.02, stats_text, ha="center", va="bottom", fontsize=10, bbox=dict(boxstyle="round", facecolor="#f0f0f0"))

    plt.tight_layout(rect=[0, 0.05, 1, 0.95])
    # Guardar la figura en outputs
    os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'outputs'), exist_ok=True)
    output_path = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'outputs', 'sudoku_result.png'))
    fig.savefig(output_path, dpi=150)
    print(f"\n🖼️ Figura guardada en: {output_path}\n")


if __name__ == "__main__":
    main()
