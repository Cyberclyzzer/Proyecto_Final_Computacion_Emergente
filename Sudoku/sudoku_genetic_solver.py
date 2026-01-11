"""
Sistema de Resolución de Sudoku mediante Algoritmos Genéticos

Este módulo implementa un solver completo de Sudoku utilizando Algoritmos Genéticos
con una representación basada en bloques 3x3 para optimizar el espacio de búsqueda.

Autor: El mejor grupo de computacion emergente
Fecha: 2025-12-30
"""

import numpy as np
from typing import List, Tuple, Optional
import copy


class SudokuIndividual:
    """
    Representa un individuo (solución candidata) en el algoritmo genético.
    
    El tablero se representa como una matriz 9x9 donde cada bloque 3x3 contiene
    los números del 1 al 9 sin repetir, garantizando que la restricción de bloques
    siempre se cumpla.
    
    Attributes:
        grid (np.ndarray): Matriz 9x9 representando el estado actual del Sudoku
        fixed_cells (np.ndarray): Máscara booleana 9x9 indicando celdas fijas (True) vs modificables (False)
        fitness (int): Número total de colisiones en filas y columnas (objetivo: 0)
    """
    
    def __init__(self, problem: np.ndarray):
        """
        Inicializa un individuo con el problema de Sudoku dado.
        
        Args:
            problem (np.ndarray): Matriz 9x9 con el Sudoku original (0 = celda vacía)
        """
        self.grid: np.ndarray = problem.copy()
        self.fixed_cells: np.ndarray = (problem != 0)
        self.fitness: int = 0
        self._initialize_blocks()
        self.calculate_fitness()
    
    def _initialize_blocks(self) -> None:
        """
        Llena cada bloque 3x3 con los números del 1 al 9 sin repetir,
        respetando las celdas fijas del problema original.
        
        Esta inicialización garantiza que cada bloque 3x3 siempre cumpla
        la restricción de Sudoku, reduciendo el espacio de búsqueda.
        """
        for block_row in range(3):
            for block_col in range(3):
                # Calcular las coordenadas del bloque 3x3
                start_row = block_row * 3
                start_col = block_col * 3
                
                # Extraer el bloque actual
                block = self.grid[start_row:start_row+3, start_col:start_col+3]
                fixed_block = self.fixed_cells[start_row:start_row+3, start_col:start_col+3]
                
                # Obtener números ya presentes (fijos) en el bloque
                fixed_numbers = set(block[fixed_block].flatten())
                
                # Obtener números faltantes
                all_numbers = set(range(1, 10))
                missing_numbers = list(all_numbers - fixed_numbers)
                
                # Mezclar aleatoriamente los números faltantes
                np.random.shuffle(missing_numbers)
                
                # Llenar las celdas vacías del bloque
                missing_idx = 0
                for i in range(3):
                    for j in range(3):
                        if not fixed_block[i, j]:
                            block[i, j] = missing_numbers[missing_idx]
                            missing_idx += 1
                
                # Actualizar el grid con el bloque modificado
                self.grid[start_row:start_row+3, start_col:start_col+3] = block
    
    def calculate_fitness(self) -> int:
        """
        Calcula el fitness del individuo contando las colisiones en filas y columnas.
        
        El fitness es el número total de duplicados en todas las filas y columnas.
        Un fitness de 0 indica una solución válida.
        
        Returns:
            int: Número total de colisiones (menor es mejor)
        """
        collisions = 0
        
        # Contar colisiones en filas
        for row in range(9):
            collisions += self._count_collisions(self.grid[row, :])
        
        # Contar colisiones en columnas
        for col in range(9):
            collisions += self._count_collisions(self.grid[:, col])
        
        self.fitness = collisions
        return self.fitness
    
    def _count_collisions(self, array: np.ndarray) -> int:
        """
        Cuenta el número de duplicados en un array.
        
        Args:
            array (np.ndarray): Array de números a verificar
        
        Returns:
            int: Número de elementos duplicados
        """
        unique, counts = np.unique(array, return_counts=True)
        # Sumar (count - 1) para cada número que aparece más de una vez
        collisions = sum(count - 1 for count in counts if count > 1)
        return collisions
    
    def copy(self) -> 'SudokuIndividual':
        """
        Crea una copia profunda del individuo.
        
        Returns:
            SudokuIndividual: Nueva instancia con los mismos datos
        """
        new_individual = SudokuIndividual.__new__(SudokuIndividual)
        new_individual.grid = self.grid.copy()
        new_individual.fixed_cells = self.fixed_cells.copy()
        new_individual.fitness = self.fitness
        return new_individual


