"""
Gerenciador principal do sistema de analytics.
"""

import uuid
import time
import logging
from datetime import datetime
from contextlib import contextmanager
from typing import Optional, Dict, List, Callable
import threading

from .metrics import PathMetric, SessionMetric, GlobalMetrics
from .storage import AnalyticsStorage
from utils.unified_logging import get_module_logger


class AnalyticsManager:
    """Gerencia coleta e análise de métricas do bot."""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """Implementa padrão Singleton thread-safe."""
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
            return cls._instance
    
    def __init__(self):
        """Inicializa o gerenciador de analytics."""
        # Proteção dupla para garantir inicialização única mesmo em ambiente multi-thread
        with self._lock:
            if not hasattr(self, '_initialized'):
                self.logger = get_module_logger(__name__, self.__class__.__name__)
                self.storage = AnalyticsStorage()
                self.current_session: Optional[SessionMetric] = None
                self.current_path_metric: Optional[PathMetric] = None
                self.collectors: List[Callable] = []
                self._initialized = True
                self._session_lock = threading.Lock()
                self._path_lock = threading.Lock()
    
    def start_session(self) -> str:
        """Inicia uma nova sessão de analytics."""
        with self._session_lock:
            session_id = str(uuid.uuid4())
            self.current_session = SessionMetric(
                session_id=session_id,
                start_time=datetime.now()
            )
            self.logger.info(f"Sessão de analytics iniciada: {session_id}")
            return session_id
    
    def end_session(self):
        """Finaliza a sessão atual."""
        with self._session_lock:
            if self.current_session:
                self.current_session.end_time = datetime.now()
                
                # Calcular eficiência de cache se disponível
                try:
                    from memory.memory_manager import PathCache
                    cache = PathCache()
                    stats = cache.get_stats()
                    total = stats['hits'] + stats['misses']
                    if total > 0:
                        self.current_session.cache_efficiency = stats['hits'] / total
                except:
                    pass
                
                # Salvar sessão
                self.storage.save_session(self.current_session)
                
                # Atualizar métricas globais
                self._update_global_metrics()
                
                self.logger.info(f"Sessão finalizada: {self.current_session.session_id}")
                self.current_session = None
    
    @contextmanager
    def track_path_execution(self, path_name: str, total_actions: int = 0):
        """
        Context manager para rastrear execução de um caminho.
        
        Uso:
            with analytics.track_path_execution("hause.json", 100) as tracker:
                # executar caminho
                tracker.update(actions_executed=50, distance=150.5)
        """
        with self._path_lock:
            self.current_path_metric = PathMetric(
                path_name=path_name,
                start_time=datetime.now(),
                total_actions=total_actions
            )
        
        class Tracker:
            def __init__(self, manager, metric):
                self.manager = manager
                self.metric = metric
            
            def update(self, **kwargs):
                """Atualiza métricas durante execução."""
                for key, value in kwargs.items():
                    if hasattr(self.metric, key):
                        setattr(self.metric, key, value)
            
            def add_obstacle(self):
                """Registra obstáculo encontrado."""
                self.metric.obstacles_encountered += 1
            
            def add_cache_hit(self):
                """Registra cache hit."""
                self.metric.cache_hits += 1
            
            def add_cache_miss(self):
                """Registra cache miss."""
                self.metric.cache_misses += 1
        
        tracker = Tracker(self, self.current_path_metric)
        
        try:
            yield tracker
            # Execução bem-sucedida
            self.current_path_metric.success = True
            self.current_path_metric.end_time = datetime.now()
            
        except Exception as e:
            # Execução com erro
            self.current_path_metric.success = False
            self.current_path_metric.end_time = datetime.now()
            self.current_path_metric.error_message = str(e)
            raise
            
        finally:
            # Salvar métrica do caminho
            with self._path_lock:
                if self.current_path_metric:
                    self.storage.save_path_execution(self.current_path_metric)
                    
                    # Atualizar sessão atual
                    with self._session_lock:
                        if self.current_session:
                            self.current_session.paths_executed.append(path_name)
                            self.current_session.total_actions += self.current_path_metric.actions_executed
                            self.current_session.total_distance += self.current_path_metric.distance_traveled
                            
                            if not self.current_path_metric.success:
                                self.current_session.errors_count += 1
                    
                    self.current_path_metric = None
    
    def record_error(self, error_message: str, path_name: Optional[str] = None):
        """Registra um erro."""
        self.logger.error(f"Analytics - Erro registrado: {error_message}")
        
        if path_name:
            # Criar métrica de erro para o caminho
            error_metric = PathMetric(
                path_name=path_name,
                start_time=datetime.now(),
                end_time=datetime.now(),
                success=False,
                error_message=error_message
            )
            self.storage.save_path_execution(error_metric)
        
        # Incrementar contador de erros da sessão
        with self._session_lock:
            if self.current_session:
                self.current_session.errors_count += 1
    
    def get_dashboard_data(self) -> Dict:
        """Retorna dados formatados para dashboard."""
        global_metrics = self.storage.get_global_metrics()
        path_stats = self.storage.get_path_statistics()
        recent_sessions = self.storage.get_recent_sessions(5)
        
        # Top 5 caminhos mais usados
        top_paths = sorted(
            path_stats.items(),
            key=lambda x: x[1].get('total_executions', 0),
            reverse=True
        )[:5]
        
        # Formatar dados para exibição
        return {
            "global": {
                "total_sessions": global_metrics.get("total_sessions", 0),
                "total_paths": global_metrics.get("total_paths_executed", 0),
                "total_time": self._format_duration(global_metrics.get("total_time_seconds", 0)),
                "success_rate": f"{global_metrics.get('success_rate', 0):.1%}",
                "total_distance": f"{global_metrics.get('total_distance', 0):.0f}"
            },
            "top_paths": [
                {
                    "name": path[0],
                    "executions": path[1]["total_executions"],
                    "success_rate": f"{path[1]['success_rate']:.1%}",
                    "avg_duration": f"{path[1]['average_duration']:.1f}s"
                }
                for path in top_paths
            ],
            "recent_sessions": [
                {
                    "start": session.get("start_time", ""),
                    "duration": self._format_duration(session.get("duration", 0)),
                    "paths": session.get("paths_count", 0),
                    "errors": session.get("errors_count", 0)
                }
                for session in recent_sessions
            ]
        }
    
    def _update_global_metrics(self):
        """Atualiza métricas globais agregadas."""
        sessions_data = self.storage._read_json(self.storage.sessions_file)
        sessions = sessions_data.get("sessions", [])
        path_stats = self.storage.get_path_statistics()
        
        if not sessions:
            return
        
        # Calcular métricas
        total_sessions = len(sessions)
        total_paths = sum(s.get("paths_count", 0) for s in sessions)
        total_time = sum(s.get("duration", 0) for s in sessions)
        total_distance = sum(s.get("total_distance", 0) for s in sessions)
        total_errors = sum(s.get("errors_count", 0) for s in sessions)
        
        # Caminhos mais usados
        most_used = {}
        for path, stats in path_stats.items():
            most_used[path] = stats.get("total_executions", 0)
        
        # Horários de pico (por hora do dia)
        peak_hours = {}
        for session in sessions:
            if session.get("start_time"):
                try:
                    hour = datetime.fromisoformat(session["start_time"]).hour
                    peak_hours[hour] = peak_hours.get(hour, 0) + 1
                except:
                    pass
        
        # Criar objeto de métricas globais
        global_metrics = GlobalMetrics(
            total_sessions=total_sessions,
            total_paths_executed=total_paths,
            total_time_seconds=total_time,
            total_distance=total_distance,
            total_errors=total_errors,
            average_session_duration=total_time / total_sessions if total_sessions > 0 else 0,
            average_path_duration=total_time / total_paths if total_paths > 0 else 0,
            error_rate=total_errors / total_paths if total_paths > 0 else 0,
            success_rate=1 - (total_errors / total_paths) if total_paths > 0 else 1,
            most_used_paths=most_used,
            peak_hours=peak_hours
        )
        
        self.storage.update_global_metrics(global_metrics)
    
    def _format_duration(self, seconds: float) -> str:
        """Formata duração em formato legível."""
        if seconds < 60:
            return f"{seconds:.0f}s"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.1f}m"
        else:
            hours = seconds / 3600
            return f"{hours:.1f}h"
    
    def export_analytics(self, format: str = "csv", output_path: Optional[str] = None):
        """Exporta analytics em diferentes formatos."""
        if format == "csv":
            output_file = output_path or f"analytics_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            self.storage.export_to_csv(output_file)
            return output_file
        elif format == "json":
            output_file = output_path or f"analytics_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            data = {
                "export_date": datetime.now().isoformat(),
                "global_metrics": self.storage.get_global_metrics(),
                "path_statistics": self.storage.get_path_statistics(),
                "recent_sessions": self.storage.get_recent_sessions(50)
            }
            
            import json
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            
            self.logger.info(f"Analytics exportado para {output_file}")
            return output_file
        else:
            raise ValueError(f"Formato não suportado: {format}")
    
    def get_path_statistics(self) -> Dict:
        """Obtém estatísticas detalhadas de caminhos."""
        return self.storage.get_path_statistics()
    
    def get_session_history(self, limit: int = 10) -> List[Dict]:
        """Obtém histórico de sessões."""
        return self.storage.get_recent_sessions(limit)
    
    def get_performance_metrics(self) -> Dict:
        """Obtém métricas de performance."""
        global_metrics = self.storage.get_global_metrics()
        path_stats = self.storage.get_path_statistics()
        
        # Calcular métricas de performance
        total_executions = sum(stats.get('total_executions', 0) for stats in path_stats.values())
        successful_executions = sum(
            int(stats.get('total_executions', 0) * stats.get('success_rate', 0))
            for stats in path_stats.values()
        )
        
        return {
            'total_executions': total_executions,
            'successful_executions': successful_executions,
            'error_rate': 1 - (successful_executions / max(total_executions, 1)),
            'average_session_duration': global_metrics.get('average_session_duration', 0),
            'most_executed_path': max(path_stats.items(), key=lambda x: x[1].get('total_executions', 0))[0] if path_stats else None,
            'best_performing_path': max(path_stats.items(), key=lambda x: x[1].get('success_rate', 0))[0] if path_stats else None
        }
    
    def export_analytics_report(self, format_type: str = 'json') -> str:
        """Exporta relatório completo de analytics."""
        if format_type.lower() == 'json':
            return self.storage.export_analytics('json')
        elif format_type.lower() == 'csv':
            return self.storage.export_analytics('csv')
        else:
            return self.storage.export_analytics('txt')
    
    def get_custom_dashboard_data(self, filters: Dict = None) -> Dict:
        """Obtém dados personalizados para dashboard."""
        base_data = self.get_dashboard_data()
        
        if filters:
            # Aplicar filtros básicos se fornecidos
            if 'path_name' in filters:
                # Filtrar por caminho específico
                path_stats = self.storage.get_path_statistics(filters['path_name'])
                base_data['filtered_path_stats'] = path_stats
            
            if 'time_range' in filters:
                # Pode ser expandido para filtrar por período
                base_data['time_filter_applied'] = filters['time_range']
        
        return base_data
    
    def get_general_statistics(self) -> Dict:
        """Obtém estatísticas gerais do sistema."""
        global_metrics = self.storage.get_global_metrics()
        path_stats = self.storage.get_path_statistics()
        recent_sessions = self.storage.get_recent_sessions(1)
        
        # Calcular estatísticas gerais
        total_paths = len(path_stats)
        total_executions = sum(stats.get('total_executions', 0) for stats in path_stats.values())
        
        # Taxa de sucesso média
        if path_stats:
            success_rates = [stats.get('success_rate', 0) for stats in path_stats.values()]
            avg_success_rate = sum(success_rates) / len(success_rates)
        else:
            avg_success_rate = 0
        
        # Última atividade
        last_activity = None
        if recent_sessions:
            last_activity = recent_sessions[0].get('start_time')
        
        return {
            'total_sessions': global_metrics.get('total_sessions', 0),
            'total_recordings': total_paths,  # Assumindo que cada caminho é uma gravação
            'total_playbacks': total_executions,
            'average_session_duration': global_metrics.get('average_session_duration', 0),
            'success_rate': avg_success_rate,
            'last_activity': last_activity,
            'total_paths': total_paths,
            'total_executions': total_executions
        }


# Instância global singleton
analytics_manager = AnalyticsManager()