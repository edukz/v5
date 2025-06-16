"""
Wrapper para integração do timing adaptativo com sistemas existentes.
"""

import time
import functools
from typing import Callable, Any, Dict, Optional
from ..core.timing_engine import AdaptiveTimingEngine
from ..core.interfaces import LagContext
from utils.unified_logging import get_logger


class TimingWrapper:
    """
    Wrapper que adiciona timing adaptativo a funções existentes.
    """
    
    def __init__(self, timing_engine: AdaptiveTimingEngine):
        self.timing_engine = timing_engine
        self.logger = get_logger('TimingWrapper')
        self._wrapped_functions = {}
    
    def adaptive_timing(self, action_type: str, measure_success: Callable = None):
        """
        Decorator que adiciona timing adaptativo a uma função.
        
        Args:
            action_type: Tipo da ação para otimização
            measure_success: Função que determina se ação foi bem-sucedida
        """
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                # Obter delay ótimo
                optimal_delay = self.timing_engine.get_optimal_delay(action_type)
                
                # Executar função
                start_time = time.perf_counter()
                try:
                    result = func(*args, **kwargs)
                    success = True
                    
                    # Verificar sucesso se função fornecida
                    if measure_success:
                        success = measure_success(result, *args, **kwargs)
                    
                except Exception as e:
                    result = None
                    success = False
                    self.logger.error(f"Erro na execução de {func.__name__}: {e}")
                
                # Medir tempo real
                actual_time = time.perf_counter() - start_time
                
                # Aguardar delay otimizado
                time.sleep(optimal_delay)
                
                # Registrar resultado para aprendizado
                self.timing_engine.record_action_result(
                    action_type=action_type,
                    expected_delay=optimal_delay,
                    actual_delay=actual_time,
                    success=success,
                    context={
                        'function_name': func.__name__,
                        'args_count': len(args),
                        'kwargs_count': len(kwargs)
                    }
                )
                
                return result
            
            # Registrar função wrappada
            self._wrapped_functions[func.__name__] = {
                'original_function': func,
                'action_type': action_type,
                'wrapper': wrapper
            }
            
            return wrapper
        return decorator
    
    def wrap_existing_function(self, func: Callable, action_type: str, 
                             measure_success: Callable = None) -> Callable:
        """
        Aplica wrapper a função existente.
        """
        return self.adaptive_timing(action_type, measure_success)(func)
    
    def create_timed_action(self, action_type: str, base_delay: float = None):
        """
        Cria uma ação temporizada simples.
        
        Args:
            action_type: Tipo da ação
            base_delay: Delay base (opcional, usa otimizado se None)
        """
        def timed_action(func: Callable = None):
            delay = base_delay if base_delay is not None else self.timing_engine.get_optimal_delay(action_type)
            
            start_time = time.perf_counter()
            
            # Executar função se fornecida
            result = None
            success = True
            if func:
                try:
                    result = func()
                except Exception as e:
                    success = False
                    self.logger.error(f"Erro na ação {action_type}: {e}")
            
            # Aguardar delay
            time.sleep(delay)
            
            # Registrar resultado
            actual_time = time.perf_counter() - start_time - delay
            self.timing_engine.record_action_result(
                action_type=action_type,
                expected_delay=delay,
                actual_delay=actual_time,
                success=success
            )
            
            return result
        
        return timed_action
    
    def get_wrapped_functions(self) -> Dict[str, Any]:
        """Retorna informações sobre funções wrappadas."""
        return self._wrapped_functions


class BattleSystemIntegration:
    """Integração específica com o sistema de batalha."""
    
    def __init__(self, timing_engine: AdaptiveTimingEngine):
        self.timing_engine = timing_engine
        self.wrapper = TimingWrapper(timing_engine)
        self.logger = get_logger('BattleSystemIntegration')
    
    def integrate_with_battle_system(self, battle_system):
        """Integra timing adaptativo com sistema de batalha."""
        try:
            # Wrapper para métodos de ataque
            if hasattr(battle_system, 'attack'):
                original_attack = battle_system.attack
                battle_system.attack = self.wrapper.adaptive_timing(
                    'battle_attack',
                    self._measure_attack_success
                )(original_attack)
            
            # Wrapper para uso de items
            if hasattr(battle_system, 'use_item'):
                original_use_item = battle_system.use_item
                battle_system.use_item = self.wrapper.adaptive_timing(
                    'item_use',
                    self._measure_item_success
                )(original_use_item)
            
            # Wrapper para cast de skills
            if hasattr(battle_system, 'cast_skill'):
                original_cast_skill = battle_system.cast_skill
                battle_system.cast_skill = self.wrapper.adaptive_timing(
                    'skill_cast',
                    self._measure_skill_success
                )(original_cast_skill)
            
            self.logger.info("Integração com sistema de batalha concluída")
            
        except Exception as e:
            self.logger.error(f"Erro na integração com batalha: {e}")
    
    def _measure_attack_success(self, result, *args, **kwargs) -> bool:
        """Mede sucesso de ataque."""
        # Implementar lógica específica para medir sucesso
        # Por exemplo, verificar se dano foi causado
        return result is not None and result.get('success', True)
    
    def _measure_item_success(self, result, *args, **kwargs) -> bool:
        """Mede sucesso de uso de item."""
        return result is not None and result.get('used', True)
    
    def _measure_skill_success(self, result, *args, **kwargs) -> bool:
        """Mede sucesso de cast de skill."""
        return result is not None and result.get('cast', True)