class SudokuSolver:
    """
    Implementa el algoritmo genético para resolver Sudokus.
    
    Utiliza selección por torneo, cruce de bloques completos, mutación intra-bloque
    y elitismo para evolucionar una población hacia la solución óptima.
    
    Attributes:
        problem (np.ndarray): Sudoku original a resolver
        population_size (int): Tamaño de la población
        mutation_rate (float): Probabilidad de mutación (0.0 - 1.0)
        crossover_rate (float): Probabilidad de cruce (0.0 - 1.0)
        elitism_rate (float): Porcentaje de élite a preservar (0.0 - 1.0)
        tournament_size (int): Tamaño del torneo para selección
        population (List[SudokuIndividual]): Población actual
        best_individual (SudokuIndividual): Mejor individuo encontrado
        generation (int): Contador de generaciones
    """
    
    def __init__(
        self,
        problem: np.ndarray,
        population_size: int = 1000,
        mutation_rate: float = 0.3,
        crossover_rate: float = 0.9,
        elitism_rate: float = 0.05,
        tournament_size: int = 5
    ):
        """
        Inicializa el solver con los parámetros del algoritmo genético.
        
        Args:
            problem (np.ndarray): Matriz 9x9 con el Sudoku a resolver (0 = celda vacía)
            population_size (int): Tamaño de la población (default: 1000)
            mutation_rate (float): Probabilidad de mutación (default: 0.3)
            crossover_rate (float): Probabilidad de cruce (default: 0.9)
            elitism_rate (float): Porcentaje de élite (default: 0.05)
            tournament_size (int): Tamaño del torneo (default: 5)
        """
        self.problem: np.ndarray = problem
        self.population_size: int = population_size
        self.mutation_rate: float = mutation_rate
        self.crossover_rate: float = crossover_rate
        self.elitism_rate: float = elitism_rate
        self.tournament_size: int = tournament_size
        self.population: List[SudokuIndividual] = []
        self.best_individual: Optional[SudokuIndividual] = None
        self.generation: int = 0
        self.fitness_history: List[int] = []
    
    def initialize_population(self) -> None:
        """
        Crea la población inicial de individuos aleatorios.
        
        Cada individuo se inicializa con bloques 3x3 completos y válidos.
        """
        self.population = [
            SudokuIndividual(self.problem)
            for _ in range(self.population_size)
        ]
        
        # Encontrar el mejor individuo inicial
        self.population.sort(key=lambda ind: ind.fitness)
        self.best_individual = self.population[0].copy()
        # Registrar fitness inicial
        self.fitness_history = [self.best_individual.fitness]
    
    def tournament_selection(self) -> SudokuIndividual:
        """
        Selecciona un individuo mediante selección por torneo.
        
        Elige aleatoriamente tournament_size individuos y retorna el mejor.
        
        Returns:
            SudokuIndividual: Individuo ganador del torneo
        """
        tournament = np.random.choice(self.population, size=self.tournament_size, replace=False)
        winner = min(tournament, key=lambda ind: ind.fitness)
        return winner
    
    def crossover(self, parent1: SudokuIndividual, parent2: SudokuIndividual) -> SudokuIndividual:
        """
        Realiza el cruce entre dos padres intercambiando bloques 3x3 completos.
        
        Selecciona aleatoriamente algunos de los 9 bloques del padre1 y el resto del padre2,
        garantizando que cada bloque mantenga su integridad (números 1-9 sin repetir).
        
        Args:
            parent1 (SudokuIndividual): Primer padre
            parent2 (SudokuIndividual): Segundo padre
        
        Returns:
            SudokuIndividual: Nuevo individuo hijo
        """
        child = parent1.copy()
        
        # Para cada uno de los 9 bloques, decidir aleatoriamente de qué padre tomarlo
        for block_row in range(3):
            for block_col in range(3):
                if np.random.random() < 0.5:
                    # Tomar el bloque del padre2
                    start_row = block_row * 3
                    start_col = block_col * 3
                    
                    # Copiar solo las celdas no fijas
                    for i in range(3):
                        for j in range(3):
                            row, col = start_row + i, start_col + j
                            if not child.fixed_cells[row, col]:
                                child.grid[row, col] = parent2.grid[row, col]
        
        child.calculate_fitness()
        return child
    
    def mutate(self, individual: SudokuIndividual) -> None:
        """
        Muta un individuo intercambiando dos posiciones aleatorias dentro de un bloque 3x3.
        
        Selecciona un bloque al azar y intercambia dos celdas no fijas dentro de ese bloque,
        manteniendo la integridad del bloque (números 1-9 sin repetir).
        
        Args:
            individual (SudokuIndividual): Individuo a mutar (se modifica in-place)
        """
        # Seleccionar un bloque aleatorio
        block_row = np.random.randint(0, 3)
        block_col = np.random.randint(0, 3)
        
        start_row = block_row * 3
        start_col = block_col * 3
        
        # Obtener posiciones no fijas dentro del bloque
        non_fixed_positions = []
        for i in range(3):
            for j in range(3):
                row, col = start_row + i, start_col + j
                if not individual.fixed_cells[row, col]:
                    non_fixed_positions.append((row, col))
        
        # Si hay al menos 2 posiciones no fijas, intercambiarlas
        if len(non_fixed_positions) >= 2:
            pos1, pos2 = np.random.choice(len(non_fixed_positions), size=2, replace=False)
            r1, c1 = non_fixed_positions[pos1]
            r2, c2 = non_fixed_positions[pos2]
            
            # Intercambiar valores
            individual.grid[r1, c1], individual.grid[r2, c2] = \
                individual.grid[r2, c2], individual.grid[r1, c1]
        
        individual.calculate_fitness()
    
    def solve(
        self,
        max_generations: int = 1000,
        target_fitness: int = 0,
        stagnation_limit: int = 50,
        display_interval: int = 10,
        verbose: bool = True
    ) -> SudokuIndividual:
        """
        Ejecuta el algoritmo genético hasta encontrar una solución o alcanzar un criterio de parada.
        
        Args:
            max_generations (int): Número máximo de generaciones a ejecutar.
            target_fitness (int): Fitness objetivo para considerar una solución como perfecta (default: 0).
            stagnation_limit (int): Número de generaciones sin mejora para detenerse (default: 50).
            display_interval (int): Intervalo de generaciones para mostrar el progreso (default: 10).
            verbose (bool): Si es True, imprime información detallada durante la ejecución.
        
        Returns:
            SudokuIndividual: El mejor individuo encontrado.
        """
        if verbose:
            print("\n" + "="*60)
            print("INICIANDO ALGORITMO GENÉTICO PARA SUDOKU")
            print("="*60)
            print(f"Tamaño de población: {self.population_size}")
            print(f"Tasa de mutación: {self.mutation_rate}")
            print(f"Tasa de cruce: {self.crossover_rate}")
            print(f"Elitismo: {self.elitism_rate*100:.1f}%")
            print(f"Tamaño de torneo: {self.tournament_size}")
            print("="*60)
            print("Inicializando población...")

        self.initialize_population()
        
        stagnation_counter = 0
        last_best_fitness = self.best_individual.fitness

        if verbose:
            print(f"Generación {self.generation} | Mejor Fitness: {self.best_individual.fitness}")

        while self.generation < max_generations and self.best_individual.fitness > target_fitness:
            self.evolve_generation()
            self.generation += 1
            
            current_best_fitness = self.best_individual.fitness
            self.fitness_history.append(current_best_fitness)

            if verbose and self.generation % display_interval == 0:
                print(f"Generación {self.generation} | Mejor Fitness: {current_best_fitness}")

            if current_best_fitness < last_best_fitness:
                last_best_fitness = current_best_fitness
                stagnation_counter = 0
            else:
                stagnation_counter += 1

            if stagnation_counter >= stagnation_limit:
                if verbose:
                    print(f"\nDetenido por falta de mejora tras {stagnation_limit} generaciones.")
                break
        
        return self.best_individual

    def evolve_generation(self) -> None:
        """
        Ejecuta una generación completa del algoritmo genético.
        
        Proceso:
        1. Preservar élite
        2. Selección por torneo
        3. Cruce con probabilidad crossover_rate
        4. Mutación con probabilidad mutation_rate
        5. Reemplazo generacional
        """
        # Ordenar población por fitness
        self.population.sort(key=lambda ind: ind.fitness)
        
        # Calcular tamaño de élite
        elite_size = max(1, int(self.population_size * self.elitism_rate))
        
        # Preservar élite
        new_population = [ind.copy() for ind in self.population[:elite_size]]
        
        # Generar el resto de la nueva población
        while len(new_population) < self.population_size:
            # Selección
            parent1 = self.tournament_selection()
            parent2 = self.tournament_selection()
            
            # Cruce
            if np.random.random() < self.crossover_rate:
                child = self.crossover(parent1, parent2)
            else:
                child = parent1.copy()
            
            # Mutación
            if np.random.random() < self.mutation_rate:
                self.mutate(child)
            
            new_population.append(child)
        
        # Reemplazar la población antigua con la nueva
        self.population = new_population
        
        # Actualizar el mejor individuo global
        if self.population[0].fitness < self.best_individual.fitness:
            self.best_individual = self.population[0].copy()


