"""
Funciones utilitarias para el sistema de optimización de horarios.

Este módulo proporciona funciones para generar datos de prueba, visualizar
horarios y comparar resultados.

Autor: El mejor grupo de computacion emergente
Fecha: 2025-12-30
"""

from typing import List, Tuple
from models import Materia, Profesor, Aula, Clase
from horario import Horario
import csv


def generar_datos_prueba() -> Tuple[List[Clase], List[Aula]]:
    """
    Genera datos de prueba para el sistema de optimización.
    
    Crea un conjunto de materias, profesores, aulas y clases para
    simular un escenario académico realista.
    
    Returns:
        Tuple[List[Clase], List[Aula]]: Tupla con lista de clases y lista de aulas
    """
    # Crear materias
    materias = [
        Materia("MAT101", "Cálculo I"),
        Materia("FIS101", "Física I"),
        Materia("PRG101", "Programación I"),
        Materia("MAT102", "Álgebra Lineal"),
        Materia("QUI101", "Química General"),
        Materia("ING101", "Inglés I"),
        Materia("EST101", "Estadística I"),
        Materia("PRG102", "Estructuras de Datos"),
    ]
    
    # Crear profesores con disponibilidad
    profesores = [
        Profesor(
            "P001", 
            "Dr. García",
            {
                "Lunes": [8, 9, 10, 11, 14, 15, 16],
                "Martes": [8, 9, 10, 11, 14, 15],
                "Miércoles": [8, 9, 10, 11, 14, 15, 16],
                "Jueves": [8, 9, 10, 11],
                "Viernes": [8, 9, 10, 11, 14, 15]
            }
        ),
        Profesor(
            "P002",
            "Dra. Martínez",
            {
                "Lunes": [9, 10, 11, 14, 15, 16],
                "Martes": [8, 9, 10, 11, 14, 15, 16],
                "Miércoles": [9, 10, 11, 14, 15],
                "Jueves": [8, 9, 10, 11, 14, 15, 16],
                "Viernes": [9, 10, 11, 14, 15]
            }
        ),
        Profesor(
            "P003",
            "Prof. López",
            {
                "Lunes": [8, 9, 10, 14, 15, 16],
                "Martes": [8, 9, 10, 11, 14, 15],
                "Miércoles": [8, 9, 10, 11, 14, 15, 16],
                "Jueves": [9, 10, 11, 14, 15],
                "Viernes": [8, 9, 10, 11, 14, 15, 16]
            }
        ),
        Profesor(
            "P004",
            "Dra. Rodríguez",
            {
                "Lunes": [10, 11, 14, 15, 16],
                "Martes": [8, 9, 10, 11, 14, 15, 16],
                "Miércoles": [10, 11, 14, 15],
                "Jueves": [8, 9, 10, 11, 14, 15, 16],
                "Viernes": [10, 11, 14, 15, 16]
            }
        ),
    ]
    
    # Crear aulas
    aulas = [
        Aula("A101", 40, "Teórica"),
        Aula("A102", 40, "Teórica"),
        Aula("A103", 35, "Teórica"),
        Aula("LAB1", 25, "Laboratorio"),
        Aula("LAB2", 25, "Laboratorio"),
        Aula("AUD1", 100, "Auditorio"),
    ]
    
    # Crear clases (asignación de materias a profesores)
    clases = [
        Clase(materias[0], profesores[0], 2),  # Cálculo I - Dr. García - 2h
        Clase(materias[1], profesores[1], 2),  # Física I - Dra. Martínez - 2h
        Clase(materias[2], profesores[2], 3),  # Programación I - Prof. López - 3h
        Clase(materias[3], profesores[0], 2),  # Álgebra Lineal - Dr. García - 2h
        Clase(materias[4], profesores[3], 2),  # Química General - Dra. Rodríguez - 2h
        Clase(materias[5], profesores[1], 2),  # Inglés I - Dra. Martínez - 2h
        Clase(materias[6], profesores[3], 2),  # Estadística I - Dra. Rodríguez - 2h
        Clase(materias[7], profesores[2], 3),  # Estructuras de Datos - Prof. López - 3h
    ]
    
    return clases, aulas


def visualizar_horario(horario: Horario) -> str:
    """
    Genera una representación visual del horario en formato tabla.
    
    Args:
        horario (Horario): Horario a visualizar
    
    Returns:
        str: Representación en formato tabla
    """
    # Agrupar asignaciones por día y hora
    tabla = {}
    for dia in horario.dias_semana:
        tabla[dia] = {}
    
    for asig in horario.asignaciones:
        if asig.hora_inicio not in tabla[asig.dia]:
            tabla[asig.dia][asig.hora_inicio] = []
        tabla[asig.dia][asig.hora_inicio].append(asig)
    
    # Construir representación
    lineas = []
    lineas.append("\n" + "="*100)
    lineas.append("HORARIO ACADÉMICO")
    lineas.append("="*100)
    
    # Encabezado
    encabezado = f"{'Hora':<12}"
    for dia in horario.dias_semana:
        encabezado += f"{dia:<17}"
    lineas.append(encabezado)
    lineas.append("-"*100)
    
    # Filas por hora
    for hora in sorted(horario.horas_disponibles):
        fila = f"{hora:02d}:00-{hora+1:02d}:00 "
        
        for dia in horario.dias_semana:
            if hora in tabla[dia]:
                asigs = tabla[dia][hora]
                if asigs:
                    # Mostrar primera asignación
                    asig = asigs[0]
                    texto = f"{asig.clase.materia.id[:6]}/{asig.aula.id}"
                    fila += f"{texto:<17}"
                else:
                    fila += f"{'':17}"
            else:
                fila += f"{'':17}"
        
        lineas.append(fila)
    
    lineas.append("="*100)
    
    # Leyenda
    lineas.append("\nLEYENDA:")
    for asig in horario.asignaciones:
        lineas.append(f"  {asig.clase.materia.id}: {asig.clase.materia.nombre} - "
                     f"{asig.clase.profesor.nombre} ({asig.clase.duracion}h)")
    
    lineas.append("="*100 + "\n")
    
    return "\n".join(lineas)


