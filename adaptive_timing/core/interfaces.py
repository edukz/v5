"""
Interfaces e classes base para o sistema de timing adaptativo.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import time


@dataclass
class TimingMeasurement:
    """Representa uma medição de timing."""
    timestamp: float
    action_type: str
    measured_delay: float
    expected_delay: float
    success: bool
    context: Dict[str, Any]
    
    @property
    def delay_difference(self) -> float:
        """Diferença entre delay medido e esperado."""
        return self.measured_delay - self.expected_delay
    
    @property
    def delay_ratio(self) -> float:
        """Ratio entre delay medido e esperado."""
        if self.expected_delay == 0:
            return 1.0
        return self.measured_delay / self.expected_delay


@dataclass
class LagContext:
    """Contexto atual de lag do sistema."""
    network_lag: float
    system_lag: float
    game_lag: float
    total_lag: float
    confidence_score: float
    measurement_timestamp: float
    
    @property
    def is_valid(self) -> bool:
        """Verifica se o contexto é válido."""
        return (
            self.confidence_score > 0.5 and
            all(lag >= 0 for lag in [self.network_lag, self.system_lag, self.game_lag])
        )


@dataclass
class TimingProfile:
    """Perfil de timing para diferentes tipos de ação."""
    action_type: str
    base_delay: float
    min_delay: float
    max_delay: float
    safety_margin: float
    priority: int = 1
    
    def calculate_adjusted_delay(self, lag_factor: float) -> float:
        """Calcula delay ajustado baseado no fator de lag."""
        adjusted = self.base_delay * lag_factor * self.safety_margin
        return max(self.min_delay, min(self.max_delay, adjusted))


class ITimingDetector(ABC):
    """Interface para detectores de timing/lag."""
    
    @abstractmethod
    def measure_lag(self) -> float:
        """Mede lag atual em milissegundos."""
        pass
    
    @abstractmethod
    def get_confidence(self) -> float:
        """Retorna confiança da medição (0.0 - 1.0)."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Verifica se detector está disponível."""
        pass
    
    @abstractmethod
    def get_detector_type(self) -> str:
        """Retorna tipo do detector."""
        pass


class ITimingOptimizer(ABC):
    """Interface para otimizadores de timing."""
    
    @abstractmethod
    def optimize_timing(self, action_type: str, lag_context: LagContext) -> float:
        """Otimiza timing para ação específica."""
        pass
    
    @abstractmethod
    def learn_from_result(self, measurement: TimingMeasurement):
        """Aprende com resultado de execução."""
        pass
    
    @abstractmethod
    def get_optimization_strategy(self) -> str:
        """Retorna estratégia de otimização atual."""
        pass


class ITimingAnalytics(ABC):
    """Interface para analytics de timing."""
    
    @abstractmethod
    def record_measurement(self, measurement: TimingMeasurement):
        """Registra uma medição."""
        pass
    
    @abstractmethod
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Retorna métricas de performance."""
        pass
    
    @abstractmethod
    def generate_insights(self) -> List[str]:
        """Gera insights baseados nos dados."""
        pass


class TimingException(Exception):
    """Exceção base para erros de timing."""
    pass


class DetectorNotAvailableError(TimingException):
    """Erro quando detector não está disponível."""
    pass


class OptimizationError(TimingException):
    """Erro durante otimização de timing."""
    pass