def format_sudoku(grid: np.ndarray) -> str:
    """
    Formatea un tablero de Sudoku para visualización bonita en consola.
    
    Args:
        grid (np.ndarray): Matriz 9x9 del Sudoku
    
    Returns:
        str: Representación formateada del tablero
    """
    formatted_str = ""
    for i in range(9):
        if i % 3 == 0 and i != 0:
            formatted_str += "------+-------+------\n"
        row_str = " | ".join(" ".join(map(str, grid[i, j:j+3])) for j in range(0, 9, 3))
        formatted_str += row_str.replace('0', '.') + "\n"
    return formatted_str


def validate_solution(grid: np.ndarray) -> Tuple[bool, dict]:
    """
    Valida si una solución de Sudoku es correcta y devuelve detalles de los errores.
    
    Verifica que cada fila, columna y bloque 3x3 contenga los números del 1 al 9
    sin repeticiones.
    
    Args:
        grid (np.ndarray): Matriz 9x9 con la solución a validar
    
    Returns:
        Tuple[bool, dict]: Una tupla con:
            - bool: True si la solución es válida, False en caso contrario.
            - dict: Un diccionario con detalles de los errores encontrados.
    """
    errors = {"rows": {}, "cols": {}, "blocks": {}}
    is_valid = True

    # Validar filas
    for i in range(9):
        unique, counts = np.unique(grid[i, :], return_counts=True)
        if len(unique) != 9:
            is_valid = False
            duplicates = unique[counts > 1]
            if duplicates.size > 0:
                errors["rows"][i + 1] = {int(val): int(count) for val, count in zip(unique, counts) if count > 1}

    # Validar columnas
    for j in range(9):
        unique, counts = np.unique(grid[:, j], return_counts=True)
        if len(unique) != 9:
            is_valid = False
            duplicates = unique[counts > 1]
            if duplicates.size > 0:
                errors["cols"][j + 1] = {int(val): int(count) for val, count in zip(unique, counts) if count > 1}

    # Validar bloques 3x3
    for block_row in range(3):
        for block_col in range(3):
            start_row, start_col = block_row * 3, block_col * 3
            block = grid[start_row:start_row+3, start_col:start_col+3]
            if len(np.unique(block)) != 9:
                is_valid = False
                unique, counts = np.unique(block.flatten(), return_counts=True)
                duplicates = unique[counts > 1]
                if duplicates.size > 0:
                    errors["blocks"][block_row * 3 + block_col + 1] = {int(val): int(count) for val, count in zip(unique, counts) if count > 1}
                
    return is_valid, errors


def create_sample_sudoku() -> np.ndarray:
    """
    Crea un Sudoku de ejemplo para pruebas.
    
    Returns:
        np.ndarray: Matriz 9x9 con un Sudoku de dificultad media
    """
    # Sudoku de ejemplo (0 = celda vacía)
    sudoku = np.array([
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
    
    return sudoku
