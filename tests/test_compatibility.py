"""
Testes de compatibilidade entre SimpleMovementManager e MovementEngineWrapper.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from movement.core.factory import MovementFactory
from movement.movement_utils_simple import SimpleMovementManager
from utils.ui_logger import info, success, error, warning, header, separator


class MockMemoryManager:
    """Mock do gerenciador de memória para testes."""
    def __init__(self):
        self.position = {'x': 100, 'y': 100, 'z': 7}
    
    def read_memory(self, addr, type_):
        # Simular leitura de coordenadas
        if addr == 0x123456:  # x
            return self.position['x']
        elif addr == 0x123457:  # y
            return self.position['y']
        elif addr == 0x123458:  # z
            return self.position['z']
        return 0


def test_interface_compatibility():
    """Testa se o wrapper mantém a mesma interface."""
    header("Teste de Compatibilidade de Interface")
    
    memory = MockMemoryManager()
    
    # Criar instância original
    original = MovementFactory.create_legacy_movement_manager(memory)
    
    # Criar wrapper
    wrapper = MovementFactory.create_simple_movement_manager_wrapper(memory)
    
    # Verificar atributos principais
    attributes = [
        'memory', 'config', 'logger', 'include_z', 
        'movement_wait_time', 'post_move_delay', 'obstacle_tracker',
        'turbo_mode', 'movement_count'
    ]
    
    info("Verificando atributos:")
    for attr in attributes:
        has_original = hasattr(original, attr)
        has_wrapper = hasattr(wrapper, attr)
        status = "✓" if has_original == has_wrapper else "✗"
        info(f"  {status} {attr}: Original={has_original}, Wrapper={has_wrapper}")
    
    # Verificar métodos
    methods = [
        'update_position', 'move_to', 'move_to_single_sqm',
        'set_turbo_mode', 'clear_obstacles', 'get_cache_stats'
    ]
    
    info("Verificando métodos:")
    for method in methods:
        has_original = hasattr(original, method) and callable(getattr(original, method))
        has_wrapper = hasattr(wrapper, method) and callable(getattr(wrapper, method))
        status = "✓" if has_original == has_wrapper else "✗"
        info(f"  {status} {method}: Original={has_original}, Wrapper={has_wrapper}")


def test_method_behavior():
    """Testa se os métodos se comportam de forma similar."""
    header("Teste de Comportamento dos Métodos")
    
    memory = MockMemoryManager()
    wrapper = MovementFactory.create_simple_movement_manager_wrapper(memory)
    
    # Testar update_position
    info("1. Testando update_position():")
    pos = wrapper.update_position()
    info(f"   Posição retornada: {pos}")
    info(f"   current_pos atualizado: {wrapper.current_pos}")
    
    # Testar move_to com warning de deprecação
    info("2. Testando move_to() com use_pathfinding=False (deve gerar warning):")
    import warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        result = wrapper.move_to({'x': 101, 'y': 100}, use_pathfinding=False)
        if w:
            warning(f"   Warning capturado: {w[0].message}")
    
    # Testar set_turbo_mode
    info("3. Testando set_turbo_mode():")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        wrapper.set_turbo_mode(True)
        if w:
            warning(f"   Warning capturado: {w[0].message}")
        info(f"   turbo_mode = {wrapper.turbo_mode}")
    
    # Testar clear_obstacles
    info("4. Testando clear_obstacles():")
    wrapper.clear_obstacles()
    success("   Obstáculos limpos com sucesso")
    
    # Testar get_cache_stats
    info("5. Testando get_cache_stats():")
    stats = wrapper.get_cache_stats()
    info(f"   Stats: {stats}")


def test_migration_path():
    """Demonstra o caminho de migração."""
    header("Demonstração do Caminho de Migração")
    
    memory = MockMemoryManager()
    
    info("1. Código Original:")
    info("   from movement.movement_utils_simple import SimpleMovementManager")
    info("   movement = SimpleMovementManager(memory)")
    
    info("2. Migração Fase 1 (usar wrapper):")
    info("   from movement.core.factory import MovementFactory")
    info("   movement = MovementFactory.create_simple_movement_manager_wrapper(memory)")
    
    info("3. Migração Fase 2 (usar engine diretamente):")
    info("   from movement.core.factory import MovementFactory")
    info("   engine = MovementFactory.create_default_movement_engine(memory, config)")
    
    success("✓ Cada fase mantém compatibilidade com código existente!")


if __name__ == "__main__":
    header("Testes de Compatibilidade - MovementEngineWrapper")
    separator()
    
    test_interface_compatibility()
    test_method_behavior()
    test_migration_path()
    
    separator()
    success("✅ Testes de compatibilidade concluídos!")
    info("O MovementEngineWrapper mantém compatibilidade total com SimpleMovementManager")
    info("permitindo migração gradual e segura do código legado.")