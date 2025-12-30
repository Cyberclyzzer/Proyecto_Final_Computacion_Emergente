"""
Clase Horario - Representa un individuo en el algoritmo genético.

Este módulo implementa la clase Horario que encapsula una solución candidata
(conjunto de asignaciones) y proporciona métodos para evaluación de fitness,
inicialización heurística y validación de restricciones.

Autor: El mejor grupo de computacion emergente
Fecha: 2025-12-30
"""

from typing import List, Tuple, Set, Dict
import random
import copy
from models import Clase, Aula, Asignacion, Profesor


class Horario:
    """
    Representa un horario completo (individuo en el algoritmo genético).
    
    Un horario es una colección de asignaciones que mapean clases a aulas
    y franjas horarias específicas.
    
    Attributes:
        clases (List[Clase]): Lista de clases a programar
        aulas (List[Aula]): Lista de aulas disponibles
        asignaciones (List[Asignacion]): Lista de asignaciones del horario
        fitness (float): Valor de fitness calculado
        dias_semana (List[str]): Días de la semana laborables
        horas_disponibles (List[int]): Horas disponibles para clases
    """
    
    DIAS_SEMANA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]
    HORAS_DISPONIBLES = list(range(7, 20))  # 7:00 AM a 7:00 PM
    
    def __init__(self, clases: List[Clase], aulas: List[Aula], usar_heuristica: bool = True):
        """
        Inicializa un horario.
        
        Args:
            clases (List[Clase]): Clases a programar
            aulas (List[Aula]): Aulas disponibles
            usar_heuristica (bool): Si True, usa inicialización heurística; 
                                   si False, usa inicialización aleatoria
        """
        self.clases: List[Clase] = clases
        self.aulas: List[Aula] = aulas
        self.asignaciones: List[Asignacion] = []
        self.fitness: float = 0.0
        self.dias_semana: List[str] = Horario.DIAS_SEMANA
        self.horas_disponibles: List[int] = Horario.HORAS_DISPONIBLES
        
        if usar_heuristica:
            self.inicializacion_heuristica()
        else:
            self._inicializacion_aleatoria()
        
        self.calcular_fitness()
    
    def inicializacion_heuristica(self) -> None:
        """
        Inicializa el horario usando un algoritmo Greedy (heurística).
        
        Este método intenta asignar cada clase a la primera franja horaria
        y aula disponible que no genere conflictos, priorizando:
        1. Disponibilidad del profesor
        2. Ausencia de conflictos de aula
        3. Ausencia de conflictos de profesor
        
        Esto genera una población inicial de mejor calidad que la aleatoria,
        acelerando la convergencia del algoritmo genético.
        """
        self.asignaciones = []
        
        for clase in self.clases:
            asignado = False
            
            # Intentar asignar en orden de días y horas
            for dia in self.dias_semana:
                if asignado:
                    break
                
                for hora in self.horas_disponibles:
                    if asignado:
                        break
                    
                    # Verificar que la clase no se extienda más allá del horario
                    if hora + clase.duracion > max(self.horas_disponibles) + 1:
                        continue
                    
                    # Verificar disponibilidad del profesor
                    if not self._profesor_disponible(clase.profesor, dia, hora, clase.duracion):
                        continue
                    
                    # Intentar con cada aula
                    for aula in self.aulas:
                        asignacion_candidata = Asignacion(
                            clase=clase,
                            aula=aula,
                            dia=dia,
                            hora_inicio=hora
                        )
                        
                        # Verificar que no haya conflictos
                        if not self._tiene_conflictos(asignacion_candidata):
                            self.asignaciones.append(asignacion_candidata)
                            asignado = True
                            break
            
            # Si no se pudo asignar con heurística, asignar aleatoriamente
            if not asignado:
                self._asignar_aleatoriamente(clase)
    
    def _inicializacion_aleatoria(self) -> None:
        """
        Inicializa el horario de forma completamente aleatoria.
        
        Útil para comparar el rendimiento de la inicialización heurística.
        """
        self.asignaciones = []
        for clase in self.clases:
            self._asignar_aleatoriamente(clase)
    
    def _asignar_aleatoriamente(self, clase: Clase) -> None:
        """
        Asigna una clase a un día, hora y aula aleatorios.
        
        Args:
            clase (Clase): Clase a asignar
        """
        dia = random.choice(self.dias_semana)
        hora = random.choice([h for h in self.horas_disponibles 
                            if h + clase.duracion <= max(self.horas_disponibles) + 1])
        aula = random.choice(self.aulas)
        
        asignacion = Asignacion(
            clase=clase,
            aula=aula,
            dia=dia,
            hora_inicio=hora
        )
        self.asignaciones.append(asignacion)
    
    def _profesor_disponible(self, profesor: Profesor, dia: str, hora_inicio: int, duracion: int) -> bool:
        """
        Verifica si un profesor está disponible en un rango horario.
        
        Args:
            profesor (Profesor): Profesor a verificar
            dia (str): Día de la semana
            hora_inicio (int): Hora de inicio
            duracion (int): Duración en horas
        
        Returns:
            bool: True si está disponible todo el rango, False en caso contrario
        """
        for hora in range(hora_inicio, hora_inicio + duracion):
            if not profesor.esta_disponible(dia, hora):
                return False
        return True
    
    def _tiene_conflictos(self, asignacion_nueva: Asignacion) -> bool:
        """
        Verifica si una asignación genera conflictos con las existentes.
        
        Args:
            asignacion_nueva (Asignacion): Asignación a verificar
        
        Returns:
            bool: True si hay conflictos, False en caso contrario
        """
        for asig_existente in self.asignaciones:
            if self._tiene_conflicto_aula(asignacion_nueva, asig_existente):
                return True
            if self._tiene_conflicto_profesor(asignacion_nueva, asig_existente):
                return True
        return False
    
    def calcular_fitness(self) -> float:
        """
        Calcula el fitness total del horario.
        
        El fitness se compone de:
        1. Penalizaciones por restricciones duras (conflictos)
        2. Evaluación de restricciones blandas (calidad difusa)
        
        Un fitness más alto indica un mejor horario.
        
        Returns:
            float: Valor de fitness calculado
        """
        # Evaluar restricciones duras (penalizaciones negativas)
        penalizacion_dura = self._evaluar_restricciones_duras()
        
        # Evaluar restricciones blandas (calidad 0-1)
        calidad_blanda = self._evaluar_restricciones_blandas()
        
        # Fitness = calidad blanda - penalizaciones duras
        # Un horario perfecto tiene penalizacion_dura = 0 y calidad_blanda = 1.0
        self.fitness = calidad_blanda - penalizacion_dura
        
        return self.fitness
    
    def _evaluar_restricciones_duras(self) -> int:
        """
        Evalúa las restricciones duras y retorna el número de violaciones.
        
        Restricciones duras:
        - Sin solapamiento de aulas
        - Sin solapamiento de profesores
        - Respetar disponibilidad de profesores
        
        Returns:
            int: Número de violaciones (0 = sin violaciones)
        """
        violaciones = 0
        
        # Verificar conflictos entre todas las asignaciones
        for i, asig1 in enumerate(self.asignaciones):
            for asig2 in self.asignaciones[i+1:]:
                # Conflicto de aula
                if self._tiene_conflicto_aula(asig1, asig2):
                    violaciones += 1
                
                # Conflicto de profesor
                if self._tiene_conflicto_profesor(asig1, asig2):
                    violaciones += 1
        
        # Verificar disponibilidad de profesores
        for asig in self.asignaciones:
            if not self._profesor_disponible(
                asig.clase.profesor, 
                asig.dia, 
                asig.hora_inicio, 
                asig.clase.duracion
            ):
                violaciones += 1
        
        return violaciones
    
    def _evaluar_restricciones_blandas(self) -> float:
        """
        Evalúa las restricciones blandas usando lógica difusa.
        
        Retorna un valor entre 0 y 1 que representa la calidad del horario:
        - 1.0 = horario ideal
        - 0.0 = horario muy deficiente
        
        Factores evaluados:
        - Minimizar huecos entre clases
        - Evitar clases muy tarde
        - Distribución equilibrada de carga por día
        
        Returns:
            float: Calidad del horario (0.0 - 1.0)
        """
        if not self.asignaciones:
            return 0.0
        
        # Factor 1: Penalizar huecos entre clases (por profesor)
        factor_huecos = self._calcular_factor_huecos()
        
        # Factor 2: Penalizar clases muy tarde
        factor_horario = self._calcular_factor_horario()
        
        # Factor 3: Distribución equilibrada de carga
        factor_distribucion = self._calcular_factor_distribucion()
        
        # Promedio ponderado de los factores
        calidad = (0.4 * factor_huecos + 
                  0.3 * factor_horario + 
                  0.3 * factor_distribucion)
        
        return calidad
    
    def _calcular_factor_huecos(self) -> float:
        """
        Calcula un factor de calidad basado en los huecos entre clases.
        
        Returns:
            float: Factor de calidad (0.0 - 1.0)
        """
        # Agrupar asignaciones por profesor y día
        asignaciones_por_profesor_dia: Dict[Tuple[str, str], List[Asignacion]] = {}
        
        for asig in self.asignaciones:
            clave = (asig.clase.profesor.id, asig.dia)
            if clave not in asignaciones_por_profesor_dia:
                asignaciones_por_profesor_dia[clave] = []
            asignaciones_por_profesor_dia[clave].append(asig)
        
        total_huecos = 0
        total_dias_con_clases = len(asignaciones_por_profesor_dia)
        
        if total_dias_con_clases == 0:
            return 1.0
        
        # Calcular huecos para cada profesor en cada día
        for asignaciones_dia in asignaciones_por_profesor_dia.values():
            if len(asignaciones_dia) < 2:
                continue
            
            # Ordenar por hora de inicio
            asignaciones_ordenadas = sorted(asignaciones_dia, key=lambda a: a.hora_inicio)
            
            # Contar horas de hueco
            for i in range(len(asignaciones_ordenadas) - 1):
                hora_fin_actual = asignaciones_ordenadas[i].hora_fin
                hora_inicio_siguiente = asignaciones_ordenadas[i + 1].hora_inicio
                hueco = hora_inicio_siguiente - hora_fin_actual
                if hueco > 0:
                    total_huecos += hueco
        
        # Normalizar: menos huecos = mejor calidad
        # Asumimos que más de 10 horas de huecos totales es muy malo
        factor = max(0.0, 1.0 - (total_huecos / 10.0))
        return factor
    
    def _calcular_factor_horario(self) -> float:
        """
        Calcula un factor de calidad basado en el horario de las clases.
        
        Penaliza clases que terminan muy tarde.
        
        Returns:
            float: Factor de calidad (0.0 - 1.0)
        """
        if not self.asignaciones:
            return 1.0
        
        penalizacion = 0.0
        
        for asig in self.asignaciones:
            # Penalizar clases que terminan después de las 18:00
            if asig.hora_fin > 18:
                penalizacion += (asig.hora_fin - 18) * 0.1
        
        # Normalizar
        factor = max(0.0, 1.0 - (penalizacion / len(self.asignaciones)))
        return factor
    
    def _calcular_factor_distribucion(self) -> float:
        """
        Calcula un factor de calidad basado en la distribución de clases por día.
        
        Penaliza días con demasiadas clases o muy pocas.
        
        Returns:
            float: Factor de calidad (0.0 - 1.0)
        """
        # Contar clases por día
        clases_por_dia: Dict[str, int] = {dia: 0 for dia in self.dias_semana}
        
        for asig in self.asignaciones:
            clases_por_dia[asig.dia] += 1
        
        # Calcular promedio y desviación
        valores = list(clases_por_dia.values())
        if not valores:
            return 1.0
        
        promedio = sum(valores) / len(valores)
        
        # Calcular desviación absoluta promedio
        desviacion = sum(abs(v - promedio) for v in valores) / len(valores)
        
        # Normalizar: menos desviación = mejor distribución
        factor = max(0.0, 1.0 - (desviacion / (promedio + 1)))
        return factor
    
    def _tiene_conflicto_aula(self, asig1: Asignacion, asig2: Asignacion) -> bool:
        """
        Verifica si dos asignaciones tienen conflicto de aula.
        
        Args:
            asig1 (Asignacion): Primera asignación
            asig2 (Asignacion): Segunda asignación
        
        Returns:
            bool: True si hay conflicto, False en caso contrario
        """
        return asig1.aula.id == asig2.aula.id and asig1.se_solapa_con(asig2)
    
    def _tiene_conflicto_profesor(self, asig1: Asignacion, asig2: Asignacion) -> bool:
        """
        Verifica si dos asignaciones tienen conflicto de profesor.
        
        Args:
            asig1 (Asignacion): Primera asignación
            asig2 (Asignacion): Segunda asignación
        
        Returns:
            bool: True si hay conflicto, False en caso contrario
        """
        return (asig1.clase.profesor.id == asig2.clase.profesor.id and 
                asig1.se_solapa_con(asig2))
    
    def copy(self) -> 'Horario':
        """
        Crea una copia profunda del horario.
        
        Returns:
            Horario: Nueva instancia con los mismos datos
        """
        nuevo_horario = Horario.__new__(Horario)
        nuevo_horario.clases = self.clases
        nuevo_horario.aulas = self.aulas
        nuevo_horario.asignaciones = [copy.copy(asig) for asig in self.asignaciones]
        nuevo_horario.fitness = self.fitness
        nuevo_horario.dias_semana = self.dias_semana
        nuevo_horario.horas_disponibles = self.horas_disponibles
        return nuevo_horario
    
    def __repr__(self) -> str:
        return f"Horario(asignaciones={len(self.asignaciones)}, fitness={self.fitness:.3f})"
