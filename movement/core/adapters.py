"""
Adaptadores para fazer as classes existentes implementarem as interfaces.
"""
from typing import Dict, List, Tuple, Optional, Set, Any
import keyboard

from .interfaces import (
    IPathfinder, IPathCache, IObstacleTracker, 
    IPositionProvider, IInputController
)
from ..pathfinding.astar import AStar
from ..pathfinding.cache import PathCache
from ..obstacles.tracker import ObstacleTracker
from utils.unified_logging import get_module_logger


class AStarAdapter(IPathfinder):
    """Adaptador para fazer AStar implementar IPathfinder."""
    
    def __init__(self, max_search_area: int = 50, path_cache: Optional[IPathCache] = None):
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.max_search_area = max_search_area
        self.path_cache = path_cache
        self.logger.debug(f"AStarAdapter inicializado com área de busca {max_search_area}")
    
    def find_path(self, start: Tuple[int, int], goal: Tuple[int, int], 
                  obstacles: Set[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """Implementa find_path usando AStar."""
        # Se temos um cache adaptado, precisamos do cache original
        cache = None
        if self.path_cache and isinstance(self.path_cache, PathCacheAdapter):
            cache = self.path_cache._cache
        
        return AStar.find_path(start, goal, obstacles, 
                              self.max_search_area, cache)
    
    def get_algorithm_name(self) -> str:
        """Retorna o nome do algoritmo."""
        return "A* (A-Star)"


class PathCacheAdapter(IPathCache):
    """Adaptador para fazer PathCache implementar IPathCache."""
    
    def __init__(self, max_size: int = 100, ttl: float = 30.0, 
                 gc_interval: float = 60.0, max_memory_mb: float = 50.0):
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        # PathCache original only accepts max_size and ttl
        self._cache = PathCache(max_size, ttl)
        self.logger.debug(f"PathCacheAdapter inicializado: max_size={max_size}, ttl={ttl}s")
    
    def get(self, start: Tuple[int, int], goal: Tuple[int, int], 
            obstacles: Set[Tuple[int, int]]) -> Optional[List[Tuple[int, int]]]:
        """Busca um caminho no cache."""
        return self._cache.get(start, goal, obstacles)
    
    def put(self, start: Tuple[int, int], goal: Tuple[int, int], 
            obstacles: Set[Tuple[int, int]], path: List[Tuple[int, int]]) -> None:
        """Armazena um caminho no cache."""
        self._cache.put(start, goal, obstacles, path)
    
    def invalidate_region(self, center: Tuple[int, int], radius: int) -> None:
        """Invalida caminhos que passam por uma região."""
        self._cache.invalidate_region(center, radius)
    
    def clear(self) -> None:
        """Limpa todo o cache."""
        self._cache.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do cache."""
        return self._cache.get_stats()


class ObstacleTrackerAdapter(IObstacleTracker):
    """Adaptador para fazer ObstacleTracker implementar IObstacleTracker."""
    
    def __init__(self, logger=None):
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self._tracker = ObstacleTracker(logger or self.logger)
        self.logger.debug("ObstacleTrackerAdapter inicializado")
    
    def add_obstacle(self, position: Tuple[int, int], is_static: bool = False) -> None:
        """Adiciona um obstáculo detectado."""
        self._tracker.add_obstacle(position, is_static)
    
    def get_all_obstacles(self) -> Set[Tuple[int, int]]:
        """Retorna todos os obstáculos conhecidos."""
        return self._tracker.get_all_obstacles()
    
    def is_stuck(self, current_position: Tuple[int, int]) -> bool:
        """Detecta se o movimento está travado."""
        return self._tracker.is_stuck(current_position)
    
    def clear_dynamic_obstacles(self) -> None:
        """Remove obstáculos dinâmicos."""
        self._tracker.dynamic_obstacles.clear()
        self._tracker.failed_positions.clear()
    
    @property
    def tracker(self) -> ObstacleTracker:
        """Acesso ao tracker original para compatibilidade."""
        return self._tracker


class KeyboardInputController(IInputController):
    """Implementação de IInputController usando keyboard com suporte a movimento suave."""
    
    def __init__(self, smooth_diagonal_delay: float = 0.02):
        """Inicializa o controlador com configurações de movimento suave."""
        self.smooth_diagonal_delay = smooth_diagonal_delay
        self.micro_delay = 0.005  # Delay entre teclas para diagonais
    
    def press_keys(self, keys: List[str], duration: float = 0.02) -> None:
        """Pressiona uma ou mais teclas com suporte a movimento diagonal suave."""
        import time
        
        # Detectar se é movimento diagonal
        is_diagonal = len(keys) > 1
        
        if is_diagonal:
            # Para diagonais, pressionar com micro-delay para garantir registro suave
            for i, key in enumerate(keys):
                keyboard.press(key)
                if i == 0:  # Micro-delay apenas após primeira tecla
                    time.sleep(self.micro_delay)
            
            # Manter pressionado por mais tempo para diagonais
            time.sleep(duration + self.smooth_diagonal_delay)
            
            # Soltar em ordem reversa para movimento mais suave
            for key in reversed(keys):
                keyboard.release(key)
                time.sleep(self.micro_delay)
        else:
            # Movimento cardinal simples
            keyboard.press(keys[0])
            time.sleep(duration)
            keyboard.release(keys[0])
    
    def release_keys(self, keys: List[str]) -> None:
        """Solta as teclas especificadas."""
        for key in keys:
            keyboard.release(key)


class MemoryPositionProvider(IPositionProvider):
    """Implementação de IPositionProvider usando memória."""
    
    def __init__(self, memory_manager, config):
        self.memory = memory_manager
        self.config = config
        self._current_position = None
    
    def get_current_position(self) -> Dict[str, int]:
        """Obtém a posição atual da memória."""
        if self._current_position is None:
            self.update_position()
        return self._current_position.copy()
    
    def update_position(self) -> Dict[str, int]:
        """Atualiza e retorna a posição atual."""
        # Importar aqui para evitar import circular
        from ..movement_utils_simple import get_coordinates_from_memory
        
        self._current_position = get_coordinates_from_memory(
            self.memory, 
            self.config.config_path if hasattr(self.config, 'config_path') else "config/config.json"
        )
        return self._current_position.copy()