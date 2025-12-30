"""
Modelos de datos para el sistema de optimización de horarios académicos.

Este módulo define las clases fundamentales que representan los elementos
del sistema: materias, profesores, aulas, clases y asignaciones.

Autor: El mejor grupo de computacion emergente
Fecha: 2025-12-30
"""

from typing import Dict, List
from dataclasses import dataclass


@dataclass
class Materia:
    """
    Representa una materia académica.
    
    Attributes:
        id (str): Identificador único de la materia
        nombre (str): Nombre descriptivo de la materia
    """
    id: str
    nombre: str
    
    def __repr__(self) -> str:
        return f"Materia({self.id}: {self.nombre})"


@dataclass
class Profesor:
    """
    Representa un profesor con su disponibilidad horaria.
    
    Attributes:
        id (str): Identificador único del profesor
        nombre (str): Nombre completo del profesor
        disponibilidad_horaria (Dict[str, List[int]]): Diccionario con días como claves
            y listas de horas disponibles como valores. Ejemplo:
            {"Lunes": [8, 9, 10, 11, 14, 15], "Martes": [8, 9, 10]}
    """
    id: str
    nombre: str
    disponibilidad_horaria: Dict[str, List[int]]
    
    def esta_disponible(self, dia: str, hora: int) -> bool:
        """
        Verifica si el profesor está disponible en un día y hora específicos.
        
        Args:
            dia (str): Día de la semana
            hora (int): Hora del día (0-23)
        
        Returns:
            bool: True si está disponible, False en caso contrario
        """
        return dia in self.disponibilidad_horaria and hora in self.disponibilidad_horaria[dia]
    
    def __repr__(self) -> str:
        return f"Profesor({self.id}: {self.nombre})"


@dataclass
class Aula:
    """
    Representa un aula o salón de clases.
    
    Attributes:
        id (str): Identificador único del aula
        capacidad (int): Capacidad máxima de estudiantes
        tipo (str): Tipo de aula (ej: "Laboratorio", "Teórica", "Auditorio")
    """
    id: str
    capacidad: int
    tipo: str
    
    def __repr__(self) -> str:
        return f"Aula({self.id}: {self.tipo}, cap={self.capacidad})"


@dataclass
class Clase:
    """
    Representa una clase que debe ser programada.
    
    Una clase es la combinación de una materia, un profesor y una duración.
    
    Attributes:
        materia (Materia): Materia a impartir
        profesor (Profesor): Profesor asignado
        duracion (int): Duración de la clase en horas
    """
    materia: Materia
    profesor: Profesor
    duracion: int
    
    def __repr__(self) -> str:
        return f"Clase({self.materia.nombre} - {self.profesor.nombre}, {self.duracion}h)"


@dataclass
class Asignacion:
    """
    Representa la asignación de una clase a un aula en un horario específico.
    
    Esta es la unidad básica del cromosoma en el algoritmo genético.
    
    Attributes:
        clase (Clase): Clase a asignar
        aula (Aula): Aula asignada
        dia (str): Día de la semana
        hora_inicio (int): Hora de inicio (0-23)
    """
    clase: Clase
    aula: Aula
    dia: str
    hora_inicio: int
    
    @property
    def hora_fin(self) -> int:
        """
        Calcula la hora de finalización de la asignación.
        
        Returns:
            int: Hora de finalización
        """
        return self.hora_inicio + self.clase.duracion
    
    def se_solapa_con(self, otra: 'Asignacion') -> bool:
        """
        Verifica si esta asignación se solapa temporalmente con otra.
        
        Dos asignaciones se solapan si son el mismo día y sus rangos horarios
        se intersectan.
        
        Args:
            otra (Asignacion): Otra asignación a comparar
        
        Returns:
            bool: True si hay solapamiento, False en caso contrario
        """
        if self.dia != otra.dia:
            return False
        
        # Verificar intersección de rangos horarios
        return not (self.hora_fin <= otra.hora_inicio or otra.hora_fin <= self.hora_inicio)
    
    def __repr__(self) -> str:
        return (f"Asignacion({self.clase.materia.nombre} - {self.dia} "
                f"{self.hora_inicio:02d}:00-{self.hora_fin:02d}:00 en {self.aula.id})")
