"""
Definições de métricas para o sistema de analytics.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from datetime import datetime


@dataclass
class PathMetric:
    """Métrica individual de execução de caminho."""
    path_name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    success: bool = False
    error_message: Optional[str] = None
    actions_executed: int = 0
    total_actions: int = 0
    distance_traveled: float = 0.0
    obstacles_encountered: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    
    @property
    def duration(self) -> float:
        """Duração em segundos."""
        if self.end_time and self.start_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0
    
    @property
    def completion_rate(self) -> float:
        """Taxa de conclusão (0-1)."""
        if self.total_actions > 0:
            return self.actions_executed / self.total_actions
        return 0.0


@dataclass
class SessionMetric:
    """Métrica de sessão do bot."""
    session_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    paths_executed: List[str] = None
    total_distance: float = 0.0
    total_actions: int = 0
    errors_count: int = 0
    cache_efficiency: float = 0.0
    
    def __post_init__(self):
        if self.paths_executed is None:
            self.paths_executed = []
    
    @property
    def duration(self) -> float:
        """Duração da sessão em segundos."""
        if self.end_time and self.start_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0
    
    @property
    def paths_count(self) -> int:
        """Número de caminhos executados."""
        return len(self.paths_executed)


@dataclass
class GlobalMetrics:
    """Métricas globais agregadas."""
    total_sessions: int = 0
    total_paths_executed: int = 0
    total_time_seconds: float = 0.0
    total_distance: float = 0.0
    total_errors: int = 0
    average_session_duration: float = 0.0
    average_path_duration: float = 0.0
    most_used_paths: Dict[str, int] = None
    error_rate: float = 0.0
    success_rate: float = 0.0
    peak_hours: Dict[int, int] = None  # hora: contagem
    
    def __post_init__(self):
        if self.most_used_paths is None:
            self.most_used_paths = {}
        if self.peak_hours is None:
            self.peak_hours = {}


@dataclass
class PerformanceMetric:
    """Métrica de performance do sistema."""
    timestamp: datetime
    cpu_percent: float
    memory_mb: float
    pathfinding_time_ms: float
    action_execution_time_ms: float
    fps: float = 0.0  # Se aplicável