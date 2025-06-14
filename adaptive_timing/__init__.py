"""
Adaptive Timing System
======================

Sistema avançado de timing adaptativo que ajusta automaticamente delays
baseado em condições de lag em tempo real.

Características:
- Detecção multi-camada de latência (rede, sistema, jogo)
- Otimização em tempo real de delays
- Aprendizado baseado em feedback
- Integração seamless com sistemas existentes
- Dashboard de métricas de performance

Módulos:
- core: Classe principal e interfaces
- detectors: Detectores de lag específicos
- optimizers: Motores de otimização
- analytics: Sistema de análise e métricas
- integration: Wrappers para integração
"""

from .core.timing_engine import AdaptiveTimingEngine

# Funções auxiliares de inicialização e integração
def initialize_adaptive_timing(config_file: str = "config/adaptive_timing.json"):
    """Inicializa o sistema de timing adaptativo."""
    try:
        import json
        import os
        
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
        else:
            config = {}
        
        engine = AdaptiveTimingEngine(config)
        _global_timing_engine = engine
        return engine
    except Exception as e:
        return None

def get_timing_engine():
    """Retorna a instância global do timing engine."""
    return getattr(get_timing_engine, '_engine', None)

def get_optimal_delay(action_type: str = "default") -> float:
    """Obtém delay ótimo para um tipo de ação."""
    engine = get_timing_engine()
    if engine:
        return engine.get_optimal_delay(action_type)
    return 0.5  # Default fallback

def record_action_result(action_type: str, duration: float, success: bool):
    """Registra resultado de uma ação para aprendizado."""
    engine = get_timing_engine()
    if engine:
        engine.record_measurement(action_type, duration, success)

from .core.interfaces import (
    ITimingDetector, ITimingOptimizer, ITimingAnalytics,
    LagContext, TimingMeasurement, TimingProfile,
    TimingException, DetectorNotAvailableError
)

# Imports opcionais - carregam apenas se disponíveis
try:
    from .detectors.network_detector import NetworkLatencyDetector
except ImportError:
    NetworkLatencyDetector = None

try:
    from .detectors.system_detector import SystemPerformanceDetector
except ImportError:
    SystemPerformanceDetector = None

try:
    from .detectors.game_detector import GameResponseDetector
except ImportError:
    GameResponseDetector = None

try:
    from .optimizers.timing_optimizer import TimingOptimizer
except ImportError:
    TimingOptimizer = None

try:
    from .analytics.timing_analytics import TimingAnalytics
except ImportError:
    TimingAnalytics = None

try:
    from .integration.timing_wrapper import TimingWrapper, global_integration
except ImportError:
    TimingWrapper = None
    global_integration = None

__version__ = "1.0.0"
__author__ = "PokeTibia Bot Team"

__all__ = [
    # Core components
    'AdaptiveTimingEngine',
    'initialize_adaptive_timing',
    'get_timing_engine',
    'get_optimal_delay',
    'record_action_result',
    
    # Interfaces and data classes
    'ITimingDetector',
    'ITimingOptimizer', 
    'ITimingAnalytics',
    'LagContext',
    'TimingMeasurement',
    'TimingProfile',
    'TimingException',
    'DetectorNotAvailableError',
    
    # Detectors
    'NetworkLatencyDetector',
    'SystemPerformanceDetector',
    'GameResponseDetector',
    
    # Optimizer
    'TimingOptimizer',
    
    # Analytics
    'TimingAnalytics',
    
    # Integration
    'TimingWrapper',
    'global_integration'
]