"""
Testes para verificar que a refatoração não quebrou nada.
"""
import pytest
import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from movement.pathfinding.cache import PathCache
from movement.pathfinding.astar import AStar
from movement.obstacles.tracker import ObstacleTracker
from movement.navigation.direction import DirectionPriority, get_direction, break_into_single_steps
from utils.unified_logging import get_logger


def test_pathcache_import():
    """Testa se PathCache pode ser importado e instanciado."""
    cache = PathCache(max_size=10, ttl=5.0)
    assert cache.max_size == 10
    assert cache.ttl == 5.0
    assert cache.hits == 0
    assert cache.misses == 0


def test_astar_import():
    """Testa se AStar pode ser importado e usado."""
    start = (0, 0)
    goal = (5, 5)
    obstacles = {(2, 2), (3, 3)}
    
    path = AStar.find_path(start, goal, obstacles)
    assert isinstance(path, list)
    assert len(path) > 0  # Deve encontrar um caminho


def test_obstacle_tracker_import():
    """Testa se ObstacleTracker pode ser importado e instanciado."""
    logger = get_logger(__name__)
    tracker = ObstacleTracker(logger)
    
    assert len(tracker.static_obstacles) == 0
    assert len(tracker.dynamic_obstacles) == 0
    
    # Testar adicionar obstáculo
    tracker.add_obstacle((1, 1), is_static=True)
    assert (1, 1) in tracker.static_obstacles


def test_direction_functions():
    """Testa funções de direção."""
    # Testar get_direction
    cur = {'x': 0, 'y': 0}
    nxt = {'x': 1, 'y': 1}
    keys = get_direction(cur, nxt)
    assert 'd' in keys  # Direita
    assert 's' in keys  # Baixo
    
    # Testar break_into_single_steps
    start = {'x': 0, 'y': 0}
    end = {'x': 2, 'y': 2}
    steps = break_into_single_steps(start, end)
    assert len(steps) == 2  # Dois passos diagonais
    assert steps[0] == {'x': 1, 'y': 1}
    assert steps[1] == {'x': 2, 'y': 2}
    
    # Testar DirectionPriority
    current = (0, 0)
    target = (3, 3)
    directions = DirectionPriority.get_priority_directions(current, target)
    assert len(directions) > 0
    assert directions[0] == (1, 1)  # Diagonal sudeste deve ser prioridade


def test_integration_with_pathcache():
    """Testa integração entre AStar e PathCache."""
    cache = PathCache()
    start = (0, 0)
    goal = (10, 10)
    obstacles = set()
    
    # Primeira busca - deve ser um miss
    path1 = AStar.find_path(start, goal, obstacles, path_cache=cache)
    assert cache.misses == 1
    assert cache.hits == 0
    
    # Segunda busca - deve ser um hit
    path2 = AStar.find_path(start, goal, obstacles, path_cache=cache)
    assert cache.hits == 1
    assert path1 == path2  # Caminhos devem ser idênticos


if __name__ == "__main__":
    pytest.main([__file__, "-v"])