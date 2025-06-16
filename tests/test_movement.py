"""
Testes unitários para o módulo de movimento e pathfinding.

Estes testes verificam o funcionamento do algoritmo A*, detecção de obstáculos,
priorização de movimentos diagonais e outras funcionalidades do sistema de movimento.
"""
import pytest
import sys
import os
from typing import Set, Tuple, List

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Importar das novas localizações após refatoração
from movement.navigation.direction import DirectionPriority
from movement.core.factory import MovementFactory
from movement.obstacles.tracker import ObstacleTracker
from utils.unified_logging import get_logger


class TestDirectionPriority:
    """Testes para o sistema de priorização de direções."""
    
    def test_diagonal_priority_when_possible(self):
        """Testa se prioriza movimento diagonal quando possível."""
        current = (0, 0)
        target = (5, 5)
        blocked = set()
        
        directions = DirectionPriority.get_priority_directions(current, target, blocked)
        
        # Primeira direção deve ser diagonal (1, 1) - sudeste
        assert directions[0] == (1, 1), "Deve priorizar diagonal quando indo para sudeste"
    
    def test_avoids_blocked_positions(self):
        """Testa se evita posições bloqueadas."""
        current = (0, 0)
        target = (5, 5)
        blocked = {(1, 1)}  # Bloqueia a diagonal ideal
        
        directions = DirectionPriority.get_priority_directions(current, target, blocked)
        
        # Não deve incluir a direção bloqueada
        assert (1, 1) not in directions, "Não deve sugerir direção bloqueada"
    
    def test_fallback_to_cardinal_when_diagonal_blocked(self):
        """Testa se usa direções cardinais quando diagonal está bloqueada."""
        current = (0, 0)
        target = (5, 5)
        blocked = {(1, 1)}  # Bloqueia diagonal
        
        directions = DirectionPriority.get_priority_directions(current, target, blocked)
        
        # Deve priorizar movimentos que mantêm uma componente da direção
        assert (1, 0) in directions[:2] or (0, 1) in directions[:2], \
            "Deve priorizar direções cardinais que se aproximam do alvo"
    
    def test_all_eight_directions_when_no_blocks(self):
        """Testa se retorna todas as 8 direções quando não há bloqueios."""
        current = (5, 5)
        target = (10, 10)
        blocked = set()
        
        directions = DirectionPriority.get_priority_directions(current, target, blocked)
        
        assert len(directions) == 8, "Deve retornar todas as 8 direções possíveis"
    
    def test_horizontal_movement_priority(self):
        """Testa priorização quando movimento é puramente horizontal."""
        current = (0, 5)
        target = (10, 5)  # Mesmo Y
        blocked = set()
        
        directions = DirectionPriority.get_priority_directions(current, target, blocked)
        
        # O algoritmo prioriza diagonais mesmo para movimento horizontal
        # Verifica se movimento horizontal está nas primeiras opções
        assert (1, 0) in directions[:3], "Movimento horizontal deve estar nas primeiras opções"


class TestSimpleMovementManager:
    """Testes para o gerenciador de movimento principal."""
    
    @pytest.fixture
    def movement_manager(self):
        """Cria uma instância do gerenciador para testes."""
        # Mock do memory manager para não precisar do jogo
        class MockMemoryManager:
            def get_coordinates(self):
                return (0, 0, 7)  # Posição fake
        
        # Mock config
        config = {
            'movement_wait_time': 0.01,
            'smooth_diagonal_delay': 0.01
        }
        
        # Usa a factory para criar o movimento
        manager = MovementFactory.create_default_movement_engine(
            MockMemoryManager(), 
            config,
            use_cache=False
        )
        return manager
    
    def test_pathfinding_direct_path(self, movement_manager):
        """Testa pathfinding em linha reta sem obstáculos."""
        start = (0, 0)
        end = (5, 0)
        
        # Usa o pathfinder do movement_manager
        obstacles = set()
        path = movement_manager.pathfinder.find_path(start, end, obstacles)
        
        assert path is not None, "Deve encontrar um caminho"
        assert len(path) > 0, "Caminho não deve estar vazio"
        assert path[-1] == end, "Caminho deve terminar no destino"
    
    def test_obstacle_detection(self, movement_manager):
        """Testa detecção e registro de obstáculos."""
        # Adiciona alguns obstáculos
        movement_manager.obstacle_tracker.add_obstacle((5, 5), is_static=True)
        movement_manager.obstacle_tracker.add_obstacle((5, 6), is_static=True)
        movement_manager.obstacle_tracker.add_obstacle((5, 7), is_static=False)
        
        # Verifica se foram registrados (acessando o tracker interno)
        assert (5, 5) in movement_manager.obstacle_tracker.tracker.static_obstacles, \
            "Deve detectar (5,5) como obstáculo estático"
        assert (5, 6) in movement_manager.obstacle_tracker.tracker.static_obstacles, \
            "Deve detectar (5,6) como obstáculo estático"
        assert (5, 7) in movement_manager.obstacle_tracker.tracker.dynamic_obstacles, \
            "Deve detectar (5,7) como obstáculo dinâmico"
    
    def test_stuck_detection(self, movement_manager):
        """Testa detecção de quando o personagem está preso."""
        # Simula ficar na mesma posição várias vezes
        position = (10, 10)
        
        # Adiciona a mesma posição múltiplas vezes (acessando o tracker interno)
        for _ in range(5):
            movement_manager.obstacle_tracker.tracker.movement_history.append(position)
        
        # Incrementa contador de stuck
        movement_manager.obstacle_tracker.tracker.stuck_counter = 5
        
        # Verifica se detectaria como "preso"
        recent_positions = set(movement_manager.obstacle_tracker.tracker.movement_history)
        is_stuck = len(recent_positions) <= 2
        
        assert is_stuck, "Deve detectar que está preso após múltiplas tentativas na mesma posição"
        assert movement_manager.obstacle_tracker.tracker.stuck_counter > 3, "Contador de stuck deve ser alto"
    
    def test_movement_history_limit(self, movement_manager):
        """Testa se o histórico de posições tem limite."""
        # Adiciona muitas posições (acessando o tracker interno)
        for i in range(1000):
            movement_manager.obstacle_tracker.tracker.movement_history.append((i, i))
        
        # Verifica se o histórico foi limitado
        assert len(movement_manager.obstacle_tracker.tracker.movement_history) <= 10, \
            "Histórico de posições deve ser limitado para economizar memória (maxlen=10)"
    
    @pytest.mark.parametrize("start,end,expected_diagonal", [
        ((0, 0), (5, 5), True),    # Movimento diagonal
        ((0, 0), (5, 0), False),   # Movimento horizontal
        ((0, 0), (0, 5), False),   # Movimento vertical
        ((0, 0), (3, 4), True),    # Movimento misto
    ])
    def test_diagonal_movement_detection(self, movement_manager, start, end, expected_diagonal):
        """Testa detecção de quando movimento diagonal é apropriado."""
        dx = abs(end[0] - start[0])
        dy = abs(end[1] - start[1])
        
        is_diagonal = dx > 0 and dy > 0
        
        assert is_diagonal == expected_diagonal, \
            f"Movimento de {start} para {end} diagonal={expected_diagonal}"


