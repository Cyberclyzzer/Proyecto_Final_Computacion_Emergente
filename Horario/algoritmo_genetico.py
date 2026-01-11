"""
Algoritmo Genético para optimización de horarios académicos.

Este módulo implementa la clase AlgoritmoGenetico que controla el proceso
de evolución, incluyendo selección, cruce, mutación y elitismo.

Autor: El mejor grupo de computacion emergente
Fecha: 2025-12-30
"""

from typing import List, Tuple, Dict
import random
from horario import Horario
from models import Clase, Aula, Asignacion


class AlgoritmoGenetico:
    """
    Controlador del algoritmo genético para optimización de horarios.
    
    Gestiona la evolución de una población de horarios hacia soluciones
    óptimas mediante operadores genéticos.
    
    Attributes:
        clases (List[Clase]): Clases a programar
        aulas (List[Aula]): Aulas disponibles
        population_size (int): Tamaño de la población
        mutation_rate (float): Probabilidad de mutación (0.0 - 1.0)
        crossover_rate (float): Probabilidad de cruce (0.0 - 1.0)
        elitism_rate (float): Porcentaje de élite a preservar (0.0 - 1.0)
        tournament_size (int): Tamaño del torneo para selección
        population (List[Horario]): Población actual
        best_individual (Horario): Mejor individuo encontrado
        generation (int): Contador de generaciones
        fitness_history (List[Tuple[float, float, float]]): Historial (mejor, promedio, peor)
    """
    
    def __init__(
        self,
        clases: List[Clase],
        aulas: List[Aula],
        population_size: int = 100,
        mutation_rate: float = 0.2,
        crossover_rate: float = 0.8,
        elitism_rate: float = 0.1,
        tournament_size: int = 5
    ):
        """
        Inicializa el algoritmo genético.
        
        Args:
            clases (List[Clase]): Clases a programar
            aulas (List[Aula]): Aulas disponibles
            population_size (int): Tamaño de la población (default: 100)
            mutation_rate (float): Probabilidad de mutación (default: 0.2)
            crossover_rate (float): Probabilidad de cruce (default: 0.8)
            elitism_rate (float): Porcentaje de élite (default: 0.1)
            tournament_size (int): Tamaño del torneo (default: 5)
        """
        self.clases: List[Clase] = clases
        self.aulas: List[Aula] = aulas
        self.population_size: int = population_size
        self.mutation_rate: float = mutation_rate
        self.crossover_rate: float = crossover_rate
        self.elitism_rate: float = elitism_rate
        self.tournament_size: int = tournament_size
        self.population: List[Horario] = []
        self.best_individual: Horario = None
        self.generation: int = 0
        self.fitness_history: List[Tuple[float, float, float]] = []
    
    def initialize_population(self) -> None:
        """
        Inicializa la población usando inicialización heurística.
        
        Todos los individuos se crean con el método de inicialización
        heurística para obtener una población inicial de mejor calidad.
        """
        print("Inicializando población con heurística Greedy...")
        self.population = [
            Horario(self.clases, self.aulas, usar_heuristica=True)
            for _ in range(self.population_size)
        ]
        
        # Encontrar el mejor individuo inicial
        self.population.sort(key=lambda h: h.fitness, reverse=True)
        self.best_individual = self.population[0].copy()
        
        # Registrar fitness inicial
        self._registrar_fitness()
        
        print(f"Población inicial creada. Mejor fitness: {self.best_individual.fitness:.4f}")
    
    def tournament_selection(self) -> Horario:
        """
        Selecciona un individuo mediante selección por torneo.
        
        Elige aleatoriamente tournament_size individuos y retorna el mejor.
        
        Returns:
            Horario: Individuo ganador del torneo
        """
        tournament = random.sample(self.population, self.tournament_size)
        winner = max(tournament, key=lambda h: h.fitness)
        return winner
    
    def crossover(self, parent1: Horario, parent2: Horario) -> Horario:
        """
        Realiza el cruce entre dos padres intercambiando bloques de asignaciones.
        
        El cruce se realiza por días: cada día tiene 50% de probabilidad de
        venir de cada padre. Esto preserva la coherencia temporal.
        
        Args:
            parent1 (Horario): Primer padre
            parent2 (Horario): Segundo padre
        
        Returns:
            Horario: Nuevo individuo hijo
        """
        child = parent1.copy()
        
        # Agrupar asignaciones por día
        asignaciones_p1_por_dia: Dict[str, List[Asignacion]] = {dia: [] for dia in Horario.DIAS_SEMANA}
        asignaciones_p2_por_dia: Dict[str, List[Asignacion]] = {dia: [] for dia in Horario.DIAS_SEMANA}
        
        for asig in parent1.asignaciones:
            asignaciones_p1_por_dia[asig.dia].append(asig)
        
        for asig in parent2.asignaciones:
            asignaciones_p2_por_dia[asig.dia].append(asig)
        
        # Construir hijo mezclando días de ambos padres
        child.asignaciones = []
        clases_asignadas = set()
        
        for dia in Horario.DIAS_SEMANA:
            # Elegir de qué padre tomar las asignaciones de este día
            if random.random() < 0.5:
                asignaciones_dia = asignaciones_p1_por_dia[dia]
            else:
                asignaciones_dia = asignaciones_p2_por_dia[dia]
            
            # Agregar asignaciones que no estén duplicadas
            for asig in asignaciones_dia:
                clase_id = id(asig.clase)
                if clase_id not in clases_asignadas:
                    child.asignaciones.append(asig)
                    clases_asignadas.add(clase_id)
        
        # Asignar clases faltantes aleatoriamente
        for clase in self.clases:
            if id(clase) not in clases_asignadas:
                child._asignar_aleatoriamente(clase)
        
        child.calcular_fitness()
        return child
    
    def mutate(self, individual: Horario) -> None:
        """
        Muta un individuo de forma inteligente.
        
        La mutación detecta asignaciones conflictivas y las mueve a nuevas
        franjas horarias/aulas disponibles. Si no hay conflictos, realiza
        una mutación aleatoria.
        
        Args:
            individual (Horario): Individuo a mutar (se modifica in-place)
        """
        if not individual.asignaciones:
            return
        
        # Identificar asignaciones conflictivas
        asignaciones_conflictivas = self._identificar_conflictos(individual)
        
        if asignaciones_conflictivas:
            # Mutación inteligente: mover asignación conflictiva
            asig_a_mutar = random.choice(asignaciones_conflictivas)
            self._mover_asignacion_inteligente(individual, asig_a_mutar)
        else:
            # Mutación aleatoria: cambiar una asignación al azar
            asig_a_mutar = random.choice(individual.asignaciones)
            self._mover_asignacion_aleatoria(individual, asig_a_mutar)
        
        individual.calcular_fitness()
    
    def _identificar_conflictos(self, individual: Horario) -> List[Asignacion]:
        """
        Identifica asignaciones que tienen conflictos.
        
        Args:
            individual (Horario): Horario a analizar
        
        Returns:
            List[Asignacion]: Lista de asignaciones conflictivas
        """
        conflictivas = []
        
        for i, asig1 in enumerate(individual.asignaciones):
            tiene_conflicto = False
            
            for j, asig2 in enumerate(individual.asignaciones):
                if i != j:
                    if individual._tiene_conflicto_aula(asig1, asig2):
                        tiene_conflicto = True
                        break
                    if individual._tiene_conflicto_profesor(asig1, asig2):
                        tiene_conflicto = True
                        break
            
            if tiene_conflicto:
                conflictivas.append(asig1)
        
        return conflictivas
    
    def _mover_asignacion_inteligente(self, individual: Horario, asignacion: Asignacion) -> None:
        """
        Mueve una asignación a una nueva franja horaria/aula sin conflictos.
        
        Args:
            individual (Horario): Horario a modificar
            asignacion (Asignacion): Asignación a mover
        """
        # Remover la asignación actual
        individual.asignaciones.remove(asignacion)
        
        # Intentar encontrar una nueva posición sin conflictos
        intentos = 0
        max_intentos = 50
        
        while intentos < max_intentos:
            # Generar nueva posición aleatoria
            nuevo_dia = random.choice(individual.dias_semana)
            horas_validas = [h for h in individual.horas_disponibles 
                           if h + asignacion.clase.duracion <= max(individual.horas_disponibles) + 1]
            
            if not horas_validas:
                intentos += 1
                continue
            
            nueva_hora = random.choice(horas_validas)
            nueva_aula = random.choice(individual.aulas)
            
            nueva_asignacion = Asignacion(
                clase=asignacion.clase,
                aula=nueva_aula,
                dia=nuevo_dia,
                hora_inicio=nueva_hora
            )
            
            # Verificar si la nueva posición no genera conflictos
            if not individual._tiene_conflictos(nueva_asignacion):
                individual.asignaciones.append(nueva_asignacion)
                return
            
            intentos += 1
        
        # Si no se encontró posición sin conflictos, usar la nueva de todos modos
        individual.asignaciones.append(nueva_asignacion)
    
    def _mover_asignacion_aleatoria(self, individual: Horario, asignacion: Asignacion) -> None:
        """
        Mueve una asignación a una posición completamente aleatoria.
        
        Args:
            individual (Horario): Horario a modificar
            asignacion (Asignacion): Asignación a mover
        """
        individual.asignaciones.remove(asignacion)
        
        nuevo_dia = random.choice(individual.dias_semana)
        horas_validas = [h for h in individual.horas_disponibles 
                       if h + asignacion.clase.duracion <= max(individual.horas_disponibles) + 1]
        nueva_hora = random.choice(horas_validas) if horas_validas else individual.horas_disponibles[0]
        nueva_aula = random.choice(individual.aulas)
        
        nueva_asignacion = Asignacion(
            clase=asignacion.clase,
            aula=nueva_aula,
            dia=nuevo_dia,
            hora_inicio=nueva_hora
        )
        
        individual.asignaciones.append(nueva_asignacion)
    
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
        self.population.sort(key=lambda h: h.fitness, reverse=True)
        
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
            if random.random() < self.crossover_rate:
                child = self.crossover(parent1, parent2)
            else:
                child = parent1.copy()
            
            # Mutación
            if random.random() < self.mutation_rate:
                self.mutate(child)
            
            new_population.append(child)
        
        # Reemplazar población
        self.population = new_population
        
        # Actualizar mejor individuo
        self.population.sort(key=lambda h: h.fitness, reverse=True)
        if self.population[0].fitness > self.best_individual.fitness:
            self.best_individual = self.population[0].copy()
        
        self.generation += 1
        self._registrar_fitness()
    
    def _registrar_fitness(self) -> None:
        """
        Registra las estadísticas de fitness de la generación actual.
        """
        fitness_values = [ind.fitness for ind in self.population]
        mejor = max(fitness_values)
        promedio = sum(fitness_values) / len(fitness_values)
        peor = min(fitness_values)
        
        self.fitness_history.append((mejor, promedio, peor))
    
    def solve(
        self,
        max_generations: int = 1000,
        target_fitness: float = 1.0,
        display_interval: int = 50
    ) -> Horario:
        """
        Ejecuta el algoritmo genético hasta encontrar una solución o alcanzar el límite.
        
        Args:
            max_generations (int): Número máximo de generaciones (default: 1000)
            target_fitness (float): Fitness objetivo para detener (default: 1.0)
            display_interval (int): Intervalo para mostrar progreso (default: 50)
        
        Returns:
            Horario: Mejor horario encontrado
        """
        print("\n" + "="*70)
        print("ALGORITMO GENÉTICO - OPTIMIZACIÓN DE HORARIOS ACADÉMICOS")
        print("="*70)
        print(f"Tamaño de población: {self.population_size}")
        print(f"Tasa de mutación: {self.mutation_rate}")
        print(f"Tasa de cruce: {self.crossover_rate}")
        print(f"Elitismo: {self.elitism_rate*100:.1f}%")
        print(f"Tamaño de torneo: {self.tournament_size}")
        print("="*70 + "\n")
        
        # Inicializar población
        self.initialize_population()
        
        # Loop de evolución
        print("\nEvolucionando...\n")
        while self.generation < max_generations and self.best_individual.fitness < target_fitness:
            self.evolve_generation()
            
            # Mostrar progreso
            if self.generation % display_interval == 0:
                self.display_progress()
        
        # Resultado final
        print("\n" + "="*70)
        if self.best_individual.fitness >= target_fitness:
            print("¡OBJETIVO ALCANZADO!")
        else:
            print("LÍMITE DE GENERACIONES ALCANZADO")
        print("="*70)
        print(f"Generaciones totales: {self.generation}")
        print(f"Fitness final: {self.best_individual.fitness:.4f}")
        print("="*70 + "\n")
        
        return self.best_individual
    
    def display_progress(self) -> None:
        """
        Muestra el progreso de la generación actual en consola.
        """
        if self.fitness_history:
            mejor, promedio, peor = self.fitness_history[-1]
            print(f"Gen {self.generation:4d} | Mejor: {mejor:7.4f} | "
                  f"Promedio: {promedio:7.4f} | Peor: {peor:7.4f}")
    
    def get_fitness_statistics(self) -> Dict[str, any]:
        """
        Obtiene estadísticas del proceso de evolución.
        
        Returns:
            Dict: Diccionario con estadísticas
        """
        if not self.fitness_history:
            return {}
        
        fitness_inicial = self.fitness_history[0]
        fitness_final = self.fitness_history[-1]
        
        return {
            'generaciones': self.generation,
            'fitness_inicial_mejor': fitness_inicial[0],
            'fitness_inicial_promedio': fitness_inicial[1],
            'fitness_inicial_peor': fitness_inicial[2],
            'fitness_final_mejor': fitness_final[0],
            'fitness_final_promedio': fitness_final[1],
            'fitness_final_peor': fitness_final[2],
            'mejora_mejor': fitness_final[0] - fitness_inicial[0],
            'mejora_promedio': fitness_final[1] - fitness_inicial[1],
            'historial': self.fitness_history
        }
