"""
Script principal para ejecutar el sistema de optimización de horarios académicos.

Este script demuestra el uso completo del sistema:
1. Genera datos de prueba
2. Ejecuta el algoritmo genético
3. Muestra comparativa inicial vs final
4. Visualiza el mejor horario encontrado

Autor: El mejor grupo de computacion emergente
Fecha: 2025-12-30
"""

from algoritmo_genetico import AlgoritmoGenetico
from utils import (
    generar_datos_prueba,
    exportar_horario_csv,
    mostrar_estadisticas_horario
)
import argparse
import os
import datetime
import random
import matplotlib.pyplot as plt
import numpy as np


def visualizar_comparacion_fitness(fitness_inicial, fitness_final, generaciones, show=True, output_dir=None):
    """Visualiza la comparación de fitness inicial vs final usando matplotlib."""
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    mejor_ini, prom_ini, peor_ini = fitness_inicial
    mejor_fin, prom_fin, peor_fin = fitness_final
    
    categorias = ['Mejor Fitness', 'Fitness Promedio', 'Peor Fitness']
    inicial = [mejor_ini, prom_ini, peor_ini]
    final = [mejor_fin, prom_fin, peor_fin]
    
    x = np.arange(len(categorias))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, inicial, width, label='Inicial', color='lightcoral', alpha=0.7)
    bars2 = ax.bar(x + width/2, final, width, label='Final', color='lightgreen', alpha=0.7)
    
    ax.set_xlabel('Métricas de Fitness')
    ax.set_ylabel('Valor de Fitness')
    ax.set_title(f'Comparación de Fitness: Inicial vs Final\nGeneraciones ejecutadas: {generaciones}')
    ax.set_xticks(x)
    ax.set_xticklabels(categorias)
    ax.legend()
    
    # Agregar valores encima de las barras
    for bar in bars1:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.4f}', ha='center', va='bottom')
    
    for bar in bars2:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.4f}', ha='center', va='bottom')
    
    plt.tight_layout()
    if show:
        plt.show()
    else:
        if output_dir is None:
            output_dir = "outputs"
        os.makedirs(output_dir, exist_ok=True)
        fname = datetime.datetime.now().strftime("comparacion_fitness_%Y%m%d_%H%M%S.png")
        plt.savefig(os.path.join(output_dir, fname), dpi=150, bbox_inches='tight')
        plt.close()


def visualizar_horario_matplotlib(horario, show=True, output_dir=None):
    """ visualiza el horario usando matplotlib con una tabla y leyenda mejorada."""
   
    # Crear una matriz para el horario
    dias = horario.dias_semana
    horas = sorted(horario.horas_disponibles)
    
    # Crear diccionario para mapear asignaciones con duración visual
    asignaciones_dict = {}
    for asig in horario.asignaciones:
        # Materias que duran 3 horas realmente se muestran con 3 horas, las demás con 2 horas
        duracion_visual = asig.clase.duracion
        
        # Ocupar las celdas consecutivas según la duración visual
        for i in range(duracion_visual):
            key = (asig.dia, asig.hora_inicio + i)
            if i == 0:
                # Primera celda: mostrar la información completa
                asignaciones_dict[key] = f"{asig.clase.materia.id[:6]}\n{asig.aula.id}"
            else:
                # Celdas siguientes: mostrar solo el código de materia
                asignaciones_dict[key] = f"{asig.clase.materia.id[:6]}"
    
    # Crear matriz de datos
    data = []
    for hora in horas:
        row = []
        for dia in dias:
            key = (dia, hora)
            row.append(asignaciones_dict.get(key, ""))
        data.append(row)
    
    # Crear figura con subplots lado a lado con más separación
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 10), 
                                   gridspec_kw={'width_ratios': [2.5, 1], 'wspace': 0.15})
    
    # Tabla del horario
    table = ax1.table(cellText=data,
                      rowLabels=[f"{h:02d}:00-{h+1:02d}:00" for h in horas],
                      colLabels=dias,
                      cellLoc='center',
                      loc='center')
    
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1.2, 1.5)
    
    ax1.set_title('HORARIO ACADÉMICO OPTIMIZADO', fontsize=16, fontweight='bold', pad=20)
    ax1.axis('off')
    
    # Leyenda en el subplot derecho
    ax2.axis('off')
    ax2.set_title('LEYENDA DE MATERIAS', fontsize=14, fontweight='bold', 
                  color='#2E4057', pad=15, ha='center')
    
    # Crear texto de la leyenda con mejor formato
    legend_text = ""
    colors = ['#E74C3C', '#3498DB', '#2ECC71', '#F39C12', '#9B59B6', 
              '#1ABC9C', '#E67E22', '#34495E']
    
    for i, asig in enumerate(horario.asignaciones):
        color = colors[i % len(colors)]
        legend_text += f"■ {asig.clase.materia.id}: {asig.clase.materia.nombre}\n"
        legend_text += f"   • Prof: {asig.clase.profesor.nombre}\n"
        legend_text += f"   • Dur: {asig.clase.duracion}h\n"
        legend_text += "\n"
    
    # Posicionar el texto de la leyenda con mejor estilo
    ax2.text(0.05, 0.95, legend_text, fontsize=10, verticalalignment='top',
             fontfamily='DejaVu Sans', linespacing=1.3, transform=ax2.transAxes,
             bbox=dict(boxstyle='round,pad=0.8', facecolor='#F8F9FA', 
                      edgecolor='#BDC3C7', linewidth=1.5, alpha=0.9))
    
    plt.tight_layout()
    if show:
        plt.show()
    else:
        if output_dir is None:
            output_dir = "outputs"
        os.makedirs(output_dir, exist_ok=True)
        fname = datetime.datetime.now().strftime("horario_%Y%m%d_%H%M%S.png")
        plt.savefig(os.path.join(output_dir, fname), dpi=150, bbox_inches='tight')
        plt.close()


