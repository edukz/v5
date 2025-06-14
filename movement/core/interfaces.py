"""
Interfaces abstratas para o sistema de movimento.
Seguindo o princípio de Inversão de Dependência (DIP) do SOLID.
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional, Set, Any


class IPathfinder(ABC):
    """Interface para algoritmos de pathfinding."""
    
    @abstractmethod
    def find_path(self, start: Tuple[int, int], goal: Tuple[int, int], 
                  obstacles: Set[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """
        Encontra um caminho do ponto inicial ao objetivo.
        
        Args:
            start: Posição inicial (x, y)
            goal: Posição objetivo (x, y)
            obstacles: Conjunto de posições bloqueadas
            
        Returns:
            Lista de posições representando o caminho, ou lista vazia se não houver caminho
        """
        pass
    
    @abstractmethod
    def get_algorithm_name(self) -> str:
        """Retorna o nome do algoritmo utilizado."""
        pass


class IPathCache(ABC):
    """Interface para cache de caminhos."""
    
    @abstractmethod
    def get(self, start: Tuple[int, int], goal: Tuple[int, int], 
            obstacles: Set[Tuple[int, int]]) -> Optional[List[Tuple[int, int]]]:
        """Busca um caminho no cache."""
        pass
    
    @abstractmethod
    def put(self, start: Tuple[int, int], goal: Tuple[int, int], 
            obstacles: Set[Tuple[int, int]], path: List[Tuple[int, int]]) -> None:
        """Armazena um caminho no cache."""
        pass
    
    @abstractmethod
    def invalidate_region(self, center: Tuple[int, int], radius: int) -> None:
        """Invalida caminhos que passam por uma região."""
        pass
    
    @abstractmethod
    def clear(self) -> None:
        """Limpa todo o cache."""
        pass
    
    @abstractmethod
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do cache."""
        pass


class IObstacleTracker(ABC):
    """Interface para rastreamento de obstáculos."""
    
    @abstractmethod
    def add_obstacle(self, position: Tuple[int, int], is_static: bool = False) -> None:
        """Adiciona um obstáculo detectado."""
        pass
    
    @abstractmethod
    def get_all_obstacles(self) -> Set[Tuple[int, int]]:
        """Retorna todos os obstáculos conhecidos."""
        pass
    
    @abstractmethod
    def is_stuck(self, current_position: Tuple[int, int]) -> bool:
        """Detecta se o movimento está travado."""
        pass
    
    @abstractmethod
    def clear_dynamic_obstacles(self) -> None:
        """Remove obstáculos dinâmicos."""
        pass


class IPositionProvider(ABC):
    """Interface para obtenção de posição atual."""
    
    @abstractmethod
    def get_current_position(self) -> Dict[str, int]:
        """
        Obtém a posição atual.
        
        Returns:
            Dicionário com coordenadas {'x': int, 'y': int, 'z': int (opcional)}
        """
        pass
    
    @abstractmethod
    def update_position(self) -> Dict[str, int]:
        """Atualiza e retorna a posição atual."""
        pass


class IInputController(ABC):
    """Interface para controle de entrada (teclado)."""
    
    @abstractmethod
    def press_keys(self, keys: List[str], duration: float = 0.02) -> None:
        """
        Pressiona uma ou mais teclas.
        
        Args:
            keys: Lista de teclas para pressionar ('w', 'a', 's', 'd')
            duration: Tempo em segundos que as teclas ficam pressionadas
        """
        pass
    
    @abstractmethod
    def release_keys(self, keys: List[str]) -> None:
        """Solta as teclas especificadas."""
        pass


class IMovementController(ABC):
    """Interface principal para controle de movimento."""
    
    @abstractmethod
    def move_to(self, target: Dict[str, int]) -> bool:
        """
        Move para a posição alvo.
        
        Args:
            target: Posição alvo {'x': int, 'y': int, 'z': int (opcional)}
            
        Returns:
            True se o movimento foi bem-sucedido
        """
        pass
    
    @abstractmethod
    def move_single_step(self, target: Dict[str, int]) -> bool:
        """
        Move exatamente um passo (1 SQM).
        
        Args:
            target: Posição alvo adjacente
            
        Returns:
            True se o movimento foi bem-sucedido
        """
        pass
    
    @abstractmethod
    def stop(self) -> None:
        """Para qualquer movimento em andamento."""
        pass
    
    @abstractmethod
    def get_movement_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de movimento."""
        pass


class IMovementStrategy(ABC):
    """Interface para estratégias de movimento."""
    
    @abstractmethod
    def calculate_path(self, start: Dict[str, int], target: Dict[str, int]) -> List[Dict[str, int]]:
        """
        Calcula o caminho do início ao alvo.
        
        Args:
            start: Posição inicial
            target: Posição alvo
            
        Returns:
            Lista de posições representando o caminho
        """
        pass
    
    @abstractmethod
    def handle_obstacle(self, current: Dict[str, int], blocked: Dict[str, int], 
                       target: Dict[str, int]) -> List[Dict[str, int]]:
        """
        Lida com obstáculo encontrado durante movimento.
        
        Args:
            current: Posição atual
            blocked: Posição bloqueada
            target: Destino final
            
        Returns:
            Caminho alternativo
        """
        pass
    
    @abstractmethod
    def get_strategy_name(self) -> str:
        """Retorna o nome da estratégia."""
        pass