class MovementSystemIntegration:
    """Integração específica com o sistema de movimento."""
    
    def __init__(self, timing_engine: AdaptiveTimingEngine):
        self.timing_engine = timing_engine
        self.wrapper = TimingWrapper(timing_engine)
        self.logger = get_logger('MovementSystemIntegration')
    
    def integrate_with_movement_system(self, movement_system):
        """Integra timing adaptativo com sistema de movimento."""
        try:
            # Wrapper para movimentos
            if hasattr(movement_system, 'move'):
                original_move = movement_system.move
                movement_system.move = self.wrapper.adaptive_timing(
                    'movement',
                    self._measure_movement_success
                )(original_move)
            
            # Wrapper para navegação de menu
            if hasattr(movement_system, 'navigate_menu'):
                original_navigate = movement_system.navigate_menu
                movement_system.navigate_menu = self.wrapper.adaptive_timing(
                    'menu_navigation',
                    self._measure_navigation_success
                )(original_navigate)
            
            self.logger.info("Integração com sistema de movimento concluída")
            
        except Exception as e:
            self.logger.error(f"Erro na integração com movimento: {e}")
    
    def _measure_movement_success(self, result, *args, **kwargs) -> bool:
        """Mede sucesso de movimento."""
        return result is not None and result.get('moved', True)
    
    def _measure_navigation_success(self, result, *args, **kwargs) -> bool:
        """Mede sucesso de navegação."""
        return result is not None and result.get('navigated', True)


class GlobalIntegration:
    """Integração global do timing adaptativo."""
    
    def __init__(self):
        self.timing_engine: Optional[AdaptiveTimingEngine] = None
        self.integrations = {}
        self.logger = get_logger('GlobalIntegration')
    
    def initialize(self, config: Dict[str, Any] = None):
        """Inicializa sistema de timing adaptativo global."""
        try:
            # Criar timing engine
            self.timing_engine = AdaptiveTimingEngine(config)
            
            # Registrar detectores
            self._register_detectors()
            
            # Registrar otimizador
            self._register_optimizer()
            
            # Iniciar monitoramento
            self.timing_engine.start_monitoring()
            
            self.logger.info("Sistema de timing adaptativo inicializado globalmente")
            
        except Exception as e:
            self.logger.error(f"Erro na inicialização global: {e}")
    
    def _register_detectors(self):
        """Registra detectores disponíveis."""
        try:
            from ..detectors.network_detector import NetworkLatencyDetector
            from ..detectors.system_detector import SystemPerformanceDetector
            from ..detectors.game_detector import GameResponseDetector
            
            # Network detector
            network_detector = NetworkLatencyDetector()
            if network_detector.is_available():
                self.timing_engine.register_detector('network', network_detector)
            
            # System detector
            system_detector = SystemPerformanceDetector()
            if system_detector.is_available():
                self.timing_engine.register_detector('system', system_detector)
            
            # Game detector
            game_detector = GameResponseDetector()
            if game_detector.is_available():
                self.timing_engine.register_detector('game', game_detector)
            
        except Exception as e:
            self.logger.error(f"Erro ao registrar detectores: {e}")
    
    def _register_optimizer(self):
        """Registra otimizador."""
        try:
            from ..optimizers.timing_optimizer import TimingOptimizer
            
            optimizer = TimingOptimizer('adaptive')
            self.timing_engine.register_optimizer(optimizer)
            
        except Exception as e:
            self.logger.error(f"Erro ao registrar otimizador: {e}")
    
    def integrate_battle_system(self, battle_system):
        """Integra com sistema de batalha."""
        if not self.timing_engine:
            self.logger.error("Timing engine não inicializado")
            return
        
        integration = BattleSystemIntegration(self.timing_engine)
        integration.integrate_with_battle_system(battle_system)
        self.integrations['battle'] = integration
    
    def integrate_movement_system(self, movement_system):
        """Integra com sistema de movimento."""
        if not self.timing_engine:
            self.logger.error("Timing engine não inicializado")
            return
        
        integration = MovementSystemIntegration(self.timing_engine)
        integration.integrate_with_movement_system(movement_system)
        self.integrations['movement'] = integration
    
    def get_timing_engine(self) -> Optional[AdaptiveTimingEngine]:
        """Retorna instância do timing engine."""
        return self.timing_engine
    
    def shutdown(self):
        """Finaliza sistema de timing adaptativo."""
        if self.timing_engine:
            self.timing_engine.stop_monitoring()
            self.timing_engine = None
        
        self.integrations.clear()
        self.logger.info("Sistema de timing adaptativo finalizado")


# Instância global
global_integration = GlobalIntegration()