def visualizar_estadisticas_horario(horario, show=True, output_dir=None):
    """Visualiza estadísticas del horario usando matplotlib."""
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
    
    # 1. Fitness y violaciones
    ax1.bar(['Fitness Total', 'Violaciones Duras'], 
            [horario.fitness, horario._evaluar_restricciones_duras()],
            color=['lightblue', 'lightcoral'])
    ax1.set_title('Fitness y Violaciones')
    ax1.set_ylabel('Valor')
    
    # 2. Distribución de clases por día
    dias = horario.dias_semana
    clases_por_dia = [sum(1 for asig in horario.asignaciones if asig.dia == dia) for dia in dias]
    ax2.bar(dias, clases_por_dia, color='lightgreen')
    ax2.set_title('Clases por Día')
    ax2.set_ylabel('Número de Clases')
    ax2.tick_params(axis='x', rotation=45)
    
    # 3. Uso de aulas
    aulas_total = len(horario.aulas)
    aulas_usadas = len(set(asig.aula.id for asig in horario.asignaciones))
    ax3.pie([aulas_usadas, aulas_total - aulas_usadas], 
            labels=['Usadas', 'No Usadas'], 
            autopct='%1.1f%%', 
            colors=['lightblue', 'lightgray'])
    ax3.set_title('Uso de Aulas')
    
    # 4. Calidad de restricciones blandas
    calidad_blanda = horario._evaluar_restricciones_blandas()
    ax4.bar(['Calidad Restricciones Blandas'], [calidad_blanda], color='lightyellow')
    ax4.set_title('Calidad de Restricciones Blandas')
    ax4.set_ylabel('Valor')
    ax4.set_ylim(0, 1)
    
    plt.tight_layout()
    if show:
        plt.show()
    else:
        if output_dir is None:
            output_dir = "outputs"
        os.makedirs(output_dir, exist_ok=True)
        fname = datetime.datetime.now().strftime("estadisticas_%Y%m%d_%H%M%S.png")
        plt.savefig(os.path.join(output_dir, fname), dpi=150, bbox_inches='tight')
        plt.close()


def visualizar_heuristica_vs_aleatoria(clases, aulas, muestras=20, show=True, output_dir=None):
    """Visualiza la comparación entre inicialización heurística y aleatoria."""
    
    from horario import Horario
    
    # Crear horarios con ambos métodos
    fitness_heuristicos = []
    for _ in range(muestras):  # Más muestras para mejor estadística
        h = Horario(clases, aulas, usar_heuristica=True)
        fitness_heuristicos.append(h.fitness)
    
    fitness_aleatorios = []
    for _ in range(muestras):
        h = Horario(clases, aulas, usar_heuristica=False)
        fitness_aleatorios.append(h.fitness)
    
    # Calcular estadísticas
    prom_heuristico = sum(fitness_heuristicos) / len(fitness_heuristicos)
    prom_aleatorio = sum(fitness_aleatorios) / len(fitness_aleatorios)
    
    std_heuristico = np.std(fitness_heuristicos)
    std_aleatorio = np.std(fitness_aleatorios)
    
    # Crear gráfico
    fig, ax = plt.subplots(figsize=(10, 6))
    
    metodos = ['Heurística', 'Aleatoria']
    promedios = [prom_heuristico, prom_aleatorio]
    errores = [std_heuristico, std_aleatorio]
    
    bars = ax.bar(metodos, promedios, yerr=errores, 
                  color=['lightgreen', 'lightcoral'], 
                  capsize=5, alpha=0.7)
    
    ax.set_xlabel('Método de Inicialización')
    ax.set_ylabel('Fitness Promedio')
    ax.set_title('Comparación: Inicialización Heurística vs Aleatoria')
    
    # Agregar valores
    for bar, prom, std in zip(bars, promedios, errores):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + std + 0.01,
                f'{prom:.4f} ± {std:.4f}', ha='center', va='bottom')
    
    # Agregar análisis
    ventaja = prom_heuristico - prom_aleatorio
    porcentaje = (ventaja / abs(prom_aleatorio) * 100) if prom_aleatorio != 0 else 0
    
    ax.text(0.5, 0.02, f'Ventaja de heurística: {ventaja:+.4f} ({porcentaje:+.2f}%)',
            ha='center', va='bottom', transform=ax.transAxes, fontsize=10,
            bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.5))
    
    plt.tight_layout()
    if show:
        plt.show()
    else:
        if output_dir is None:
            output_dir = "outputs"
        os.makedirs(output_dir, exist_ok=True)
        fname = datetime.datetime.now().strftime("heuristica_vs_aleatoria_%Y%m%d_%H%M%S.png")
        plt.savefig(os.path.join(output_dir, fname), dpi=150, bbox_inches='tight')
        plt.close()