def comparar_fitness(
    fitness_inicial: Tuple[float, float, float],
    fitness_final: Tuple[float, float, float],
    generaciones: int
) -> None:
    """
    Imprime una comparativa del fitness inicial vs final.
    
    Args:
        fitness_inicial (Tuple[float, float, float]): (mejor, promedio, peor) inicial
        fitness_final (Tuple[float, float, float]): (mejor, promedio, peor) final
        generaciones (int): Número de generaciones ejecutadas
    """
    print("\n" + "="*70)
    print("COMPARATIVA DE FITNESS: INICIAL vs FINAL")
    print("="*70)
    print(f"Generaciones ejecutadas: {generaciones}\n")
    
    print(f"{'Métrica':<20} {'Inicial':>15} {'Final':>15} {'Mejora':>15}")
    print("-"*70)
    
    mejor_ini, prom_ini, peor_ini = fitness_inicial
    mejor_fin, prom_fin, peor_fin = fitness_final
    
    print(f"{'Mejor Fitness':<20} {mejor_ini:>15.4f} {mejor_fin:>15.4f} "
          f"{(mejor_fin - mejor_ini):>+15.4f}")
    print(f"{'Fitness Promedio':<20} {prom_ini:>15.4f} {prom_fin:>15.4f} "
          f"{(prom_fin - prom_ini):>+15.4f}")
    print(f"{'Peor Fitness':<20} {peor_ini:>15.4f} {peor_fin:>15.4f} "
          f"{(peor_fin - peor_ini):>+15.4f}")
    
    print("="*70)
    
    # Análisis
    print("\nANÁLISIS:")
    mejora_mejor = ((mejor_fin - mejor_ini) / abs(mejor_ini) * 100) if mejor_ini != 0 else 0
    mejora_promedio = ((prom_fin - prom_ini) / abs(prom_ini) * 100) if prom_ini != 0 else 0
    
    print(f"  • Mejora en mejor fitness: {mejora_mejor:+.2f}%")
    print(f"  • Mejora en fitness promedio: {mejora_promedio:+.2f}%")
    
    if mejor_fin > 0.9:
        print("  • ✅ Excelente: Fitness muy cercano al óptimo")
    elif mejor_fin > 0.7:
        print("  • ✓ Bueno: Fitness aceptable con margen de mejora")
    else:
        print("  • ⚠ Regular: Considerar más generaciones o ajustar parámetros")
    
    print("="*70 + "\n")


def exportar_horario_csv(horario: Horario, filename: str) -> None:
    """
    Exporta un horario a un archivo CSV.
    
    Args:
        horario (Horario): Horario a exportar
        filename (str): Nombre del archivo de salida
    """
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Materia', 'Profesor', 'Aula', 'Día', 'Hora Inicio', 'Hora Fin', 'Duración']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for asig in horario.asignaciones:
            writer.writerow({
                'Materia': asig.clase.materia.nombre,
                'Profesor': asig.clase.profesor.nombre,
                'Aula': asig.aula.id,
                'Día': asig.dia,
                'Hora Inicio': f"{asig.hora_inicio:02d}:00",
                'Hora Fin': f"{asig.hora_fin:02d}:00",
                'Duración': f"{asig.clase.duracion}h"
            })
    
    print(f"Horario exportado a: {filename}")


def mostrar_estadisticas_horario(horario: Horario) -> None:
    """
    Muestra estadísticas detalladas de un horario.
    
    Args:
        horario (Horario): Horario a analizar
    """
    print("\n" + "="*70)
    print("ESTADÍSTICAS DEL HORARIO")
    print("="*70)
    
    # Contar violaciones
    violaciones_duras = horario._evaluar_restricciones_duras()
    calidad_blanda = horario._evaluar_restricciones_blandas()
    
    print(f"Fitness total: {horario.fitness:.4f}")
    print(f"Violaciones de restricciones duras: {violaciones_duras}")
    print(f"Calidad de restricciones blandas: {calidad_blanda:.4f}")
    
    # Clases por día
    print("\nDistribución de clases por día:")
    clases_por_dia = {}
    for dia in horario.dias_semana:
        clases_por_dia[dia] = sum(1 for asig in horario.asignaciones if asig.dia == dia)
        print(f"  {dia}: {clases_por_dia[dia]} clases")
    
    # Uso de aulas
    print("\nUso de aulas:")
    aulas_usadas = set(asig.aula.id for asig in horario.asignaciones)
    print(f"  Aulas utilizadas: {len(aulas_usadas)} de {len(horario.aulas)}")
    
    print("="*70 + "\n")
