"""
Implementação própria do algoritmo A* para pathfinding.
Substitui a dependência externa pathfinding para evitar problemas de importação.
"""

import heapq
import numpy as np
from typing import List, Tuple, Optional, Set
from dataclasses import dataclass


@dataclass
class Node:
    """Nó para algoritmo A*."""
    x: int
    y: int
    g_cost: float = 0  # Custo do início até este nó
    h_cost: float = 0  # Heurística (custo estimado até o objetivo)
    parent: Optional['Node'] = None
    
    @property
    def f_cost(self) -> float:
        """Custo total F = G + H."""
        return self.g_cost + self.h_cost
    
    def __lt__(self, other):
        """Comparação para heap."""
        return self.f_cost < other.f_cost
    
    def __eq__(self, other):
        """Igualdade baseada em posição."""
        return self.x == other.x and self.y == other.y
    
    def __hash__(self):
        """Hash baseado em posição."""
        return hash((self.x, self.y))


class AStarFinder:
    """
    Implementação do algoritmo A* para pathfinding.
    """
    
    def __init__(self, diagonal_movement: bool = True):
        """
        Inicializa o pathfinder A*.
        
        Args:
            diagonal_movement: Permite movimento diagonal
        """
        self.diagonal_movement = diagonal_movement
        
        # Direções de movimento (4 ou 8 direções)
        if diagonal_movement:
            self.directions = [
                (-1, -1), (-1, 0), (-1, 1),
                (0, -1),           (0, 1),
                (1, -1),  (1, 0),  (1, 1)
            ]
            self.diagonal_cost = 1.414  # sqrt(2)
        else:
            self.directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
    def find_path(self, start: Tuple[int, int], end: Tuple[int, int],
                  obstacle_map: Optional[np.ndarray] = None) -> List[Tuple[int, int]]:
        """
        Encontra caminho usando algoritmo A*.
        
        Args:
            start: Posição inicial (x, y)
            end: Posição objetivo (x, y)
            obstacle_map: Mapa de obstáculos (1=livre, 0=obstáculo)
            
        Returns:
            Lista de pontos do caminho, incluindo início e fim
        """
        try:
            start_node = Node(start[0], start[1])
            end_node = Node(end[0], end[1])
            
            # Se não há mapa de obstáculos, retorna linha reta
            if obstacle_map is None:
                return [start, end]
            
            # Verificar se início e fim são válidos
            if not self._is_valid_position(start[0], start[1], obstacle_map):
                return []
            if not self._is_valid_position(end[0], end[1], obstacle_map):
                return []
            
            # Inicializar listas
            open_list = [start_node]
            closed_set: Set[Tuple[int, int]] = set()
            
            # Dicionário para acesso rápido aos nós
            open_dict = {(start[0], start[1]): start_node}
            
            while open_list:
                # Pegar nó com menor custo F
                current_node = heapq.heappop(open_list)
                current_pos = (current_node.x, current_node.y)
                
                # Remover do dicionário de abertos
                if current_pos in open_dict:
                    del open_dict[current_pos]
                
                # Adicionar aos fechados
                closed_set.add(current_pos)
                
                # Verificar se chegou ao objetivo
                if current_node.x == end_node.x and current_node.y == end_node.y:
                    return self._reconstruct_path(current_node)
                
                # Explorar vizinhos
                for dx, dy in self.directions:
                    neighbor_x = current_node.x + dx
                    neighbor_y = current_node.y + dy
                    neighbor_pos = (neighbor_x, neighbor_y)
                    
                    # Verificar se posição é válida
                    if not self._is_valid_position(neighbor_x, neighbor_y, obstacle_map):
                        continue
                    
                    # Pular se já está fechado
                    if neighbor_pos in closed_set:
                        continue
                    
                    # Calcular custo de movimento
                    move_cost = self.diagonal_cost if abs(dx) + abs(dy) == 2 else 1.0
                    tentative_g_cost = current_node.g_cost + move_cost
                    
                    # Verificar se já está na lista aberta
                    if neighbor_pos in open_dict:
                        neighbor_node = open_dict[neighbor_pos]
                        if tentative_g_cost < neighbor_node.g_cost:
                            # Caminho melhor encontrado
                            neighbor_node.g_cost = tentative_g_cost
                            neighbor_node.parent = current_node
                    else:
                        # Novo nó
                        neighbor_node = Node(
                            neighbor_x, neighbor_y,
                            g_cost=tentative_g_cost,
                            h_cost=self._heuristic(neighbor_x, neighbor_y, end_node.x, end_node.y),
                            parent=current_node
                        )
                        
                        heapq.heappush(open_list, neighbor_node)
                        open_dict[neighbor_pos] = neighbor_node
            
            # Caminho não encontrado
            return []
            
        except Exception as e:
            # Em caso de erro, retornar linha reta
            return [start, end]
    
    def _is_valid_position(self, x: int, y: int, obstacle_map: np.ndarray) -> bool:
        """Verifica se posição é válida no mapa."""
        height, width = obstacle_map.shape
        
        # Verificar limites
        if x < 0 or x >= width or y < 0 or y >= height:
            return False
        
        # Verificar obstáculo (assumindo 1=livre, 0=obstáculo)
        return obstacle_map[y, x] != 0
    
    def _heuristic(self, x1: int, y1: int, x2: int, y2: int) -> float:
        """Calcula heurística (distância euclidiana)."""
        dx = abs(x1 - x2)
        dy = abs(y1 - y2)
        
        if self.diagonal_movement:
            # Distância octile (permite diagonal)
            return max(dx, dy) + (self.diagonal_cost - 1) * min(dx, dy)
        else:
            # Distância Manhattan
            return dx + dy
    
    def _reconstruct_path(self, end_node: Node) -> List[Tuple[int, int]]:
        """Reconstrói caminho a partir do nó final."""
        path = []
        current = end_node
        
        while current is not None:
            path.append((current.x, current.y))
            current = current.parent
        
        # Reverter para obter caminho do início ao fim
        path.reverse()
        return path


class SimplePathfinder:
    """
    Pathfinder simplificado para casos onde A* não é necessário.
    """
    
    @staticmethod
    def straight_line(start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Retorna linha reta entre dois pontos."""
        return [start, end]
    
    @staticmethod
    def bresenham_line(start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """
        Implementa algoritmo de Bresenham para linha entre dois pontos.
        Útil para pathfinding básico sem obstáculos.
        """
        x0, y0 = start
        x1, y1 = end
        
        points = []
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        
        x, y = x0, y0
        
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        
        if dx > dy:
            err = dx / 2
            while x != x1:
                points.append((x, y))
                err -= dy
                if err < 0:
                    y += sy
                    err += dx
                x += sx
        else:
            err = dy / 2
            while y != y1:
                points.append((x, y))
                err -= dx
                if err < 0:
                    x += sx
                    err += dy
                y += sy
        
        points.append((x, y))
        return points