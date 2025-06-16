"""
Motor principal do sistema de timing adaptativo.
"""

import time
import threading
from typing import Dict, List, Optional, Callable, Any
from collections import defaultdict, deque
from dataclasses import asdict

from .interfaces import (
    ITimingDetector, ITimingOptimizer, ITimingAnalytics,
    LagContext, TimingMeasurement, TimingProfile,
    TimingException, DetectorNotAvailableError
)
from utils.unified_logging import get_logger


class AdaptiveTimingEngine:
    """
    Motor principal do sistema de timing adaptativo.
    
    Coordena detectores, otimizadores e analytics para fornecer
    timing ótimo em tempo real.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.logger = get_logger('AdaptiveTimingEngine')
        self.config = config or self._load_default_config()
        
        # Detectores de lag
        self.detectors: Dict[str, ITimingDetector] = {}
        
        # Otimizador
        self.optimizer: Optional[ITimingOptimizer] = None
        
        # Analytics
        self.analytics: Optional[ITimingAnalytics] = None
        
        # Perfis de timing por tipo de ação
        self.timing_profiles: Dict[str, TimingProfile] = self._create_default_profiles()
        
        # Estado do sistema
        self.current_lag_context: Optional[LagContext] = None
        self.last_measurements: deque = deque(maxlen=100)
        self.is_running = False
        self.measurement_thread: Optional[threading.Thread] = None
        
        # Cache de timing otimizado
        self.timing_cache: Dict[str, float] = {}
        self.cache_expiry: Dict[str, float] = {}
        
        # Callbacks para notificações
        self.lag_callbacks: List[Callable] = []
        
        # Inicialização automática se habilitada
        self._auto_initialize()
        
        self.logger.info("Adaptive Timing Engine inicializado")
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Carrega configuração do arquivo ou usa padrão."""
        default_config = {
            'measurement_interval': 1.0,  # Intervalo de medição em segundos
            'cache_ttl': 5.0,  # TTL do cache em segundos
            'min_confidence': 0.6,  # Confiança mínima para usar medições
            'safety_margin': 1.2,  # Margem de segurança padrão
            'adaptive_learning': True,  # Ativar aprendizado adaptativo
            'max_lag_factor': 3.0,  # Fator máximo de lag permitido
            'default_timeout': 5.0  # Timeout padrão para ações
        }
        
        try:
            import json
            import os
            config_path = "config/adaptive_timing.json"
            
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                
                # Mesclar configuração do arquivo com padrão
                loaded_config = file_config.get('adaptive_timing', {})
                default_config.update(loaded_config)
                
                self.logger.info(f"Configuração carregada de {config_path}")
            else:
                self.logger.warning(f"Arquivo {config_path} não encontrado, usando configuração padrão")
                
        except Exception as e:
            self.logger.warning(f"Erro ao carregar configuração: {e}, usando padrão")
        
        return default_config
    
    def _create_default_profiles(self) -> Dict[str, TimingProfile]:
        """Cria perfis de timing a partir da configuração ou usa padrões."""
        profiles = {}
        
        # Perfis padrão
        default_profiles = {
            'movement': {
                'base_delay': 0.2,
                'min_delay': 0.05,
                'max_delay': 2.0,
                'safety_margin': 1.1,
                'priority': 1
            },
            'battle_attack': {
                'base_delay': 0.8,
                'min_delay': 0.3,
                'max_delay': 3.0,
                'safety_margin': 1.2,
                'priority': 2
            },
            'item_use': {
                'base_delay': 0.5,
                'min_delay': 0.2,
                'max_delay': 2.5,
                'safety_margin': 1.15,
                'priority': 1
            },
            'menu_navigation': {
                'base_delay': 0.3,
                'min_delay': 0.1,
                'max_delay': 1.5,
                'safety_margin': 1.0,
                'priority': 1
            },
            'skill_cast': {
                'base_delay': 1.0,
                'min_delay': 0.5,
                'max_delay': 4.0,
                'safety_margin': 1.3,
                'priority': 3
            }
        }
        
        # Usar perfis da configuração se disponível
        config_profiles = self.config.get('timing_profiles', {})
        
        for action_type, default_profile in default_profiles.items():
            # Mesclar com configuração carregada
            profile_config = config_profiles.get(action_type, {})
            merged_config = {**default_profile, **profile_config}
            
            profiles[action_type] = TimingProfile(
                action_type=action_type,
                base_delay=merged_config['base_delay'],
                min_delay=merged_config['min_delay'],
                max_delay=merged_config['max_delay'],
                safety_margin=merged_config['safety_margin'],
                priority=merged_config.get('priority', 1)
            )
        
        # Adicionar perfis extras da configuração
        for action_type, profile_config in config_profiles.items():
            if action_type not in profiles:
                profiles[action_type] = TimingProfile(
                    action_type=action_type,
                    base_delay=profile_config['base_delay'],
                    min_delay=profile_config['min_delay'],
                    max_delay=profile_config['max_delay'],
                    safety_margin=profile_config['safety_margin'],
                    priority=profile_config.get('priority', 1)
                )
        
        return profiles
    
    def register_detector(self, name: str, detector: ITimingDetector):
        """Registra um detector de lag."""
        if not detector.is_available():
            raise DetectorNotAvailableError(f"Detector {name} não está disponível")
        
        self.detectors[name] = detector
        self.logger.info(f"Detector '{name}' registrado: {detector.get_detector_type()}")
    
    def register_optimizer(self, optimizer: ITimingOptimizer):
        """Registra otimizador de timing."""
        self.optimizer = optimizer
        self.logger.info(f"Otimizador registrado: {optimizer.get_optimization_strategy()}")
    
    def register_analytics(self, analytics: ITimingAnalytics):
        """Registra sistema de analytics."""
        self.analytics = analytics
        self.logger.info("Sistema de analytics registrado")
    
    def add_lag_callback(self, callback: Callable[[LagContext], None]):
        """Adiciona callback para notificações de lag."""
        self.lag_callbacks.append(callback)
    
    def start_monitoring(self):
        """Inicia monitoramento contínuo de lag."""
        if self.is_running:
            self.logger.warning("Monitoramento já está ativo")
            return
        
        self.is_running = True
        self.measurement_thread = threading.Thread(
            target=self._measurement_loop,
            daemon=True
        )
        self.measurement_thread.start()
        self.logger.info("Monitoramento de lag iniciado")
    
    def stop_monitoring(self):
        """Para monitoramento de lag."""
        self.is_running = False
        if self.measurement_thread:
            self.measurement_thread.join(timeout=2.0)
        self.logger.info("Monitoramento de lag parado")
    
    def _measurement_loop(self):
        """Loop principal de medição de lag."""
        while self.is_running:
            try:
                # Medir lag de todos os detectores
                lag_measurements = {}
                total_confidence = 0.0
                
                for name, detector in self.detectors.items():
                    if detector.is_available():
                        lag = detector.measure_lag()
                        confidence = detector.get_confidence()
                        
                        if confidence >= self.config['min_confidence']:
                            lag_measurements[name] = lag
                            total_confidence += confidence
                
                if lag_measurements:
                    # Criar contexto de lag
                    self.current_lag_context = self._create_lag_context(
                        lag_measurements, 
                        total_confidence / len(lag_measurements)
                    )
                    
                    # Notificar callbacks
                    for callback in self.lag_callbacks:
                        try:
                            callback(self.current_lag_context)
                        except Exception as e:
                            self.logger.error(f"Erro em callback de lag: {e}")
                    
                    # Limpar cache se lag mudou significativamente
                    self._invalidate_cache_if_needed()
                
                time.sleep(self.config['measurement_interval'])
                
            except Exception as e:
                self.logger.error(f"Erro no loop de medição: {e}")
                time.sleep(1.0)
    
    def _create_lag_context(self, measurements: Dict[str, float], confidence: float) -> LagContext:
        """Cria contexto de lag baseado nas medições."""
        network_lag = measurements.get('network', 0.0)
        system_lag = measurements.get('system', 0.0)
        game_lag = measurements.get('game', 0.0)
        
        total_lag = max(network_lag, system_lag, game_lag)
        
        return LagContext(
            network_lag=network_lag,
            system_lag=system_lag,
            game_lag=game_lag,
            total_lag=total_lag,
            confidence_score=confidence,
            measurement_timestamp=time.time()
        )
    
    def get_optimal_delay(self, action_type: str, force_refresh: bool = False) -> float:
        """
        Obtém delay ótimo para tipo de ação.
        
        Args:
            action_type: Tipo da ação (movement, battle_attack, etc.)
            force_refresh: Força recálculo ignorando cache
            
        Returns:
            Delay ótimo em segundos
        """
        # Verificar cache
        if not force_refresh and self._is_cache_valid(action_type):
            return self.timing_cache[action_type]
        
        # Obter perfil de timing
        profile = self.timing_profiles.get(action_type)
        if not profile:
            self.logger.warning(f"Perfil não encontrado para ação '{action_type}', usando padrão")
            profile = self._create_default_profile(action_type)
        
        # Calcular delay ótimo
        optimal_delay = self._calculate_optimal_delay(profile)
        
        # Cache resultado
        self.timing_cache[action_type] = optimal_delay
        self.cache_expiry[action_type] = time.time() + self.config['cache_ttl']
        
        return optimal_delay
    
    def _calculate_optimal_delay(self, profile: TimingProfile) -> float:
        """Calcula delay ótimo baseado no perfil e contexto atual."""
        # Se não temos contexto de lag, usar base delay
        if not self.current_lag_context or not self.current_lag_context.is_valid:
            return profile.base_delay
        
        # Usar otimizador se disponível
        if self.optimizer:
            try:
                return self.optimizer.optimize_timing(profile.action_type, self.current_lag_context)
            except Exception as e:
                self.logger.error(f"Erro no otimizador: {e}")
        
        # Fallback para cálculo simples
        lag_factor = 1.0 + (self.current_lag_context.total_lag / 1000.0)  # ms para factor
        lag_factor = min(lag_factor, self.config['max_lag_factor'])
        
        return profile.calculate_adjusted_delay(lag_factor)
    
    def _is_cache_valid(self, action_type: str) -> bool:
        """Verifica se cache é válido para tipo de ação."""
        if action_type not in self.timing_cache:
            return False
        
        expiry_time = self.cache_expiry.get(action_type, 0)
        return time.time() < expiry_time
    
    def _invalidate_cache_if_needed(self):
        """Invalida cache se lag mudou significativamente."""
        if not self.current_lag_context:
            return
        
        # Se lag mudou muito, limpar cache
        if self.current_lag_context.total_lag > 500:  # 500ms
            self.timing_cache.clear()
            self.cache_expiry.clear()
            self.logger.debug("Cache invalidado devido a alto lag")
    
    def _create_default_profile(self, action_type: str) -> TimingProfile:
        """Cria perfil padrão para ação desconhecida."""
        return TimingProfile(
            action_type=action_type,
            base_delay=0.5,
            min_delay=0.1,
            max_delay=2.0,
            safety_margin=self.config['safety_margin']
        )
    
    def record_action_result(self, action_type: str, expected_delay: float, 
                           actual_delay: float, success: bool, context: Dict[str, Any] = None):
        """Registra resultado de uma ação para aprendizado."""
        measurement = TimingMeasurement(
            timestamp=time.time(),
            action_type=action_type,
            measured_delay=actual_delay,
            expected_delay=expected_delay,
            success=success,
            context=context or {}
        )
        
        # Adicionar às medições
        self.last_measurements.append(measurement)
        
        # Registrar no analytics
        if self.analytics:
            self.analytics.record_measurement(measurement)
        
        # Aprender com resultado
        if self.optimizer and self.config['adaptive_learning']:
            self.optimizer.learn_from_result(measurement)
        
        self.logger.debug(f"Resultado registrado: {action_type}, sucesso={success}")
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Retorna resumo de performance do sistema."""
        if not self.analytics:
            return {"error": "Analytics não disponível"}
        
        base_metrics = self.analytics.get_performance_metrics()
        
        # Adicionar métricas do engine
        engine_metrics = {
            'detectors_active': len([d for d in self.detectors.values() if d.is_available()]),
            'current_lag': self.current_lag_context.total_lag if self.current_lag_context else 0,
            'cache_size': len(self.timing_cache),
            'measurements_count': len(self.last_measurements),
            'optimizer_active': self.optimizer is not None,
            'monitoring_active': self.is_running
        }
        
        return {**base_metrics, **engine_metrics}
    
    def create_timing_profile(self, action_type: str, base_delay: float, 
                            min_delay: float = None, max_delay: float = None,
                            safety_margin: float = None) -> TimingProfile:
        """Cria novo perfil de timing personalizado."""
        profile = TimingProfile(
            action_type=action_type,
            base_delay=base_delay,
            min_delay=min_delay or base_delay * 0.3,
            max_delay=max_delay or base_delay * 4.0,
            safety_margin=safety_margin or self.config['safety_margin']
        )
        
        self.timing_profiles[action_type] = profile
        self.logger.info(f"Perfil de timing criado para '{action_type}'")
        
        return profile
    
    def get_timing_insights(self) -> List[str]:
        """Retorna insights sobre timing atual."""
        insights = []
        
        if self.analytics:
            insights.extend(self.analytics.generate_insights())
        
        # Insights do engine
        if self.current_lag_context:
            if self.current_lag_context.total_lag > 1000:
                insights.append("⚠️ Alto lag detectado - considere reduzir atividades")
            elif self.current_lag_context.total_lag < 50:
                insights.append("✅ Baixo lag - condições ótimas para farming")
        
        if len(self.detectors) == 0:
            insights.append("🔧 Nenhum detector ativo - adicione detectores para melhor precisão")
        
        return insights
    
    def _auto_initialize(self):
        """Inicialização automática de componentes."""
        try:
            # Registrar analytics se habilitado
            if self.config.get('analytics', {}).get('enabled', True):
                self._register_analytics()
            
            # Registrar detectores se habilitados
            detector_config = self.config.get('detectors', {})
            self._register_default_detectors(detector_config)
            
            # Registrar otimizador se habilitado
            optimizer_config = self.config.get('optimizer', {})
            if optimizer_config:
                self._register_default_optimizer(optimizer_config)
                
        except Exception as e:
            self.logger.error(f"Erro na inicialização automática: {e}")
    
    def _register_analytics(self):
        """Registra sistema de analytics automaticamente."""
        try:
            from ..analytics.timing_analytics import TimingAnalytics
            
            analytics_config = self.config.get('analytics', {})
            max_measurements = analytics_config.get('max_measurements', 10000)
            
            analytics = TimingAnalytics(max_measurements)
            self.register_analytics(analytics)
            
            self.logger.info("Analytics registrado automaticamente")
            
        except ImportError:
            self.logger.warning("Analytics não disponível - módulo não encontrado")
        except Exception as e:
            self.logger.error(f"Erro ao registrar analytics: {e}")
    
    def _register_default_detectors(self, detector_config: Dict[str, Any]):
        """Registra detectores padrão baseado na configuração."""
        try:
            # Network detector
            if detector_config.get('network', {}).get('enabled', True):
                self._register_network_detector(detector_config['network'])
            
            # System detector  
            if detector_config.get('system', {}).get('enabled', True):
                self._register_system_detector(detector_config['system'])
            
            # Game detector
            if detector_config.get('game', {}).get('enabled', True):
                self._register_game_detector(detector_config['game'])
                
        except Exception as e:
            self.logger.error(f"Erro ao registrar detectores: {e}")
    
    def _register_network_detector(self, config: Dict[str, Any]):
        """Registra detector de rede."""
        try:
            from ..detectors.network_detector import NetworkLatencyDetector
            
            detector = NetworkLatencyDetector(config)
            if detector.is_available():
                self.register_detector('network', detector)
            else:
                self.logger.warning("Network detector não disponível")
                
        except ImportError:
            self.logger.warning("NetworkLatencyDetector não disponível")
        except Exception as e:
            self.logger.error(f"Erro ao registrar network detector: {e}")
    
    def _register_system_detector(self, config: Dict[str, Any]):
        """Registra detector de sistema."""
        try:
            from ..detectors.system_detector import SystemPerformanceDetector
            
            detector = SystemPerformanceDetector(config)
            if detector.is_available():
                self.register_detector('system', detector)
            else:
                self.logger.warning("System detector não disponível")
                
        except ImportError:
            self.logger.warning("SystemPerformanceDetector não disponível")
        except Exception as e:
            self.logger.error(f"Erro ao registrar system detector: {e}")
    
    def _register_game_detector(self, config: Dict[str, Any]):
        """Registra detector de jogo."""
        try:
            from ..detectors.game_detector import GameDetector
            
            detector = GameDetector(config)
            if detector.is_available():
                self.register_detector('game', detector)
            else:
                self.logger.warning("Game detector não disponível")
                
        except ImportError:
            self.logger.warning("GameDetector não disponível")
        except Exception as e:
            self.logger.error(f"Erro ao registrar game detector: {e}")
    
    def _register_default_optimizer(self, config: Dict[str, Any]):
        """Registra otimizador padrão."""
        try:
            from ..optimizers.timing_optimizer import TimingOptimizer
            
            strategy = config.get('strategy', 'adaptive')
            optimizer = TimingOptimizer(strategy, config)
            self.register_optimizer(optimizer)
            
            self.logger.info(f"Otimizador registrado: {strategy}")
            
        except ImportError:
            self.logger.warning("TimingOptimizer não disponível")
        except Exception as e:
            self.logger.error(f"Erro ao registrar otimizador: {e}")
    
    def shutdown(self):
        """Para todos os componentes e limpa recursos."""
        try:
            self.stop_monitoring()
            self.timing_cache.clear()
            self.cache_expiry.clear()
            self.detectors.clear()
            self.lag_callbacks.clear()
            
            self.logger.info("Adaptive Timing Engine finalizado")
            
        except Exception as e:
            self.logger.error(f"Erro no shutdown: {e}")


# === FUNÇÕES GLOBAIS DE INTEGRAÇÃO ===

_global_timing_engine: Optional[AdaptiveTimingEngine] = None

def initialize_adaptive_timing(config: Optional[Dict[str, Any]] = None) -> AdaptiveTimingEngine:
    """
    Inicializa o sistema de timing adaptativo global.
    
    Args:
        config: Configuração customizada (opcional)
    
    Returns:
        Instância do timing engine
    """
    global _global_timing_engine
    
    if _global_timing_engine is None:
        _global_timing_engine = AdaptiveTimingEngine(config)
    
    return _global_timing_engine

def get_timing_engine() -> Optional[AdaptiveTimingEngine]:
    """Obtém instância global do timing engine."""
    return _global_timing_engine

def get_optimal_delay(action_type: str) -> float:
    """
    Função utilitária para obter delay ótimo.
    
    Args:
        action_type: Tipo da ação
    
    Returns:
        Delay ótimo em segundos (ou padrão se sistema não disponível)
    """
    engine = get_timing_engine()
    if engine:
        return engine.get_optimal_delay(action_type)
    
    # Fallback para delays padrão
    default_delays = {
        'movement': 0.2,
        'battle_attack': 0.8,
        'item_use': 0.5,
        'menu_navigation': 0.3,
        'skill_cast': 1.0
    }
    
    return default_delays.get(action_type, 0.5)

def record_action_result(action_type: str, expected_delay: float, 
                        actual_delay: float, success: bool):
    """
    Função utilitária para registrar resultado de ação.
    
    Args:
        action_type: Tipo da ação
        expected_delay: Delay esperado
        actual_delay: Delay real
        success: Se ação foi bem-sucedida
    """
    engine = get_timing_engine()
    if engine:
        engine.record_action_result(action_type, expected_delay, actual_delay, success)