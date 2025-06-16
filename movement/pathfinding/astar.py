"""
Implementação do algoritmo A* para pathfinding.
"""
import heapq
from typing import List, Tuple, Set, Optional

from .cache import PathCache
from utils.unified_logging import get_module_logger


class AStar:
    """
    Implementação do algoritmo A* para pathfinding.
    """
    
    def __init__(self):
        self.logger = get_module_logger(__name__, self.__class__.__name__)
    
    @staticmethod
    def heuristic(a: Tuple[int, int], b: Tuple[int, int]) -> float:
        """Heurística de distância diagonal (Chebyshev) para movimento em 8 direções."""
        dx = abs(a[0] - b[0])
        dy = abs(a[1] - b[1])
        # Penalizar levemente movimentos não-diagonais para preferir diagonais
        return max(dx, dy) + 0.1 * abs(dx - dy)
    
    def find_path(self, start: Tuple[int, int], goal: Tuple[int, int], 
                  obstacles: Set[Tuple[int, int]], max_search_area: int = 50,
                  path_cache: Optional[PathCache] = None) -> List[Tuple[int, int]]:
        """
        Encontra o caminho mais curto usando A*.
        
        Args:
            start: posição inicial (x, y)
            goal: posição alvo (x, y)
            obstacles: conjunto de posições bloqueadas
            max_search_area: área máxima de busca (para limitar processamento)
            path_cache: cache opcional para armazenar/recuperar caminhos
            
        Returns:
            Lista de posições do caminho ou lista vazia se não houver caminho
        """
        self.logger.debug(f"Iniciando A* de {start} para {goal} com {len(obstacles)} obstáculos")
        
        # Verificar se o objetivo está bloqueado
        if goal in obstacles:
            self.logger.warning(f"Objetivo {goal} está bloqueado por obstáculo")
            return []
        
        # Tentar buscar no cache primeiro
        if path_cache:
            cached_path = path_cache.get(start, goal, obstacles)
            if cached_path is not None:
                self.logger.debug(f"Caminho encontrado no cache: {len(cached_path)} passos")
                return cached_path
        
        # Direções possíveis (8 direções incluindo diagonais)
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0),
                     (1, 1), (-1, 1), (1, -1), (-1, -1)]
        
        # Estruturas do A*
        open_set = [(0, start)]
        came_from = {}
        g_score = {start: 0}
        f_score = {start: AStar.heuristic(start, goal)}
        
        visited = set()
        
        while open_set:
            current = heapq.heappop(open_set)[1]
            
            if current == goal:
                # Reconstruir caminho
                path = []
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                path.reverse()
                
                # Armazenar no cache se fornecido
                if path_cache:
                    path_cache.put(start, goal, obstacles, path)
                
                return path
            
            visited.add(current)
            
            # Limitar área de busca
            if abs(current[0] - start[0]) > max_search_area or \
               abs(current[1] - start[1]) > max_search_area:
                continue
            
            for dx, dy in directions:
                neighbor = (current[0] + dx, current[1] + dy)
                
                if neighbor in obstacles or neighbor in visited:
                    continue
                
                # Custo do movimento (1.4 para diagonal, 1 para cardinal)
                move_cost = 1.4 if dx != 0 and dy != 0 else 1
                tentative_g_score = g_score[current] + move_cost
                
                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = tentative_g_score + AStar.heuristic(neighbor, goal)
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))
        
        return []  # Sem caminho encontrado