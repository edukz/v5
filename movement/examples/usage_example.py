"""
Exemplo de uso da nova arquitetura de movimento com injeção de dependências.
"""
from movement.core import (
    MovementFactory, MovementEngine,
    AStarAdapter, PathCacheAdapter, ObstacleTrackerAdapter,
    KeyboardInputController, MemoryPositionProvider
)
from utils.unified_logging import get_logger


def example_simple_usage():
    """Exemplo usando o Factory para configuração simples."""
    print("=== Exemplo 1: Uso Simples com Factory ===")
    
    # Simular memory_manager e config
    class MockMemoryManager:
        def read_memory(self, addr, type_): return 100
    
    class MockConfig:
        def get(self, key, default=None): return default
        config_path = "config/config.json"
    
    memory = MockMemoryManager()
    config = MockConfig()
    
    # Criar engine usando factory
    engine = MovementFactory.create_default_movement_engine(
        memory_manager=memory,
        config=config,
        use_cache=True,
        cache_size=50
    )
    
    # Usar o engine
    stats = engine.get_movement_stats()
    print(f"Engine criado: {stats}")


def example_custom_pathfinder():
    """Exemplo implementando um pathfinder customizado."""
    print("\n=== Exemplo 2: Pathfinder Customizado ===")
    
    from movement.core.interfaces import IPathfinder
    from typing import List, Tuple, Set
    
    class SimplePathfinder(IPathfinder):
        """Pathfinder simples que sempre vai em linha reta."""
        
        def find_path(self, start: Tuple[int, int], goal: Tuple[int, int], 
                      obstacles: Set[Tuple[int, int]]) -> List[Tuple[int, int]]:
            path = []
            x, y = start
            
            while (x, y) != goal:
                # Mover em direção ao objetivo
                if x < goal[0]: x += 1
                elif x > goal[0]: x -= 1
                
                if y < goal[1]: y += 1
                elif y > goal[1]: y -= 1
                
                if (x, y) not in obstacles:
                    path.append((x, y))
                else:
                    # Obstáculo encontrado, falhar
                    return []
            
            return path
        
        def get_algorithm_name(self) -> str:
            return "Simple Direct Path"
    
    # Usar o pathfinder customizado
    logger = get_logger(__name__)
    
    # Criar componentes manualmente
    position_provider = MockPositionProvider()
    input_controller = KeyboardInputController()
    pathfinder = SimplePathfinder()  # Nosso pathfinder customizado!
    obstacle_tracker = ObstacleTrackerAdapter(logger)
    
    # Criar engine com pathfinder customizado
    engine = MovementEngine(
        position_provider=position_provider,
        input_controller=input_controller,
        pathfinder=pathfinder,
        obstacle_tracker=obstacle_tracker
    )
    
    print(f"Engine criado com pathfinder: {engine.get_movement_stats()['pathfinder']}")


def example_testing_with_mocks():
    """Exemplo mostrando como testar com mocks."""
    print("\n=== Exemplo 3: Testando com Mocks ===")
    
    from movement.core.interfaces import IPositionProvider, IInputController
    
    class MockPositionProvider(IPositionProvider):
        def __init__(self):
            self.position = {'x': 100, 'y': 100}
        
        def get_current_position(self):
            return self.position.copy()
        
        def update_position(self):
            # Simular movimento bem-sucedido
            self.position['x'] += 1
            return self.position.copy()
    
    class MockInputController(IInputController):
        def __init__(self):
            self.pressed_keys = []
        
        def press_keys(self, keys, duration=0.02):
            self.pressed_keys.extend(keys)
            print(f"Mock: Pressionando teclas {keys}")
        
        def release_keys(self, keys):
            print(f"Mock: Soltando teclas {keys}")
    
    # Criar engine com mocks para teste
    logger = get_logger(__name__)
    mock_position = MockPositionProvider()
    mock_input = MockInputController()
    
    engine = MovementEngine(
        position_provider=mock_position,
        input_controller=mock_input,
        pathfinder=AStarAdapter(),
        obstacle_tracker=ObstacleTrackerAdapter(logger),
        config={'movement_wait_time': 0.01}  # Rápido para testes
    )
    
    # Testar movimento
    target = {'x': 103, 'y': 100}
    print(f"Posição inicial: {mock_position.position}")
    
    # Este movimento será "simulado" pelos mocks
    # success = engine.move_to(target)
    print(f"Teclas pressionadas durante teste: {mock_input.pressed_keys}")


class MockPositionProvider:
    def get_current_position(self): return {'x': 100, 'y': 100}
    def update_position(self): return {'x': 100, 'y': 100}


if __name__ == "__main__":
    print("Demonstração da Nova Arquitetura de Movimento")
    print("=" * 50)
    
    example_simple_usage()
    example_custom_pathfinder()
    example_testing_with_mocks()
    
    print("\n" + "=" * 50)
    print("Benefícios da Nova Arquitetura:")
    print("1. Componentes desacoplados e testáveis")
    print("2. Fácil substituição de implementações")
    print("3. Melhor organização e manutenibilidade")
    print("4. Permite testes unitários com mocks")
    print("5. Extensível sem modificar código existente")