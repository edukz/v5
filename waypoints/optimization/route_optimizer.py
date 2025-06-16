"""
Otimizador de rotas para waypoints de batalha.
Calcula rotas eficientes considerando prioridades e condições.
"""

import time
import heapq
import numpy as np
from typing import List, Dict, Any, Optional, Tuple, Set
from dataclasses import dataclass
from enum import Enum

from ..core.waypoint_manager import BattleWaypoint, WaypointType, WaypointPriority
from ..pathfinding.astar import AStarFinder
from utils.unified_logging import get_logger


class OptimizationStrategy(Enum):
    """Estratégias de otimização de rota."""
    SHORTEST_PATH = "shortest"      # Caminho mais curto
    HIGHEST_PRIORITY = "priority"   # Priorizar waypoints importantes
    BEST_SUCCESS_RATE = "success"   # Priorizar waypoints com melhor taxa de sucesso
    BALANCED = "balanced"           # Balanceado entre distância e prioridade
    TIME_EFFICIENT = "time"         # Otimizar tempo total de execução


@dataclass
class RouteSegment:
    """Segmento de uma rota entre dois waypoints."""
    start_waypoint: BattleWaypoint
    end_waypoint: BattleWaypoint
    distance: float
    estimated_time: float
    path_points: List[Tuple[int, int]]
    
    @property
    def cost(self) -> float:
        """Custo total do segmento."""
        return self.distance + (self.estimated_time * 10)  # Peso do tempo


@dataclass 
class OptimizedRoute:
    """Rota otimizada completa."""
    waypoints: List[BattleWaypoint]
    segments: List[RouteSegment]
    total_distance: float
    estimated_total_time: float
    optimization_strategy: OptimizationStrategy
    route_score: float
    metadata: Dict[str, Any]
    
    @property
    def waypoint_count(self) -> int:
        return len(self.waypoints)
    
    @property
    def average_priority(self) -> float:
        if not self.waypoints:
            return 0.0
        return sum(wp.priority.value for wp in self.waypoints) / len(self.waypoints)


