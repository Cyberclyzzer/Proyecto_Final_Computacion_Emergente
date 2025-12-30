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
    visualizar_horario,
    comparar_fitness,
    exportar_horario_csv,
    mostrar_estadisticas_horario
)


def main():
    """
    Función principal que ejecuta el sistema de optimización.
    """
    print("\n" + "="*70)
    print("SISTEMA DE OPTIMIZACIÓN DE HORARIOS ACADÉMICOS")
    print("Algoritmos Genéticos con Inicialización Heurística")
    print("="*70)
    
    # Generar datos de prueba
    print("\nGenerando datos de prueba...")
    clases, aulas = generar_datos_prueba()
    
    print(f"  - Clases a programar: {len(clases)}")
    print(f"  - Aulas disponibles: {len(aulas)}")
    print(f"  - Dias laborables: 5 (Lunes a Viernes)")
    print(f"  - Horario: 7:00 AM - 7:00 PM")
    
    # Configurar algoritmo genético
    print("\nConfigurando Algoritmo Genetico...")
    ag = AlgoritmoGenetico(
        clases=clases,
        aulas=aulas,
        population_size=100,      # Tamaño de población
        mutation_rate=0.2,         # 20% de probabilidad de mutación
        crossover_rate=0.8,        # 80% de probabilidad de cruce
        elitism_rate=0.1,          # Preservar 10% de élite
        tournament_size=5          # Torneo de 5 individuos
    )
    
    # Ejecutar optimización
    print("\nEjecutando optimizacion...")
    mejor_horario = ag.solve(
        max_generations=500,       # Máximo de generaciones
        target_fitness=0.95,       # Fitness objetivo
        display_interval=50        # Mostrar progreso cada 50 generaciones
    )
    
    # Obtener estadísticas
    stats = ag.get_fitness_statistics()
    
    # Mostrar comparativa inicial vs final
    fitness_inicial = (
        stats['fitness_inicial_mejor'],
        stats['fitness_inicial_promedio'],
        stats['fitness_inicial_mejor']  # Usamos mejor como aproximación
    )
    
    fitness_final = (
        stats['fitness_final_mejor'],
        stats['fitness_final_promedio'],
        stats['fitness_final_mejor']  # Usamos mejor como aproximación
    )
    
    comparar_fitness(fitness_inicial, fitness_final, stats['generaciones'])
    
    # Mostrar estadísticas del mejor horario
    mostrar_estadisticas_horario(mejor_horario)
    
    # Visualizar el mejor horario
    print("\nMEJOR HORARIO ENCONTRADO:")
    print(visualizar_horario(mejor_horario))
    
    # Exportar a CSV
    print("\nExportando horario...")
    exportar_horario_csv(mejor_horario, "horario_optimizado.csv")
    
    # Resumen final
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
    print("\n" + "="*70)
    print("DEMOSTRACIÓN: INICIALIZACIÓN HEURÍSTICA vs ALEATORIA")
    print("="*70)
    
    from horario import Horario
    
    # Crear horarios con ambos métodos
    print("\nCreando 10 horarios con cada método...")
    
    fitness_heuristicos = []
    for _ in range(10):
        h = Horario(clases, aulas, usar_heuristica=True)
        fitness_heuristicos.append(h.fitness)
    
    fitness_aleatorios = []
    for _ in range(10):
        h = Horario(clases, aulas, usar_heuristica=False)
        fitness_aleatorios.append(h.fitness)
    
    prom_heuristico = sum(fitness_heuristicos) / len(fitness_heuristicos)
    prom_aleatorio = sum(fitness_aleatorios) / len(fitness_aleatorios)
    
    print(f"\nFitness promedio (Heurística): {prom_heuristico:.4f}")
    print(f"Fitness promedio (Aleatoria):  {prom_aleatorio:.4f}")
    print(f"Ventaja de heurística: {(prom_heuristico - prom_aleatorio):+.4f} "
          f"({((prom_heuristico - prom_aleatorio)/abs(prom_aleatorio)*100):+.2f}%)")
    
    print("\n* La inicializacion heuristica produce poblaciones iniciales de mejor calidad,")
    print("  acelerando la convergencia del algoritmo genetico.")
    
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