def main():
    """
    Función principal que ejecuta el sistema de optimización.
    """
    parser = argparse.ArgumentParser(description="Ejecutar optimización de horarios con opciones de visualización y reproducibilidad")
    parser.add_argument("--nogui", action="store_true", help="No mostrar gráficos; guardarlos en outputs/")
    parser.add_argument("--seed", type=int, default=None, help="Semilla para reproducibilidad")
    parser.add_argument("--population", type=int, default=100, help="Tamaño de población (por defecto 100)")
    parser.add_argument("--generations", type=int, default=500, help="Máximo de generaciones (por defecto 500)")
    parser.add_argument("--muestras-iniciales", type=int, default=20, help="Muestras para comparar heurística vs aleatoria")
    args = parser.parse_args()

    show_plots = not args.nogui

    print("SISTEMA DE OPTIMIZACIÓN DE HORARIOS ACADÉMICOS")
    print("Algoritmos Genéticos con Inicialización Heurística")
    print(f"Modo gráficos: {'ON' if show_plots else 'OFF (guardando figuras)'}")
    
    
    # Reproducibilidad opcional
    if args.seed is not None:
        random.seed(args.seed)
        np.random.seed(args.seed)

    # Generar datos de prueba
    clases, aulas = generar_datos_prueba()
    
    print(f"Datos generados: {len(clases)} clases, {len(aulas)} aulas")
    
    # Configurar algoritmo genético
    print("Configurando Algoritmo Genético...")
    ag = AlgoritmoGenetico(
        clases=clases,
        aulas=aulas,
        population_size=args.population,      # Tamaño de población
        mutation_rate=0.2,         # 20% de probabilidad de mutación
        crossover_rate=0.8,        # 80% de probabilidad de cruce
        elitism_rate=0.1,          # Preservar 10% de élite
        tournament_size=5          # Torneo de 5 individuos
    )
    
    # Ejecutar optimización
    print("Ejecutando optimización...")

    mejor_horario = ag.solve(
        max_generations=args.generations,       # Máximo de generaciones
        target_fitness=0.95,       # Fitness objetivo
        display_interval=50        # Mostrar progreso cada 50 generaciones
    )
    
    # Obtener estadísticas
    stats = ag.get_fitness_statistics()
    
    # Mostrar comparativa inicial vs final
    fitness_inicial = (
        stats['fitness_inicial_mejor'],
        stats['fitness_inicial_promedio'],
        stats.get('fitness_inicial_peor', stats['fitness_inicial_mejor'])
    )

    fitness_final = (
        stats['fitness_final_mejor'],
        stats['fitness_final_promedio'],
        stats.get('fitness_final_peor', stats['fitness_final_mejor'])
    )
    
    visualizar_comparacion_fitness(fitness_inicial, fitness_final, stats['generaciones'], show=show_plots, output_dir='outputs')
    
    # Mostrar estadísticas del mejor horario
    visualizar_estadisticas_horario(mejor_horario, show=show_plots, output_dir='outputs')
    
    # Visualizar el mejor horario
    visualizar_horario_matplotlib(mejor_horario, show=show_plots, output_dir='outputs')
    
    # Exportar a CSV
    print("Exportando horario...")
    exportar_horario_csv(mejor_horario, "horario_optimizado.csv")
    
    # Resumen final (mantener algunos prints importantes)
    print("\n" + "="*70)
    print("RESUMEN FINAL")
    print("="*70)
    print(f"* Generaciones ejecutadas: {stats['generaciones']}")
    print(f"* Fitness inicial (mejor): {stats['fitness_inicial_mejor']:.4f}")
    print(f"* Fitness final (mejor): {stats['fitness_final_mejor']:.4f}")
    print(f"* Mejora absoluta: {stats['mejora_mejor']:+.4f}")
    print(f"* Mejora porcentual: {(stats['mejora_mejor']/abs(stats['fitness_inicial_mejor'])*100):+.2f}%")
    
    # Validación de restricciones
    violaciones = mejor_horario._evaluar_restricciones_duras()
    if violaciones == 0:
        print(f"* [OK] Sin violaciones de restricciones duras")
    else:
        print(f"* [ADVERTENCIA] Violaciones de restricciones duras: {violaciones}")
    
    print("="*70)
    
    # Demostración de inicialización heurística vs aleatoria
    print("\nDemostración: Inicialización Heurística vs Aleatoria")
    visualizar_heuristica_vs_aleatoria(clases, aulas, muestras=args.muestras_iniciales, show=show_plots, output_dir='outputs')
    
    print("\n* La inicialización heurística produce poblaciones iniciales de mejor calidad,")
    print("  acelerando la convergencia del algoritmo genético.")
    
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