class RouteOptimizer:
    """
    Otimizador de rotas para waypoints de batalha.
    Integra com pathfinding A* existente.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        self.logger = get_logger('RouteOptimizer')
        
        # Configurações
        self.config = config or {}
        self.default_strategy = OptimizationStrategy(
            self.config.get('default_strategy', 'balanced')
        )
        
        # Pathfinding
        self.pathfinder = AStarFinder(diagonal_movement=True)
        
        # Cache de rotas
        self.route_cache: Dict[str, OptimizedRoute] = {}
        self.cache_ttl = self.config.get('cache_ttl', 300)  # 5 minutos
        self.cache_timestamps: Dict[str, float] = {}
        
        # Mapa de obstáculos (seria carregado de arquivo real)
        self.obstacle_map = None
        self.map_width = self.config.get('map_width', 1920)
        self.map_height = self.config.get('map_height', 1080)
        
        # Pesos para otimização
        self.optimization_weights = {
            'distance': self.config.get('distance_weight', 1.0),
            'priority': self.config.get('priority_weight', 2.0),
            'success_rate': self.config.get('success_rate_weight', 1.5),
            'time': self.config.get('time_weight', 1.2)
        }
        
        # Estatísticas
        self.routes_calculated = 0
        self.cache_hits = 0
        self.cache_misses = 0
        
        self.logger.info("RouteOptimizer inicializado")
    
    def optimize_route(self, waypoints: List[BattleWaypoint],
                      start_position: Tuple[int, int],
                      strategy: Optional[OptimizationStrategy] = None,
                      constraints: Dict[str, Any] = None) -> OptimizedRoute:
        """
        Otimiza rota através de uma lista de waypoints.
        
        Args:
            waypoints: Lista de waypoints para visitar
            start_position: Posição inicial (x, y)
            strategy: Estratégia de otimização
            constraints: Restrições adicionais
        
        Returns:
            Rota otimizada
        """
        try:
            strategy = strategy or self.default_strategy
            constraints = constraints or {}
            
            # Verificar cache
            cache_key = self._generate_cache_key(waypoints, start_position, strategy)
            cached_route = self._get_cached_route(cache_key)
            if cached_route:
                self.cache_hits += 1
                return cached_route
            
            self.cache_misses += 1
            self.logger.info(f"Otimizando rota com {len(waypoints)} waypoints usando estratégia {strategy.value}")
            
            # Filtrar waypoints válidos
            valid_waypoints = self._filter_valid_waypoints(waypoints, constraints)
            
            if not valid_waypoints:
                self.logger.warning("Nenhum waypoint válido encontrado")
                return self._create_empty_route(strategy)
            
            # Calcular rota baseada na estratégia
            if strategy == OptimizationStrategy.SHORTEST_PATH:
                optimized_route = self._optimize_shortest_path(valid_waypoints, start_position)
            elif strategy == OptimizationStrategy.HIGHEST_PRIORITY:
                optimized_route = self._optimize_by_priority(valid_waypoints, start_position)
            elif strategy == OptimizationStrategy.BEST_SUCCESS_RATE:
                optimized_route = self._optimize_by_success_rate(valid_waypoints, start_position)
            elif strategy == OptimizationStrategy.BALANCED:
                optimized_route = self._optimize_balanced(valid_waypoints, start_position)
            elif strategy == OptimizationStrategy.TIME_EFFICIENT:
                optimized_route = self._optimize_time_efficient(valid_waypoints, start_position)
            else:
                optimized_route = self._optimize_balanced(valid_waypoints, start_position)
            
            # Calcular segmentos da rota
            segments = self._calculate_route_segments(optimized_route.waypoints, start_position)
            
            # Calcular métricas finais
            total_distance = sum(segment.distance for segment in segments)
            total_time = sum(segment.estimated_time for segment in segments)
            route_score = self._calculate_route_score(optimized_route.waypoints, total_distance, total_time, strategy)
            
            # Criar rota final
            final_route = OptimizedRoute(
                waypoints=optimized_route.waypoints,
                segments=segments,
                total_distance=total_distance,
                estimated_total_time=total_time,
                optimization_strategy=strategy,
                route_score=route_score,
                metadata={
                    'start_position': start_position,
                    'optimization_time': time.time(),
                    'waypoint_count': len(optimized_route.waypoints),
                    'constraints_applied': constraints,
                    'cache_used': False
                }
            )
            
            # Cache resultado
            self._cache_route(cache_key, final_route)
            
            self.routes_calculated += 1
            self.logger.info(f"Rota otimizada: {len(final_route.waypoints)} waypoints, distância {total_distance:.1f}, tempo {total_time:.1f}s")
            
            return final_route
            
        except Exception as e:
            self.logger.error(f"Erro ao otimizar rota: {e}")
            return self._create_empty_route(strategy or self.default_strategy)
    
    def _optimize_shortest_path(self, waypoints: List[BattleWaypoint], 
                               start_position: Tuple[int, int]) -> OptimizedRoute:
        """Otimiza para caminho mais curto usando TSP aproximado."""
        if not waypoints:
            return self._create_empty_route(OptimizationStrategy.SHORTEST_PATH)
        
        # Resolver problema do caixeiro viajante aproximado
        ordered_waypoints = self._solve_tsp_approximate(waypoints, start_position)
        
        return OptimizedRoute(
            waypoints=ordered_waypoints,
            segments=[],  # Será calculado depois
            total_distance=0.0,
            estimated_total_time=0.0,
            optimization_strategy=OptimizationStrategy.SHORTEST_PATH,
            route_score=0.0,
            metadata={'algorithm': 'tsp_approximate'}
        )
    
    def _optimize_by_priority(self, waypoints: List[BattleWaypoint],
                             start_position: Tuple[int, int]) -> OptimizedRoute:
        """Otimiza priorizando waypoints de maior prioridade."""
        # Ordenar por prioridade (maior primeiro) e depois por distância
        current_pos = start_position
        ordered_waypoints = []
        remaining_waypoints = waypoints.copy()
        
        while remaining_waypoints:
            # Calcular score combinado (prioridade + proximidade)
            best_waypoint = None
            best_score = -1
            
            for wp in remaining_waypoints:
                distance = self._calculate_distance(current_pos, (wp.x, wp.y))
                # Score: prioridade alta reduz penalidade de distância
                priority_factor = wp.priority.value / 4.0  # Normalizar para 0.25-1.0
                distance_penalty = distance / 1000.0  # Normalizar distância
                score = priority_factor - (distance_penalty * 0.5)
                
                if score > best_score:
                    best_score = score
                    best_waypoint = wp
            
            if best_waypoint:
                ordered_waypoints.append(best_waypoint)
                remaining_waypoints.remove(best_waypoint)
                current_pos = (best_waypoint.x, best_waypoint.y)
        
        return OptimizedRoute(
            waypoints=ordered_waypoints,
            segments=[],
            total_distance=0.0,
            estimated_total_time=0.0,
            optimization_strategy=OptimizationStrategy.HIGHEST_PRIORITY,
            route_score=0.0,
            metadata={'algorithm': 'priority_greedy'}
        )
    
    def _optimize_by_success_rate(self, waypoints: List[BattleWaypoint],
                                 start_position: Tuple[int, int]) -> OptimizedRoute:
        """Otimiza priorizando waypoints com melhor taxa de sucesso."""
        current_pos = start_position
        ordered_waypoints = []
        remaining_waypoints = waypoints.copy()
        
        while remaining_waypoints:
            best_waypoint = None
            best_score = -1
            
            for wp in remaining_waypoints:
                distance = self._calculate_distance(current_pos, (wp.x, wp.y))
                success_rate = wp.success_rate if wp.usage_count > 0 else 0.5  # Default neutro
                
                # Score combinado: alta taxa de sucesso, baixa distância
                distance_penalty = distance / 1000.0
                score = success_rate - (distance_penalty * 0.3)
                
                if score > best_score:
                    best_score = score
                    best_waypoint = wp
            
            if best_waypoint:
                ordered_waypoints.append(best_waypoint)
                remaining_waypoints.remove(best_waypoint)
                current_pos = (best_waypoint.x, best_waypoint.y)
        
        return OptimizedRoute(
            waypoints=ordered_waypoints,
            segments=[],
            total_distance=0.0,
            estimated_total_time=0.0,
            optimization_strategy=OptimizationStrategy.BEST_SUCCESS_RATE,
            route_score=0.0,
            metadata={'algorithm': 'success_rate_greedy'}
        )
    
    def _optimize_balanced(self, waypoints: List[BattleWaypoint],
                          start_position: Tuple[int, int]) -> OptimizedRoute:
        """Otimização balanceada considerando múltiplos fatores."""
        current_pos = start_position
        ordered_waypoints = []
        remaining_waypoints = waypoints.copy()
        
        while remaining_waypoints:
            best_waypoint = None
            best_score = -float('inf')
            
            for wp in remaining_waypoints:
                # Calcular componentes do score
                distance = self._calculate_distance(current_pos, (wp.x, wp.y))
                priority_score = wp.priority.value / 4.0  # 0.25-1.0
                success_rate = wp.success_rate if wp.usage_count > 0 else 0.5
                distance_penalty = distance / 1000.0
                
                # Score balanceado com pesos configuráveis
                score = (
                    priority_score * self.optimization_weights['priority'] +
                    success_rate * self.optimization_weights['success_rate'] -
                    distance_penalty * self.optimization_weights['distance']
                )
                
                if score > best_score:
                    best_score = score
                    best_waypoint = wp
            
            if best_waypoint:
                ordered_waypoints.append(best_waypoint)
                remaining_waypoints.remove(best_waypoint)
                current_pos = (best_waypoint.x, best_waypoint.y)
        
        return OptimizedRoute(
            waypoints=ordered_waypoints,
            segments=[],
            total_distance=0.0,
            estimated_total_time=0.0,
            optimization_strategy=OptimizationStrategy.BALANCED,
            route_score=0.0,
            metadata={'algorithm': 'balanced_greedy', 'weights': self.optimization_weights}
        )
    
    def _optimize_time_efficient(self, waypoints: List[BattleWaypoint],
                                start_position: Tuple[int, int]) -> OptimizedRoute:
        """Otimiza para menor tempo total de execução."""
        current_pos = start_position
        ordered_waypoints = []
        remaining_waypoints = waypoints.copy()
        
        while remaining_waypoints:
            best_waypoint = None
            best_time = float('inf')
            
            for wp in remaining_waypoints:
                # Estimar tempo total: movimento + batalha
                distance = self._calculate_distance(current_pos, (wp.x, wp.y))
                travel_time = distance / 100.0  # Assumir velocidade de 100 pixels/segundo
                battle_time = self._estimate_battle_time(wp)
                total_time = travel_time + battle_time
                
                if total_time < best_time:
                    best_time = total_time
                    best_waypoint = wp
            
            if best_waypoint:
                ordered_waypoints.append(best_waypoint)
                remaining_waypoints.remove(best_waypoint)
                current_pos = (best_waypoint.x, best_waypoint.y)
        
        return OptimizedRoute(
            waypoints=ordered_waypoints,
            segments=[],
            total_distance=0.0,
            estimated_total_time=0.0,
            optimization_strategy=OptimizationStrategy.TIME_EFFICIENT,
            route_score=0.0,
            metadata={'algorithm': 'time_greedy'}
        )
    
    def _solve_tsp_approximate(self, waypoints: List[BattleWaypoint],
                              start_position: Tuple[int, int]) -> List[BattleWaypoint]:
        """Resolve TSP usando algoritmo guloso (aproximação)."""
        if not waypoints:
            return []
        
        # Algoritmo do vizinho mais próximo
        current_pos = start_position
        ordered = []
        remaining = waypoints.copy()
        
        while remaining:
            closest_waypoint = None
            min_distance = float('inf')
            
            for wp in remaining:
                distance = self._calculate_distance(current_pos, (wp.x, wp.y))
                if distance < min_distance:
                    min_distance = distance
                    closest_waypoint = wp
            
            if closest_waypoint:
                ordered.append(closest_waypoint)
                remaining.remove(closest_waypoint)
                current_pos = (closest_waypoint.x, closest_waypoint.y)
        
        return ordered
    
    def _calculate_route_segments(self, waypoints: List[BattleWaypoint],
                                 start_position: Tuple[int, int]) -> List[RouteSegment]:
        """Calcula segmentos detalhados da rota."""
        segments = []
        
        if not waypoints:
            return segments
        
        current_pos = start_position
        
        for waypoint in waypoints:
            end_pos = (waypoint.x, waypoint.y)
            
            # Calcular caminho usando A*
            path_points = self._calculate_path(current_pos, end_pos)
            
            # Calcular distância e tempo
            distance = self._calculate_path_distance(path_points)
            estimated_time = self._estimate_travel_time(distance) + self._estimate_battle_time(waypoint)
            
            # Criar segmento (waypoint anterior como start)
            start_waypoint = self._create_virtual_waypoint(current_pos)
            
            segment = RouteSegment(
                start_waypoint=start_waypoint,
                end_waypoint=waypoint,
                distance=distance,
                estimated_time=estimated_time,
                path_points=path_points
            )
            
            segments.append(segment)
            current_pos = end_pos
        
        return segments
    
    def _calculate_path(self, start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Calcula caminho usando A* pathfinding."""
        try:
            # Se não há mapa de obstáculos, retorna linha reta
            if not self.obstacle_map:
                return [start, end]
            
            # Usar pathfinder A* existente
            # Por simplicidade, retorna linha reta
            return [start, end]
            
        except Exception as e:
            self.logger.error(f"Erro ao calcular caminho: {e}")
            return [start, end]
    
    def _calculate_distance(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
        """Calcula distância euclidiana entre duas posições."""
        return np.sqrt((pos1[0] - pos2[0]) ** 2 + (pos1[1] - pos2[1]) ** 2)
    
    def _calculate_path_distance(self, path_points: List[Tuple[int, int]]) -> float:
        """Calcula distância total de um caminho."""
        if len(path_points) < 2:
            return 0.0
        
        total_distance = 0.0
        for i in range(len(path_points) - 1):
            total_distance += self._calculate_distance(path_points[i], path_points[i + 1])
        
        return total_distance
    
    def _estimate_travel_time(self, distance: float) -> float:
        """Estima tempo de viagem baseado na distância."""
        # Assumir velocidade média de movimento
        movement_speed = self.config.get('movement_speed', 100)  # pixels/segundo
        return distance / movement_speed
    
    def _estimate_battle_time(self, waypoint: BattleWaypoint) -> float:
        """Estima tempo de batalha para um waypoint."""
        # Usar configuração do waypoint ou padrão por tipo
        base_time = waypoint.battle_config.get('estimated_time', 0)
        
        if base_time > 0:
            return base_time
        
        # Tempos padrão por tipo
        type_times = {
            WaypointType.BATTLE: 15.0,
            WaypointType.BOSS: 60.0,
            WaypointType.FARMING: 10.0,
            WaypointType.HEAL: 5.0,
            WaypointType.CHECKPOINT: 2.0,
            WaypointType.SHOP: 10.0
        }
        
        return type_times.get(waypoint.waypoint_type, 15.0)
    
    def _calculate_route_score(self, waypoints: List[BattleWaypoint],
                              total_distance: float, total_time: float,
                              strategy: OptimizationStrategy) -> float:
        """Calcula score geral da rota baseado na estratégia."""
        if not waypoints:
            return 0.0
        
        # Componentes do score
        avg_priority = sum(wp.priority.value for wp in waypoints) / len(waypoints)
        avg_success_rate = sum(wp.success_rate if wp.usage_count > 0 else 0.5 for wp in waypoints) / len(waypoints)
        
        # Normalizar distância e tempo
        normalized_distance = min(1.0, total_distance / 10000.0)  # Assumir mapa 10k x 10k
        normalized_time = min(1.0, total_time / 3600.0)  # Normalizar para 1 hora
        
        # Score baseado na estratégia
        if strategy == OptimizationStrategy.SHORTEST_PATH:
            score = 1.0 - normalized_distance
        elif strategy == OptimizationStrategy.HIGHEST_PRIORITY:
            score = (avg_priority / 4.0) - (normalized_distance * 0.2)
        elif strategy == OptimizationStrategy.BEST_SUCCESS_RATE:
            score = avg_success_rate - (normalized_distance * 0.2)
        elif strategy == OptimizationStrategy.TIME_EFFICIENT:
            score = 1.0 - normalized_time
        else:  # BALANCED
            score = (
                (avg_priority / 4.0) * 0.3 +
                avg_success_rate * 0.3 +
                (1.0 - normalized_distance) * 0.2 +
                (1.0 - normalized_time) * 0.2
            )
        
        return max(0.0, min(1.0, score))
    
    def _filter_valid_waypoints(self, waypoints: List[BattleWaypoint],
                               constraints: Dict[str, Any]) -> List[BattleWaypoint]:
        """Filtra waypoints baseado em restrições."""
        valid_waypoints = []
        
        for waypoint in waypoints:
            # Verificar se waypoint está habilitado
            if not waypoint.enabled:
                continue
            
            # Verificar cooldown
            if waypoint.is_on_cooldown:
                continue
            
            # Verificar restrições customizadas
            if constraints.get('min_success_rate', 0.0) > 0:
                if waypoint.usage_count > 0 and waypoint.success_rate < constraints['min_success_rate']:
                    continue
            
            if constraints.get('required_types'):
                if waypoint.waypoint_type not in constraints['required_types']:
                    continue
            
            if constraints.get('min_priority'):
                if waypoint.priority.value < constraints['min_priority']:
                    continue
            
            valid_waypoints.append(waypoint)
        
        return valid_waypoints
    
    def _create_virtual_waypoint(self, position: Tuple[int, int]) -> BattleWaypoint:
        """Cria waypoint virtual para representar posição."""
        from ..core.waypoint_manager import BattleWaypoint
        
        return BattleWaypoint(
            id="virtual",
            name="Position",
            x=position[0],
            y=position[1],
            waypoint_type=WaypointType.CHECKPOINT,
            priority=WaypointPriority.LOW,
            battle_config={},
            created_at=time.time()
        )
    
    def _create_empty_route(self, strategy: OptimizationStrategy) -> OptimizedRoute:
        """Cria rota vazia para casos de erro."""
        return OptimizedRoute(
            waypoints=[],
            segments=[],
            total_distance=0.0,
            estimated_total_time=0.0,
            optimization_strategy=strategy,
            route_score=0.0,
            metadata={'empty': True, 'error': 'No valid waypoints'}
        )
    
    def _generate_cache_key(self, waypoints: List[BattleWaypoint],
                           start_position: Tuple[int, int],
                           strategy: OptimizationStrategy) -> str:
        """Gera chave para cache de rotas."""
        waypoint_ids = sorted([wp.id for wp in waypoints])
        return f"{hash(tuple(waypoint_ids))}_{start_position}_{strategy.value}"
    
    def _get_cached_route(self, cache_key: str) -> Optional[OptimizedRoute]:
        """Busca rota no cache."""
        if cache_key not in self.route_cache:
            return None
        
        # Verificar se cache ainda é válido
        cache_time = self.cache_timestamps.get(cache_key, 0)
        if time.time() - cache_time > self.cache_ttl:
            del self.route_cache[cache_key]
            del self.cache_timestamps[cache_key]
            return None
        
        return self.route_cache[cache_key]
    
    def _cache_route(self, cache_key: str, route: OptimizedRoute):
        """Armazena rota no cache."""
        self.route_cache[cache_key] = route
        self.cache_timestamps[cache_key] = time.time()
        
        # Limpar cache antigo se muito grande
        if len(self.route_cache) > 100:
            # Remover 20% das entradas mais antigas
            oldest_keys = sorted(
                self.cache_timestamps.keys(),
                key=lambda k: self.cache_timestamps[k]
            )[:20]
            
            for key in oldest_keys:
                del self.route_cache[key]
                del self.cache_timestamps[key]
    
    def clear_cache(self):
        """Limpa cache de rotas."""
        self.route_cache.clear()
        self.cache_timestamps.clear()
        self.logger.info("Cache de rotas limpo")
    
    def get_optimization_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas de otimização."""
        cache_hit_rate = 0.0
        total_requests = self.cache_hits + self.cache_misses
        if total_requests > 0:
            cache_hit_rate = self.cache_hits / total_requests
        
        return {
            'routes_calculated': self.routes_calculated,
            'cache_entries': len(self.route_cache),
            'cache_hits': self.cache_hits,
            'cache_misses': self.cache_misses,
            'cache_hit_rate': cache_hit_rate,
            'default_strategy': self.default_strategy.value,
            'optimization_weights': self.optimization_weights
        }
    
    def set_optimization_weights(self, weights: Dict[str, float]):
        """Define novos pesos para otimização."""
        valid_keys = ['distance', 'priority', 'success_rate', 'time']
        
        for key, value in weights.items():
            if key in valid_keys and isinstance(value, (int, float)):
                self.optimization_weights[key] = float(value)
        
        self.logger.info(f"Pesos de otimização atualizados: {self.optimization_weights}")
    
    def load_obstacle_map(self, obstacle_map: np.ndarray):
        """Carrega mapa de obstáculos para pathfinding."""
        try:
            self.obstacle_map = obstacle_map
            self.map_height, self.map_width = obstacle_map.shape
            self.logger.info(f"Mapa de obstáculos carregado: {self.map_width}x{self.map_height}")
        except Exception as e:
            self.logger.error(f"Erro ao carregar mapa de obstáculos: {e}")
    
    def estimate_route_time(self, waypoints: List[BattleWaypoint],
                           start_position: Tuple[int, int],
                           strategy: OptimizationStrategy = None) -> float:
        """
        Estima tempo total de uma rota sem calcular caminho completo.
        
        Args:
            waypoints: Lista de waypoints
            start_position: Posição inicial
            strategy: Estratégia de otimização
        
        Returns:
            Tempo estimado em segundos
        """
        try:
            strategy = strategy or self.default_strategy
            
            # Usar algoritmo mais simples para estimativa rápida
            if strategy == OptimizationStrategy.SHORTEST_PATH:
                ordered_waypoints = self._solve_tsp_approximate(waypoints, start_position)
            else:
                # Para outras estratégias, usar ordem de prioridade simples
                ordered_waypoints = sorted(waypoints, key=lambda wp: wp.priority.value, reverse=True)
            
            # Calcular tempo estimado
            total_time = 0.0
            current_pos = start_position
            
            for waypoint in ordered_waypoints:
                # Tempo de viagem
                distance = self._calculate_distance(current_pos, (waypoint.x, waypoint.y))
                travel_time = self._estimate_travel_time(distance)
                
                # Tempo de batalha
                battle_time = self._estimate_battle_time(waypoint)
                
                total_time += travel_time + battle_time
                current_pos = (waypoint.x, waypoint.y)
            
            return total_time
            
        except Exception as e:
            self.logger.error(f"Erro ao estimar tempo de rota: {e}")
            return 0.0