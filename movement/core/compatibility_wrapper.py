"""
Wrapper de compatibilidade para migração gradual de SimpleMovementManager para MovementEngine.
"""
import warnings
from typing import Dict, Optional, Set, Tuple, List
import time

from .factory import MovementFactory
from .interfaces import IMovementController
from ..pathfinding.cache import PathCache
from utils.unified_logging import get_module_logger


class MovementEngineWrapper:
    """
    Wrapper que mantém a interface do SimpleMovementManager mas usa MovementEngine internamente.
    Facilita a migração gradual do código legado.
    """
    
    def __init__(self, memory_manager, config_path="config/config.json"):
        """
        Inicializa o wrapper mantendo a mesma assinatura do SimpleMovementManager.
        
        Args:
            memory_manager: Gerenciador de memória
            config_path: Caminho do arquivo de configuração
        """
        self.memory = memory_manager
        self.config_path = config_path
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        
        # Importar config
        from config.config_utils import get_config
        self.config = get_config(config_path)
        
        # Criar MovementEngine usando factory
        self._engine = MovementFactory.create_default_movement_engine(
            memory_manager=memory_manager,
            config=self.config,
            use_cache=True
        )
        
        # Manter compatibilidade com atributos do SimpleMovementManager
        self._setup_compatibility_attributes()
        
        self.logger.info("MovementEngineWrapper inicializado (modo compatibilidade)")
    
    def _setup_compatibility_attributes(self):
        """Configura atributos para manter compatibilidade."""
        # Atributos de configuração
        self.include_z = self.config.get("include_z", True)
        self.playback_timeout = self.config.get("playback_timeout", 1.0)
        self.playback_delay = self.config.get("playback_delay", 0.2)
        
        # Timings
        self.key_press_duration = 0.02
        self.movement_wait_time = self.config.get('movement_wait_time', 0.12)
        self.post_move_delay = self.config.get('post_move_delay', 0.03)
        self.obstacle_reaction_time = self.config.get('obstacle_reaction_time', 0.05)
        
        # Variação aleatória
        self.enable_random_variation = self.config.get('enable_random_variation', True)
        self.variation_factor = self.config.get('variation_factor', 0.10)
        
        # Estado
        self.current_pos = None
        self.movement_count = 0
        self.turbo_mode = False
        
        # PathCache - criar um wrapper
        self._path_cache_internal = None
        
        # Obstacle tracker - acessar através do adaptador
        if hasattr(self._engine.obstacle_tracker, 'tracker'):
            self.obstacle_tracker = self._engine.obstacle_tracker.tracker
        else:
            # Criar um mock básico se necessário
            from ..obstacles.tracker import ObstacleTracker
            self.obstacle_tracker = ObstacleTracker(self.logger)
    
    @property
    def path_cache(self):
        """Propriedade para compatibilidade com path_cache."""
        if self._path_cache_internal is None:
            self._path_cache_internal = PathCache()
        return self._path_cache_internal
    
    def update_position(self) -> Dict[str, int]:
        """
        Atualiza a posição atual lendo da memória.
        Mantém compatibilidade com SimpleMovementManager.
        """
        pos = self._engine.position_provider.update_position()
        self.current_pos = pos
        return pos
    
    def move_to(self, target: Dict[str, int], use_pathfinding: bool = None) -> bool:
        """
        Move o personagem para a posição alvo.
        
        Args:
            target: Posição alvo {x, y, [z]}
            use_pathfinding: DEPRECATED - pathfinding está sempre ativo
            
        Returns:
            True se executou o movimento com sucesso
        """
        if use_pathfinding is False:
            warnings.warn(
                "use_pathfinding=False está deprecado. Pathfinding está sempre ativo.",
                DeprecationWarning,
                stacklevel=2
            )
        
        # Atualizar contador para compatibilidade
        result = self._engine.move_to(target)
        self.movement_count = self._engine.movement_count
        
        return result
    
    def move_to_single_sqm(self, target: Dict[str, int], smooth_mode: bool = True) -> bool:
        """
        Move o personagem exatamente 1 SQM.
        
        Args:
            target: Posição alvo {x, y, [z]}
            smooth_mode: Se True, usa movimento mais suave (ignorado, sempre suave)
            
        Returns:
            True se o movimento foi executado com sucesso
        """
        if not smooth_mode:
            warnings.warn(
                "smooth_mode=False está deprecado. Movimento sempre usa modo suave.",
                DeprecationWarning,
                stacklevel=2
            )
        
        result = self._engine.move_single_step(target)
        self.movement_count = self._engine.movement_count
        
        return result
    
    def set_turbo_mode(self, enabled: bool) -> None:
        """
        Ativa/desativa modo turbo.
        DEPRECATED: Use configurações no MovementEngine.
        """
        warnings.warn(
            "set_turbo_mode está deprecado. Configure timings diretamente no engine.",
            DeprecationWarning,
            stacklevel=2
        )
        self.turbo_mode = enabled
        
        if enabled:
            # Ajustar configurações do engine
            self._engine.movement_wait_time = 0.1
            self._engine.post_move_delay = 0.02
            self._engine.obstacle_reaction_time = 0.03
            self._engine.variation_factor = 0.05
            self.logger.info("⚡ MODO TURBO ATIVADO (via wrapper)")
        else:
            # Restaurar valores normais
            self._engine.movement_wait_time = 0.12
            self._engine.post_move_delay = 0.03
            self._engine.obstacle_reaction_time = 0.05
            self._engine.variation_factor = 0.10
            self.logger.info("Modo turbo desativado (via wrapper)")
    
    def clear_obstacles(self) -> None:
        """Limpa apenas obstáculos dinâmicos."""
        self._engine.obstacle_tracker.clear_dynamic_obstacles()
        self.logger.debug("Obstáculos dinâmicos limpos (via wrapper)")
        
        # Limpar cache se existir
        if hasattr(self._engine, 'path_cache') and self._engine.path_cache:
            self._engine.path_cache.clear()
    
    def get_cache_stats(self) -> Dict[str, float]:
        """
        Retorna as estatísticas do cache de pathfinding.
        """
        stats = self._engine.get_movement_stats()
        return stats.get('cache_stats', {
            'hits': 0,
            'misses': 0,
            'total': 0,
            'hit_rate': 0,
            'size': 0,
            'max_size': 0
        })
    
    # Métodos privados para compatibilidade
    def _check_movement_success(self, expected_pos: Dict[str, int], timeout: float = 0.3) -> bool:
        """Método privado mantido para compatibilidade."""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            current = self.update_position()
            if current['x'] == expected_pos['x'] and current['y'] == expected_pos['y']:
                return True
            time.sleep(0.02)
        
        return False
    
    def _find_local_detour(self, current_pos: Tuple[int, int], blocked_pos: Tuple[int, int], 
                          original_target: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Método privado mantido para compatibilidade."""
        # Usar pathfinder do engine para encontrar desvio
        obstacles = self._engine.obstacle_tracker.get_all_obstacles()
        obstacles.add(blocked_pos)
        
        path = self._engine.pathfinder.find_path(current_pos, original_target, obstacles)
        return path[:5] if path else []  # Retornar apenas primeiros passos
    
    def __getattr__(self, name):
        """
        Redireciona atributos não encontrados para o engine interno.
        Útil para manter compatibilidade com código que acessa atributos internos.
        """
        if hasattr(self._engine, name):
            return getattr(self._engine, name)
        raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{name}'")