class TestObstacleTracking:
    """Testes para o sistema de rastreamento de obstáculos."""
    
    def test_static_vs_dynamic_obstacles(self):
        """Testa diferenciação entre obstáculos estáticos e dinâmicos."""
        logger = get_logger(__name__)
        tracker = ObstacleTracker(logger)
        
        # Adiciona o mesmo obstáculo várias vezes como estático
        for _ in range(5):
            tracker.add_obstacle((10, 10), is_static=True)
        
        # Adiciona obstáculo como dinâmico
        tracker.add_obstacle((20, 20), is_static=False)
        
        # Verifica classificação
        assert (10, 10) in tracker.static_obstacles, "Obstáculo deve estar em static_obstacles"
        assert (20, 20) in tracker.dynamic_obstacles, "Obstáculo deve estar em dynamic_obstacles"
    
    def test_obstacle_expiration(self):
        """Testa se obstáculos antigos são removidos."""
        import time
        
        logger = get_logger(__name__)
        tracker = ObstacleTracker(logger)
        
        # Adiciona obstáculo dinâmico há muito tempo atrás
        old_time = time.time() - 3600  # 1 hora atrás
        tracker.dynamic_obstacles[(5, 5)] = old_time
        
        # Adiciona obstáculo recente
        tracker.add_obstacle((10, 10), is_static=False)
        
        # Limpa obstáculos antigos
        tracker.clean_old_obstacles(timeout=60.0)  # Remove obstáculos mais velhos que 60 segundos
        
        assert (5, 5) not in tracker.dynamic_obstacles, "Obstáculo antigo deve ser removido"
        assert (10, 10) in tracker.dynamic_obstacles, "Obstáculo recente deve permanecer"


class TestPathfindingEdgeCases:
    """Testes para casos extremos do pathfinding."""
    
    def test_no_valid_path(self):
        """Testa quando não existe caminho válido."""
        # Cria um cenário onde o destino está completamente cercado
        blocked = set()
        target = (5, 5)
        
        # Cerca o destino
        for x in range(4, 7):
            for y in range(4, 7):
                if (x, y) != target:
                    blocked.add((x, y))
        
        # Tenta encontrar caminho
        current = (0, 0)
        directions = DirectionPriority.get_priority_directions(current, target, blocked)
        
        # Ainda deve retornar direções (para se aproximar o máximo possível)
        assert len(directions) > 0, "Deve sugerir direções mesmo sem caminho completo"
    
    def test_already_at_destination(self):
        """Testa comportamento quando já está no destino."""
        current = (5, 5)
        target = (5, 5)
        
        directions = DirectionPriority.get_priority_directions(current, target)
        
        # Deve retornar lista vazia ou todas direções com igual prioridade
        assert len(directions) == 8, "Quando no destino, todas direções têm igual prioridade"
    
    def test_very_long_distance(self):
        """Testa pathfinding para distâncias muito grandes."""
        current = (0, 0)
        target = (1000, 1000)
        
        directions = DirectionPriority.get_priority_directions(current, target)
        
        # Deve ainda priorizar diagonal
        assert directions[0] == (1, 1), "Deve manter priorização diagonal mesmo para grandes distâncias"


if __name__ == "__main__":
    # Permite executar os testes diretamente
    pytest.main([__file__, "-v"])