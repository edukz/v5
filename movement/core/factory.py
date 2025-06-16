"""
Factory para criação de componentes de movimento.
"""
from typing import Optional, Dict, Union

from .movement_engine import MovementEngine
from .adapters import (
    AStarAdapter, PathCacheAdapter, ObstacleTrackerAdapter,
    KeyboardInputController, MemoryPositionProvider
)
from .interfaces import IMovementController, IMovementStrategy
from .strategies import (
    DirectMovementStrategy, PathfindingMovementStrategy,
    CautiousMovementStrategy, TurboMovementStrategy
)
from utils.unified_logging import get_module_logger


class MovementFactory:
    """Factory para criar e configurar o sistema de movimento."""
    
    @staticmethod
    def create_default_movement_engine(
        memory_manager,
        config,
        use_cache: bool = True,
        cache_size: int = 100,
        cache_ttl: float = 30.0
    ) -> IMovementController:
        """
        Cria um MovementEngine com configuração padrão.
        
        Args:
            memory_manager: Gerenciador de memória
            config: Configuração do sistema
            use_cache: Se deve usar cache de pathfinding
            cache_size: Tamanho máximo do cache
            cache_ttl: Time-to-live do cache em segundos
            
        Returns:
            MovementEngine configurado
        """
        logger = get_module_logger(__name__, "MovementFactory")
        
        # Criar componentes
        position_provider = MemoryPositionProvider(memory_manager, config)
        
        # Criar input controller baseado na configuração
        smooth_diagonal_delay = config.get('smooth_diagonal_delay', 0.02)
        
        # Usar sempre controlador tradicional (background input removido)
        input_controller = KeyboardInputController(smooth_diagonal_delay)
        logger.info("📋 Usando KeyboardInputController")
        
        obstacle_tracker = ObstacleTrackerAdapter(logger)
        
        # Cache opcional
        path_cache = None
        if use_cache:
            path_cache = PathCacheAdapter(cache_size, cache_ttl)
        
        # Pathfinder com cache
        pathfinder = AStarAdapter(max_search_area=50, path_cache=path_cache)
        
        # Configurações do engine
        engine_config = {
            'movement_wait_time': config.get('movement_wait_time', 0.12),
            'post_move_delay': config.get('post_move_delay', 0.03),
            'obstacle_reaction_time': config.get('obstacle_reaction_time', 0.05),
            'enable_random_variation': config.get('enable_random_variation', True),
            'variation_factor': config.get('variation_factor', 0.10)
        }
        
        # Criar engine
        engine = MovementEngine(
            position_provider=position_provider,
            input_controller=input_controller,
            pathfinder=pathfinder,
            obstacle_tracker=obstacle_tracker,
            path_cache=path_cache,
            config=engine_config
        )
        
        logger.info("MovementEngine criado com sucesso via Factory")
        return engine
    
    @staticmethod
    def create_simple_movement_manager_wrapper(memory_manager, config_path: str = "config/config.json"):
        """
        Cria um wrapper que mantém compatibilidade com SimpleMovementManager.
        
        Este método facilita a migração gradual do código legado.
        """
        from .compatibility_wrapper import MovementEngineWrapper
        
        # Retorna o wrapper que usa MovementEngine internamente
        # mas mantém a interface do SimpleMovementManager
        return MovementEngineWrapper(memory_manager, config_path)
    
    @staticmethod
    def create_legacy_movement_manager(memory_manager, config_path: str = "config/config.json"):
        """
        Cria o SimpleMovementManager original (legado).
        
        DEPRECATED: Use create_simple_movement_manager_wrapper() ou create_default_movement_engine().
        """
        import warnings
        warnings.warn(
            "create_legacy_movement_manager está deprecado. Use create_simple_movement_manager_wrapper().",
            DeprecationWarning,
            stacklevel=2
        )
        
        from ..movement_utils_simple import SimpleMovementManager
        return SimpleMovementManager(memory_manager, config_path)
    
    @staticmethod
    def create_movement_engine_with_strategy(
        memory_manager,
        config,
        strategy: Union[IMovementStrategy, str],
        strategy_config: Optional[Dict] = None,
        use_cache: bool = True,
        cache_size: int = 100,
        cache_ttl: float = 30.0
    ) -> IMovementController:
        """
        Cria um MovementEngine com estratégia específica.
        
        Args:
            memory_manager: Gerenciador de memória
            config: Configuração do sistema
            strategy: Estratégia de movimento (instância ou nome)
            strategy_config: Configuração específica da estratégia
            use_cache: Se deve usar cache de pathfinding
            cache_size: Tamanho máximo do cache
            cache_ttl: Time-to-live do cache em segundos
            
        Returns:
            MovementEngine configurado com estratégia
        """
        logger = get_module_logger(__name__, "MovementFactory")
        
        # Criar estratégia se foi passado como string
        if isinstance(strategy, str):
            strategy_instance = MovementFactory.create_strategy(strategy, strategy_config, memory_manager, config)
        else:
            strategy_instance = strategy
        
        # Criar componentes base
        position_provider = MemoryPositionProvider(memory_manager, config)
        
        # Criar input controller
        smooth_diagonal_delay = config.get('smooth_diagonal_delay', 0.02)
        
        # Usar sempre controlador tradicional (background input removido)
        input_controller = KeyboardInputController(smooth_diagonal_delay)
        logger.info(f"📋 KeyboardInputController com estratégia {strategy_instance.get_strategy_name()}")
        
        obstacle_tracker = ObstacleTrackerAdapter(logger)
        
        # Cache opcional
        path_cache = None
        if use_cache:
            path_cache = PathCacheAdapter(cache_size, cache_ttl)
        
        # Pathfinder
        pathfinder = AStarAdapter(max_search_area=50, path_cache=path_cache)
        
        # Configurações do engine adaptadas para estratégia
        engine_config = MovementFactory._adapt_config_for_strategy(config, strategy_instance)
        
        # Criar engine com estratégia
        engine = MovementEngine(
            position_provider=position_provider,
            input_controller=input_controller,
            pathfinder=pathfinder,
            obstacle_tracker=obstacle_tracker,
            path_cache=path_cache,
            movement_strategy=strategy_instance,
            config=engine_config
        )
        
        logger.info(f"MovementEngine criado com estratégia '{strategy_instance.get_strategy_name()}'")
        return engine
    
    @staticmethod
    def create_strategy(
        strategy_name: str, 
        config: Optional[Dict] = None,
        memory_manager = None,
        system_config = None
    ) -> IMovementStrategy:
        """
        Cria instância de estratégia baseada no nome.
        
        Args:
            strategy_name: Nome da estratégia
            config: Configuração da estratégia
            memory_manager: Gerenciador de memória (para estratégias que precisam)
            system_config: Configuração do sistema
            
        Returns:
            Instância da estratégia
        """
        logger = get_module_logger(__name__, "MovementFactory")
        strategy_config = config or {}
        
        if strategy_name == "direct":
            return DirectMovementStrategy(strategy_config)
        
        elif strategy_name == "pathfinding":
            # PathfindingStrategy precisa de dependências
            if memory_manager and system_config:
                obstacle_tracker = ObstacleTrackerAdapter(logger)
                pathfinder = AStarAdapter(max_search_area=50)
                return PathfindingMovementStrategy(pathfinder, obstacle_tracker, strategy_config)
            else:
                logger.warning("PathfindingStrategy requer memory_manager e system_config, usando DirectStrategy")
                return DirectMovementStrategy(strategy_config)
        
        elif strategy_name == "cautious":
            obstacle_tracker = None
            if memory_manager:
                obstacle_tracker = ObstacleTrackerAdapter(logger)
            return CautiousMovementStrategy(obstacle_tracker, strategy_config)
        
        elif strategy_name == "turbo":
            return TurboMovementStrategy(strategy_config)
        
        else:
            logger.warning(f"Estratégia desconhecida '{strategy_name}', usando 'direct'")
            return DirectMovementStrategy(strategy_config)
    
    @staticmethod
    def get_available_strategies() -> Dict[str, str]:
        """
        Retorna lista de estratégias disponíveis.
        
        Returns:
            Dicionário {nome: descrição}
        """
        return {
            "direct": "Movimento direto - simples e rápido",
            "pathfinding": "A* pathfinding - ótimo para ambientes complexos",
            "cautious": "Movimento cauteloso - máxima segurança",
            "turbo": "Movimento turbo - máxima velocidade"
        }
    
    @staticmethod
    def _adapt_config_for_strategy(base_config: Dict, strategy: IMovementStrategy) -> Dict:
        """
        Adapta configuração base para estratégia específica.
        
        Args:
            base_config: Configuração base do sistema
            strategy: Instância da estratégia
            
        Returns:
            Configuração adaptada
        """
        strategy_name = strategy.get_strategy_name()
        
        # Configuração base
        engine_config = {
            'movement_wait_time': base_config.get('movement_wait_time', 0.12),
            'post_move_delay': base_config.get('post_move_delay', 0.03),
            'obstacle_reaction_time': base_config.get('obstacle_reaction_time', 0.05),
            'enable_random_variation': base_config.get('enable_random_variation', True),
            'variation_factor': base_config.get('variation_factor', 0.10)
        }
        
        # Adaptações específicas por estratégia
        if strategy_name == "turbo_movement":
            # Turbo: reduzir delays para máxima velocidade
            engine_config.update({
                'movement_wait_time': min(engine_config['movement_wait_time'], 0.06),
                'post_move_delay': min(engine_config['post_move_delay'], 0.01),
                'obstacle_reaction_time': min(engine_config['obstacle_reaction_time'], 0.02),
                'variation_factor': min(engine_config['variation_factor'], 0.05)
            })
        
        elif strategy_name == "cautious_movement":
            # Cautious: aumentar delays para segurança
            engine_config.update({
                'movement_wait_time': max(engine_config['movement_wait_time'], 0.20),
                'post_move_delay': max(engine_config['post_move_delay'], 0.08),
                'obstacle_reaction_time': max(engine_config['obstacle_reaction_time'], 0.15),
                'variation_factor': max(engine_config['variation_factor'], 0.15)
            })
        
        elif strategy_name == "pathfinding_astar":
            # Pathfinding: balanceado com foco em precisão
            engine_config.update({
                'movement_wait_time': engine_config['movement_wait_time'],  # Manter padrão
                'post_move_delay': max(engine_config['post_move_delay'], 0.05),  # Pouco mais de delay para validação
                'obstacle_reaction_time': max(engine_config['obstacle_reaction_time'], 0.08),  # Mais tempo para recalcular
            })
        
        return engine_config