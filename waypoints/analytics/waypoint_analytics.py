"""
Sistema de analytics para waypoints de batalha.
Coleta métricas e gera insights sobre performance.
"""

import time
import json
import statistics
from typing import Dict, Any, List, Optional, Tuple
from collections import defaultdict, deque
from datetime import datetime, timedelta
from dataclasses import dataclass

from ..core.waypoint_manager import BattleWaypoint, WaypointType, WaypointPriority
from ..optimization.route_optimizer import OptimizedRoute, OptimizationStrategy
from utils.unified_logging import get_logger


@dataclass
class WaypointExecution:
    """Registro de execução de um waypoint."""
    waypoint_id: str
    waypoint_name: str
    waypoint_type: WaypointType
    timestamp: float
    duration: float
    success: bool
    route_context: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass  
class RouteExecution:
    """Registro de execução de uma rota completa."""
    route_id: str
    timestamp: float
    waypoints_executed: List[str]
    total_duration: float
    total_distance: float
    success_count: int
    failure_count: int
    optimization_strategy: OptimizationStrategy
    route_score: float
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
    
    @property
    def success_rate(self) -> float:
        total = self.success_count + self.failure_count
        return self.success_count / total if total > 0 else 0.0


class WaypointAnalytics:
    """
    Sistema completo de analytics para waypoints.
    Coleta métricas, gera relatórios e insights.
    """
    
    def __init__(self, max_executions: int = 10000):
        self.logger = get_logger('WaypointAnalytics')
        
        # Armazenamento de dados
        self.max_executions = max_executions
        self.waypoint_executions: deque = deque(maxlen=max_executions)
        self.route_executions: deque = deque(maxlen=max_executions // 10)
        
        # Métricas agregadas por waypoint
        self.waypoint_metrics: Dict[str, Dict] = defaultdict(lambda: {
            'total_executions': 0,
            'successful_executions': 0,
            'total_duration': 0.0,
            'min_duration': float('inf'),
            'max_duration': 0.0,
            'recent_durations': deque(maxlen=50),
            'recent_successes': deque(maxlen=50),
            'first_execution': None,
            'last_execution': None,
            'hourly_distribution': defaultdict(int),
            'daily_distribution': defaultdict(int)
        })
        
        # Métricas por tipo de waypoint
        self.type_metrics: Dict[WaypointType, Dict] = defaultdict(lambda: {
            'total_executions': 0,
            'successful_executions': 0,
            'avg_duration': 0.0,
            'waypoint_count': 0
        })
        
        # Métricas de rotas
        self.route_metrics: Dict[OptimizationStrategy, Dict] = defaultdict(lambda: {
            'total_routes': 0,
            'successful_routes': 0,
            'avg_duration': 0.0,
            'avg_distance': 0.0,
            'avg_score': 0.0
        })
        
        # Inicializar cache unificado
        self._init_unified_cache()
        self.cache_ttl = 300  # 5 minutos
        
        # Configurações
        self.insights_threshold = 20  # Mínimo de execuções para insights
        
        self.logger.info("WaypointAnalytics inicializado")
    
    def _init_unified_cache(self) -> None:
        """Inicializa sistema de cache unificado."""
        try:
            from cache import get_cache_manager
            self.unified_cache = get_cache_manager()
            self.use_unified_cache = True
            self.logger.debug("Unified cache initialized for waypoint analytics")
        except ImportError:
            self.unified_cache = None
            self.use_unified_cache = False
            self.logger.warning("Unified cache not available for analytics")
        except Exception as e:
            self.unified_cache = None
            self.use_unified_cache = False
            self.logger.warning(f"Failed to initialize unified cache: {e}")
    
    def record_waypoint_execution(self, waypoint: BattleWaypoint, duration: float,
                                 success: bool, route_context: str = None,
                                 metadata: Dict[str, Any] = None):
        """
        Registra execução de um waypoint.
        
        Args:
            waypoint: Waypoint executado
            duration: Duração da execução em segundos
            success: Se execução foi bem-sucedida
            route_context: Contexto da rota (opcional)
            metadata: Metadados adicionais
        """
        try:
            execution = WaypointExecution(
                waypoint_id=waypoint.id,
                waypoint_name=waypoint.name,
                waypoint_type=waypoint.waypoint_type,
                timestamp=time.time(),
                duration=duration,
                success=success,
                route_context=route_context,
                metadata=metadata or {}
            )
            
            # Adicionar ao histórico
            self.waypoint_executions.append(execution)
            
            # Atualizar métricas do waypoint
            self._update_waypoint_metrics(execution)
            
            # Atualizar métricas por tipo
            self._update_type_metrics(execution)
            
            # Invalidar cache
            self._invalidate_cache()
            
            self.logger.debug(f"Execução registrada: {waypoint.name} - {success} - {duration:.2f}s")
            
        except Exception as e:
            self.logger.error(f"Erro ao registrar execução: {e}")
    
    def record_route_execution(self, route: OptimizedRoute, executions: List[WaypointExecution],
                              total_duration: float):
        """
        Registra execução de uma rota completa.
        
        Args:
            route: Rota executada
            executions: Lista de execuções de waypoints
            total_duration: Duração total da rota
        """
        try:
            success_count = sum(1 for ex in executions if ex.success)
            failure_count = len(executions) - success_count
            
            route_execution = RouteExecution(
                route_id=f"route_{int(time.time())}",
                timestamp=time.time(),
                waypoints_executed=[ex.waypoint_id for ex in executions],
                total_duration=total_duration,
                total_distance=route.total_distance,
                success_count=success_count,
                failure_count=failure_count,
                optimization_strategy=route.optimization_strategy,
                route_score=route.route_score,
                metadata={
                    'waypoint_count': len(route.waypoints),
                    'estimated_duration': route.estimated_total_time,
                    'actual_vs_estimated': total_duration / max(0.1, route.estimated_total_time)
                }
            )
            
            # Adicionar ao histórico
            self.route_executions.append(route_execution)
            
            # Atualizar métricas de rotas
            self._update_route_metrics(route_execution)
            
            # Invalidar cache
            self._invalidate_cache()
            
            self.logger.info(f"Rota registrada: {len(executions)} waypoints, {success_count}/{len(executions)} sucessos")
            
        except Exception as e:
            self.logger.error(f"Erro ao registrar rota: {e}")
    
    def _update_waypoint_metrics(self, execution: WaypointExecution):
        """Atualiza métricas específicas do waypoint."""
        metrics = self.waypoint_metrics[execution.waypoint_id]
        
        # Contadores básicos
        metrics['total_executions'] += 1
        if execution.success:
            metrics['successful_executions'] += 1
        
        # Duração
        metrics['total_duration'] += execution.duration
        metrics['min_duration'] = min(metrics['min_duration'], execution.duration)
        metrics['max_duration'] = max(metrics['max_duration'], execution.duration)
        metrics['recent_durations'].append(execution.duration)
        metrics['recent_successes'].append(1.0 if execution.success else 0.0)
        
        # Timestamps
        if metrics['first_execution'] is None:
            metrics['first_execution'] = execution.timestamp
        metrics['last_execution'] = execution.timestamp
        
        # Distribuição temporal
        dt = datetime.fromtimestamp(execution.timestamp)
        metrics['hourly_distribution'][dt.hour] += 1
        metrics['daily_distribution'][dt.strftime('%A')] += 1
    
    def _update_type_metrics(self, execution: WaypointExecution):
        """Atualiza métricas por tipo de waypoint."""
        metrics = self.type_metrics[execution.waypoint_type]
        
        metrics['total_executions'] += 1
        if execution.success:
            metrics['successful_executions'] += 1
        
        # Recalcular média de duração
        total_duration = metrics.get('total_duration', 0.0) + execution.duration
        metrics['total_duration'] = total_duration
        metrics['avg_duration'] = total_duration / metrics['total_executions']
    
    def _update_route_metrics(self, route_execution: RouteExecution):
        """Atualiza métricas de rotas."""
        strategy = route_execution.optimization_strategy
        metrics = self.route_metrics[strategy]
        
        metrics['total_routes'] += 1
        if route_execution.success_rate >= 0.8:  # Considerar rota bem-sucedida se 80%+ waypoints ok
            metrics['successful_routes'] += 1
        
        # Médias móveis
        total_routes = metrics['total_routes']
        metrics['avg_duration'] = (
            (metrics['avg_duration'] * (total_routes - 1) + route_execution.total_duration) / total_routes
        )
        metrics['avg_distance'] = (
            (metrics['avg_distance'] * (total_routes - 1) + route_execution.total_distance) / total_routes
        )
        metrics['avg_score'] = (
            (metrics['avg_score'] * (total_routes - 1) + route_execution.route_score) / total_routes
        )
    
    def get_waypoint_analytics(self, waypoint_id: str) -> Dict[str, Any]:
        """
        Retorna analytics detalhados de um waypoint específico.
        
        Args:
            waypoint_id: ID do waypoint
        
        Returns:
            Dicionário com métricas do waypoint
        """
        try:
            metrics = self.waypoint_metrics.get(waypoint_id, {})
            
            if not metrics or metrics.get('total_executions', 0) == 0:
                return {'error': 'No data available for waypoint'}
            
            # Calcular estatísticas
            total_executions = metrics['total_executions']
            successful_executions = metrics['successful_executions']
            success_rate = successful_executions / total_executions
            
            avg_duration = metrics['total_duration'] / total_executions
            
            # Estatísticas recentes
            recent_durations = list(metrics['recent_durations'])
            recent_successes = list(metrics['recent_successes'])
            
            recent_avg_duration = statistics.mean(recent_durations) if recent_durations else 0.0
            recent_success_rate = statistics.mean(recent_successes) if recent_successes else 0.0
            
            # Tendências
            duration_trend = self._calculate_trend(recent_durations)
            success_trend = self._calculate_trend(recent_successes)
            
            return {
                'waypoint_id': waypoint_id,
                'total_executions': total_executions,
                'success_rate': success_rate,
                'avg_duration': avg_duration,
                'min_duration': metrics['min_duration'] if metrics['min_duration'] != float('inf') else 0,
                'max_duration': metrics['max_duration'],
                'recent_stats': {
                    'avg_duration': recent_avg_duration,
                    'success_rate': recent_success_rate,
                    'sample_size': len(recent_durations)
                },
                'trends': {
                    'duration': duration_trend,
                    'success': success_trend
                },
                'temporal_distribution': {
                    'by_hour': dict(metrics['hourly_distribution']),
                    'by_day': dict(metrics['daily_distribution'])
                },
                'activity_period': {
                    'first_execution': metrics['first_execution'],
                    'last_execution': metrics['last_execution'],
                    'days_active': (metrics['last_execution'] - metrics['first_execution']) / 86400 if metrics['first_execution'] else 0
                }
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar analytics do waypoint: {e}")
            return {'error': str(e)}
    
    def get_type_analytics(self) -> Dict[str, Any]:
        """Retorna analytics por tipo de waypoint."""
        try:
            type_data = {}
            
            for waypoint_type, metrics in self.type_metrics.items():
                if metrics['total_executions'] == 0:
                    continue
                
                success_rate = metrics['successful_executions'] / metrics['total_executions']
                
                type_data[waypoint_type.value] = {
                    'total_executions': metrics['total_executions'],
                    'success_rate': success_rate,
                    'avg_duration': metrics['avg_duration'],
                    'waypoint_count': metrics.get('waypoint_count', 0)
                }
            
            return type_data
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar analytics por tipo: {e}")
            return {}
    
    def get_route_analytics(self) -> Dict[str, Any]:
        """Retorna analytics de rotas por estratégia."""
        try:
            route_data = {}
            
            for strategy, metrics in self.route_metrics.items():
                if metrics['total_routes'] == 0:
                    continue
                
                success_rate = metrics['successful_routes'] / metrics['total_routes']
                
                route_data[strategy.value] = {
                    'total_routes': metrics['total_routes'],
                    'success_rate': success_rate,
                    'avg_duration': metrics['avg_duration'],
                    'avg_distance': metrics['avg_distance'],
                    'avg_score': metrics['avg_score']
                }
            
            return route_data
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar analytics de rotas: {e}")
            return {}
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Retorna resumo geral de performance."""
        cache_key = 'performance_summary'
        cached = self._get_cached_report(cache_key)
        if cached:
            return cached
        
        try:
            # Estatísticas gerais
            total_waypoint_executions = len(self.waypoint_executions)
            total_route_executions = len(self.route_executions)
            
            if total_waypoint_executions == 0:
                return {'message': 'No execution data available'}
            
            # Taxa de sucesso geral
            successful_waypoints = sum(1 for ex in self.waypoint_executions if ex.success)
            overall_success_rate = successful_waypoints / total_waypoint_executions
            
            # Duração média
            avg_waypoint_duration = statistics.mean([ex.duration for ex in self.waypoint_executions])
            
            # Waypoints mais usados
            waypoint_usage = defaultdict(int)
            for ex in self.waypoint_executions:
                waypoint_usage[ex.waypoint_id] += 1
            
            top_waypoints = sorted(waypoint_usage.items(), key=lambda x: x[1], reverse=True)[:5]
            
            # Performance por período
            performance_by_hour = self._calculate_hourly_performance()
            
            # Insights automáticos
            insights = self._generate_performance_insights()
            
            summary = {
                'overview': {
                    'total_waypoint_executions': total_waypoint_executions,
                    'total_route_executions': total_route_executions,
                    'overall_success_rate': overall_success_rate,
                    'avg_waypoint_duration': avg_waypoint_duration
                },
                'top_waypoints': [
                    {'waypoint_id': wp_id, 'executions': count}
                    for wp_id, count in top_waypoints
                ],
                'performance_by_hour': performance_by_hour,
                'type_breakdown': self.get_type_analytics(),
                'route_breakdown': self.get_route_analytics(),
                'insights': insights,
                'report_timestamp': time.time()
            }
            
            # Cache resultado
            self._cache_report(cache_key, summary)
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar resumo de performance: {e}")
            return {'error': str(e)}
    
    def _calculate_hourly_performance(self) -> Dict[int, Dict[str, float]]:
        """Calcula performance por hora do dia."""
        hourly_data = defaultdict(lambda: {'executions': 0, 'successes': 0, 'total_duration': 0.0})
        
        for execution in self.waypoint_executions:
            hour = datetime.fromtimestamp(execution.timestamp).hour
            hourly_data[hour]['executions'] += 1
            if execution.success:
                hourly_data[hour]['successes'] += 1
            hourly_data[hour]['total_duration'] += execution.duration
        
        # Calcular médias
        performance = {}
        for hour, data in hourly_data.items():
            if data['executions'] > 0:
                performance[hour] = {
                    'executions': data['executions'],
                    'success_rate': data['successes'] / data['executions'],
                    'avg_duration': data['total_duration'] / data['executions']
                }
        
        return performance
    
    def _generate_performance_insights(self) -> List[str]:
        """Gera insights automáticos baseados nos dados."""
        insights = []
        
        try:
            if len(self.waypoint_executions) < self.insights_threshold:
                insights.append(f"📊 Coletando dados... ({len(self.waypoint_executions)}/{self.insights_threshold} execuções)")
                return insights
            
            # Insight sobre taxa de sucesso geral
            recent_executions = list(self.waypoint_executions)[-100:]  # Últimas 100
            recent_success_rate = sum(1 for ex in recent_executions if ex.success) / len(recent_executions)
            
            if recent_success_rate >= 0.95:
                insights.append("🎯 Excelente taxa de sucesso recente!")
            elif recent_success_rate < 0.7:
                insights.append("⚠️ Taxa de sucesso baixa nas execuções recentes")
            
            # Insight sobre tipos de waypoint
            type_analytics = self.get_type_analytics()
            for waypoint_type, metrics in type_analytics.items():
                if metrics['total_executions'] >= 10:
                    if metrics['success_rate'] < 0.6:
                        insights.append(f"🔴 {waypoint_type}: Taxa de sucesso baixa ({metrics['success_rate']:.1%})")
                    elif metrics['success_rate'] > 0.9:
                        insights.append(f"✅ {waypoint_type}: Excelente performance!")
            
            # Insight sobre horários
            hourly_performance = self._calculate_hourly_performance()
            if hourly_performance:
                best_hour = max(hourly_performance.items(), key=lambda x: x[1]['success_rate'])
                worst_hour = min(hourly_performance.items(), key=lambda x: x[1]['success_rate'])
                
                if best_hour[1]['executions'] >= 5:
                    insights.append(f"🌟 Melhor performance: {best_hour[0]:02d}:00 ({best_hour[1]['success_rate']:.1%})")
                
                if worst_hour[1]['executions'] >= 5 and worst_hour[1]['success_rate'] < 0.7:
                    insights.append(f"📉 Performance baixa: {worst_hour[0]:02d}:00 ({worst_hour[1]['success_rate']:.1%})")
            
            # Insight sobre rotas
            route_analytics = self.get_route_analytics()
            if route_analytics:
                best_strategy = max(route_analytics.items(), key=lambda x: x[1]['success_rate'])
                insights.append(f"🗺️ Melhor estratégia de rota: {best_strategy[0]} ({best_strategy[1]['success_rate']:.1%})")
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar insights: {e}")
            insights.append("❌ Erro ao gerar insights")
        
        return insights or ["📊 Dados insuficientes para insights"]
    
    def _calculate_trend(self, values: List[float]) -> str:
        """Calcula tendência de uma série de valores."""
        if len(values) < 5:
            return "insufficient_data"
        
        # Dividir em primeira e segunda metade
        mid = len(values) // 2
        first_half = values[:mid]
        second_half = values[mid:]
        
        avg_first = statistics.mean(first_half)
        avg_second = statistics.mean(second_half)
        
        change_percent = (avg_second - avg_first) / avg_first * 100 if avg_first > 0 else 0
        
        if change_percent > 10:
            return "improving"
        elif change_percent < -10:
            return "declining"
        else:
            return "stable"
    
    def record_detection_event(self, detection_data: Dict[str, Any]):
        """
        Registra evento de detecção automática.
        
        Args:
            detection_data: Dados do evento de detecção
        """
        try:
            # Inicializar histórico de detecção se necessário
            if not hasattr(self, 'detection_events'):
                self.detection_events = []
            
            detection_event = {
                'timestamp': detection_data.get('timestamp', time.time()),
                'candidates_found': detection_data.get('candidates_found', 0),
                'high_confidence_found': detection_data.get('high_confidence_found', 0),
                'waypoints_created': detection_data.get('waypoints_created', 0),
                'detection_method': detection_data.get('detection_method', 'unknown')
            }
            
            self.detection_events.append(detection_event)
            
            # Manter apenas últimos 1000 eventos
            if len(self.detection_events) > 1000:
                self.detection_events = self.detection_events[-1000:]
            
            self.logger.debug(f"Evento de detecção registrado: {detection_event}")
            
        except Exception as e:
            self.logger.error(f"Erro ao registrar evento de detecção: {e}")
    
    def get_detection_analytics(self) -> Dict[str, Any]:
        """
        Retorna analytics de detecção automática.
        
        Returns:
            Analytics de detecção
        """
        try:
            if not hasattr(self, 'detection_events') or not self.detection_events:
                return {
                    'total_detection_runs': 0,
                    'total_candidates_found': 0,
                    'total_waypoints_auto_created': 0,
                    'average_candidates_per_run': 0.0,
                    'detection_success_rate': 0.0,
                    'trends': {},
                    'method_breakdown': {}
                }
            
            events = self.detection_events
            total_runs = len(events)
            total_candidates = sum(e['candidates_found'] for e in events)
            total_high_confidence = sum(e['high_confidence_found'] for e in events)
            total_created = sum(e['waypoints_created'] for e in events)
            
            # Calcular médias
            avg_candidates = total_candidates / total_runs if total_runs > 0 else 0.0
            detection_success_rate = total_high_confidence / total_candidates if total_candidates > 0 else 0.0
            
            # Análise por método
            method_stats = defaultdict(lambda: {'runs': 0, 'candidates': 0, 'created': 0})
            for event in events:
                method = event['detection_method']
                method_stats[method]['runs'] += 1
                method_stats[method]['candidates'] += event['candidates_found']
                method_stats[method]['created'] += event['waypoints_created']
            
            # Análise de tendências (últimos 30 dias)
            now = time.time()
            thirty_days_ago = now - (30 * 24 * 3600)
            recent_events = [e for e in events if e['timestamp'] >= thirty_days_ago]
            
            trends = {}
            if len(recent_events) >= 10:
                # Dividir em semanas
                week_groups = defaultdict(list)
                for event in recent_events:
                    week = int((event['timestamp'] - thirty_days_ago) / (7 * 24 * 3600))
                    week_groups[week].append(event)
                
                # Calcular tendência de candidatos por semana
                weekly_candidates = []
                for week in sorted(week_groups.keys()):
                    week_total = sum(e['candidates_found'] for e in week_groups[week])
                    weekly_candidates.append(week_total)
                
                if len(weekly_candidates) >= 3:
                    trends['candidates_trend'] = self._calculate_trend(weekly_candidates)
            
            # Performance por hora do dia
            hourly_stats = defaultdict(lambda: {'runs': 0, 'candidates': 0, 'success_rate': 0.0})
            for event in recent_events:
                hour = datetime.fromtimestamp(event['timestamp']).hour
                hourly_stats[hour]['runs'] += 1
                hourly_stats[hour]['candidates'] += event['candidates_found']
            
            # Calcular success rate por hora
            for hour_data in hourly_stats.values():
                if hour_data['runs'] > 0:
                    hour_data['avg_candidates'] = hour_data['candidates'] / hour_data['runs']
            
            return {
                'total_detection_runs': total_runs,
                'total_candidates_found': total_candidates,
                'total_high_confidence_found': total_high_confidence,
                'total_waypoints_auto_created': total_created,
                'average_candidates_per_run': avg_candidates,
                'detection_success_rate': detection_success_rate,
                'auto_creation_rate': total_created / total_high_confidence if total_high_confidence > 0 else 0.0,
                'trends': trends,
                'method_breakdown': dict(method_stats),
                'hourly_performance': dict(hourly_stats),
                'recent_activity': {
                    'last_24h_runs': len([e for e in events if e['timestamp'] >= now - 86400]),
                    'last_7d_runs': len([e for e in events if e['timestamp'] >= now - 604800]),
                    'last_30d_runs': len(recent_events)
                }
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar analytics de detecção: {e}")
            return {'error': str(e)}
    
    def get_predictive_analytics(self) -> Dict[str, Any]:
        """
        Gera analytics preditivos baseados em histórico.
        
        Returns:
            Previsões e recomendações
        """
        try:
            predictions = {
                'waypoint_predictions': {},
                'performance_forecasts': {},
                'optimization_suggestions': [],
                'risk_assessments': []
            }
            
            # Previsão de performance de waypoints
            waypoint_stats = defaultdict(list)
            for execution in self.waypoint_executions[-100:]:  # Últimas 100 execuções
                waypoint_stats[execution.waypoint_id].append({
                    'success': execution.success,
                    'duration': execution.duration,
                    'timestamp': execution.timestamp
                })
            
            for waypoint_id, executions in waypoint_stats.items():
                if len(executions) >= 5:
                    recent_success_rate = sum(1 for ex in executions[-5:] if ex['success']) / 5
                    overall_success_rate = sum(1 for ex in executions if ex['success']) / len(executions)
                    
                    # Previsão baseada em tendência
                    if recent_success_rate < overall_success_rate * 0.8:
                        predictions['waypoint_predictions'][waypoint_id] = {
                            'trend': 'declining',
                            'predicted_success_rate': recent_success_rate * 0.9,
                            'confidence': 0.7,
                            'recommendation': 'Revisar configurações ou posição do waypoint'
                        }
                    elif recent_success_rate > overall_success_rate * 1.1:
                        predictions['waypoint_predictions'][waypoint_id] = {
                            'trend': 'improving',
                            'predicted_success_rate': min(1.0, recent_success_rate * 1.05),
                            'confidence': 0.8,
                            'recommendation': 'Waypoint otimizado, manter configurações'
                        }
            
            # Previsão de melhor horário
            hourly_performance = self._calculate_hourly_performance()
            if hourly_performance:
                best_hours = sorted(hourly_performance.items(), 
                                  key=lambda x: x[1]['success_rate'], reverse=True)[:3]
                worst_hours = sorted(hourly_performance.items(), 
                                   key=lambda x: x[1]['success_rate'])[:3]
                
                predictions['performance_forecasts'] = {
                    'recommended_hours': [h[0] for h in best_hours if h[1]['executions'] >= 3],
                    'avoid_hours': [h[0] for h in worst_hours if h[1]['executions'] >= 3 and h[1]['success_rate'] < 0.6],
                    'peak_performance_time': best_hours[0][0] if best_hours else None
                }
            
            # Sugestões de otimização
            if hasattr(self, 'detection_events') and self.detection_events:
                detection_analytics = self.get_detection_analytics()
                
                if detection_analytics['detection_success_rate'] < 0.5:
                    predictions['optimization_suggestions'].append({
                        'type': 'detection_optimization',
                        'priority': 'high',
                        'suggestion': 'Melhorar configurações de detecção - threshold muito baixo',
                        'expected_improvement': '20-30% mais candidatos válidos'
                    })
                
                if detection_analytics['auto_creation_rate'] > 0.8:
                    predictions['optimization_suggestions'].append({
                        'type': 'auto_creation_review',
                        'priority': 'medium',
                        'suggestion': 'Revisar waypoints auto-criados - taxa muito alta',
                        'expected_improvement': 'Reduzir duplicatas e melhorar qualidade'
                    })
            
            # Avaliação de riscos
            if len(self.waypoint_executions) >= 50:
                recent_executions = self.waypoint_executions[-20:]
                recent_success_rate = sum(1 for ex in recent_executions if ex.success) / len(recent_executions)
                
                if recent_success_rate < 0.7:
                    predictions['risk_assessments'].append({
                        'type': 'performance_degradation',
                        'severity': 'high' if recent_success_rate < 0.5 else 'medium',
                        'description': f'Taxa de sucesso recente baixa: {recent_success_rate:.1%}',
                        'mitigation': 'Revisar waypoints, configurações e condições do jogo'
                    })
            
            return predictions
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar analytics preditivos: {e}")
            return {'error': str(e)}
    
    def generate_optimization_report(self) -> Dict[str, Any]:
        """
        Gera relatório completo de otimização com recomendações.
        
        Returns:
            Relatório de otimização
        """
        try:
            report = {
                'report_info': {
                    'generated_at': time.time(),
                    'data_period': 'last_30_days',
                    'analysis_version': '2.0'
                },
                'executive_summary': {},
                'detailed_analysis': {},
                'recommendations': {},
                'action_items': []
            }
            
            # Resumo executivo
            performance_summary = self.get_performance_summary()
            if 'overview' in performance_summary:
                overview = performance_summary['overview']
                report['executive_summary'] = {
                    'total_executions': overview.get('total_waypoint_executions', 0),
                    'overall_success_rate': overview.get('overall_success_rate', 0),
                    'average_duration': overview.get('avg_waypoint_duration', 0),
                    'performance_rating': self._calculate_performance_rating(overview)
                }
            
            # Análise detalhada por categoria
            waypoint_analytics = self.get_waypoint_analytics()
            type_performance = {}
            
            for waypoint_type, metrics in waypoint_analytics.items():
                if isinstance(metrics, dict) and 'success_rate' in metrics:
                    type_performance[waypoint_type] = {
                        'performance_grade': self._grade_performance(metrics['success_rate']),
                        'efficiency_score': self._calculate_efficiency_score(metrics),
                        'optimization_potential': self._assess_optimization_potential(metrics)
                    }
            
            report['detailed_analysis']['type_performance'] = type_performance
            
            # Análise de detecção se disponível
            if hasattr(self, 'detection_events'):
                detection_analytics = self.get_detection_analytics()
                report['detailed_analysis']['detection_performance'] = {
                    'detection_efficiency': detection_analytics.get('detection_success_rate', 0),
                    'auto_creation_effectiveness': detection_analytics.get('auto_creation_rate', 0),
                    'detection_consistency': self._assess_detection_consistency(detection_analytics)
                }
            
            # Recomendações por prioridade
            recommendations = []
            
            # Recomendações baseadas em performance
            for waypoint_type, perf in type_performance.items():
                if perf['performance_grade'] in ['D', 'F']:
                    recommendations.append({
                        'priority': 'high',
                        'category': 'performance',
                        'title': f'Melhorar performance de {waypoint_type}',
                        'description': f'Taxa de sucesso baixa: {waypoint_analytics[waypoint_type]["success_rate"]:.1%}',
                        'actions': [
                            'Revisar posicionamento dos waypoints',
                            'Ajustar configurações de batalha',
                            'Verificar condições do jogo'
                        ],
                        'expected_impact': 'Alto'
                    })
            
            # Recomendações baseadas em tendências
            predictive = self.get_predictive_analytics()
            for waypoint_id, prediction in predictive.get('waypoint_predictions', {}).items():
                if prediction['trend'] == 'declining':
                    recommendations.append({
                        'priority': 'medium',
                        'category': 'maintenance',
                        'title': f'Waypoint {waypoint_id[:8]} em declínio',
                        'description': prediction['recommendation'],
                        'actions': ['Investigar causas', 'Testar reposicionamento'],
                        'expected_impact': 'Médio'
                    })
            
            report['recommendations'] = {
                'high_priority': [r for r in recommendations if r['priority'] == 'high'],
                'medium_priority': [r for r in recommendations if r['priority'] == 'medium'],
                'low_priority': [r for r in recommendations if r['priority'] == 'low']
            }
            
            # Itens de ação
            action_items = []
            for rec in recommendations[:5]:  # Top 5 recomendações
                action_items.extend([
                    {
                        'action': action,
                        'category': rec['category'],
                        'priority': rec['priority'],
                        'estimated_effort': 'Medium'
                    }
                    for action in rec['actions'][:2]  # Máximo 2 ações por recomendação
                ])
            
            report['action_items'] = action_items
            
            return report
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar relatório de otimização: {e}")
            return {'error': str(e)}
    
    def _calculate_performance_rating(self, overview: Dict[str, Any]) -> str:
        """Calcula rating geral de performance."""
        success_rate = overview.get('overall_success_rate', 0)
        
        if success_rate >= 0.9:
            return 'Excellent'
        elif success_rate >= 0.8:
            return 'Good'
        elif success_rate >= 0.7:
            return 'Fair'
        elif success_rate >= 0.6:
            return 'Poor'
        else:
            return 'Critical'
    
    def _grade_performance(self, success_rate: float) -> str:
        """Atribui nota de performance."""
        if success_rate >= 0.95:
            return 'A+'
        elif success_rate >= 0.9:
            return 'A'
        elif success_rate >= 0.8:
            return 'B'
        elif success_rate >= 0.7:
            return 'C'
        elif success_rate >= 0.6:
            return 'D'
        else:
            return 'F'
    
    def _calculate_efficiency_score(self, metrics: Dict[str, Any]) -> float:
        """Calcula score de eficiência."""
        success_rate = metrics.get('success_rate', 0)
        avg_duration = metrics.get('avg_duration', 60)
        
        # Score baseado em sucesso e velocidade
        duration_score = max(0, 1 - (avg_duration - 10) / 50)  # Ideal: 10s, penalizar acima de 60s
        efficiency = (success_rate * 0.7) + (duration_score * 0.3)
        
        return min(1.0, max(0.0, efficiency))
    
    def _assess_optimization_potential(self, metrics: Dict[str, Any]) -> str:
        """Avalia potencial de otimização."""
        success_rate = metrics.get('success_rate', 0)
        efficiency_score = self._calculate_efficiency_score(metrics)
        
        if efficiency_score < 0.6:
            return 'High'
        elif efficiency_score < 0.8:
            return 'Medium'
        else:
            return 'Low'
    
    def _assess_detection_consistency(self, detection_analytics: Dict[str, Any]) -> float:
        """Avalia consistência da detecção."""
        try:
            if not hasattr(self, 'detection_events') or len(self.detection_events) < 10:
                return 0.0
            
            # Calcular variabilidade na taxa de candidatos
            recent_events = self.detection_events[-20:]
            candidates_counts = [e['candidates_found'] for e in recent_events]
            
            if not candidates_counts:
                return 0.0
            
            mean_candidates = statistics.mean(candidates_counts)
            if mean_candidates == 0:
                return 0.0
            
            stdev_candidates = statistics.stdev(candidates_counts) if len(candidates_counts) > 1 else 0
            cv = stdev_candidates / mean_candidates  # Coeficiente de variação
            
            # Consistência é inversa à variabilidade
            consistency = max(0.0, 1.0 - cv)
            return min(1.0, consistency)
            
        except Exception:
            return 0.0

    def export_analytics_data(self, format: str = 'json') -> str:
        """
        Exporta dados de analytics.
        
        Args:
            format: Formato de exportação ('json', 'csv')
        
        Returns:
            Dados exportados como string
        """
        try:
            export_data = {
                'metadata': {
                    'export_timestamp': time.time(),
                    'total_waypoint_executions': len(self.waypoint_executions),
                    'total_route_executions': len(self.route_executions),
                    'format_version': '1.0'
                },
                'waypoint_executions': [
                    {
                        'waypoint_id': ex.waypoint_id,
                        'waypoint_name': ex.waypoint_name,
                        'waypoint_type': ex.waypoint_type.value,
                        'timestamp': ex.timestamp,
                        'duration': ex.duration,
                        'success': ex.success,
                        'route_context': ex.route_context,
                        'metadata': ex.metadata
                    }
                    for ex in self.waypoint_executions
                ],
                'route_executions': [
                    {
                        'route_id': ex.route_id,
                        'timestamp': ex.timestamp,
                        'waypoints_executed': ex.waypoints_executed,
                        'total_duration': ex.total_duration,
                        'total_distance': ex.total_distance,
                        'success_count': ex.success_count,
                        'failure_count': ex.failure_count,
                        'optimization_strategy': ex.optimization_strategy.value,
                        'route_score': ex.route_score,
                        'metadata': ex.metadata
                    }
                    for ex in self.route_executions
                ],
                'analytics_summary': self.get_performance_summary()
            }
            
            if format.lower() == 'json':
                return json.dumps(export_data, indent=2)
            else:
                # Outros formatos podem ser implementados
                return json.dumps(export_data, indent=2)
                
        except Exception as e:
            self.logger.error(f"Erro ao exportar dados: {e}")
            return "{}"
    
    def clear_analytics_data(self, older_than_hours: Optional[float] = None):
        """
        Limpa dados de analytics.
        
        Args:
            older_than_hours: Limpar dados mais antigos que X horas (None = limpar tudo)
        """
        try:
            if older_than_hours is None:
                # Limpar tudo
                self.waypoint_executions.clear()
                self.route_executions.clear()
                self.waypoint_metrics.clear()
                self.type_metrics.clear()
                self.route_metrics.clear()
                self._clear_cache()
                
                self.logger.info("Todos os dados de analytics limpos")
            else:
                # Limpar dados antigos
                cutoff_time = time.time() - (older_than_hours * 3600)
                
                # Filtrar execuções
                self.waypoint_executions = deque(
                    [ex for ex in self.waypoint_executions if ex.timestamp > cutoff_time],
                    maxlen=self.max_executions
                )
                
                self.route_executions = deque(
                    [ex for ex in self.route_executions if ex.timestamp > cutoff_time],
                    maxlen=self.max_executions // 10
                )
                
                # Reconstruir métricas
                self._rebuild_metrics()
                self._clear_cache()
                
                self.logger.info(f"Dados mais antigos que {older_than_hours}h removidos")
                
        except Exception as e:
            self.logger.error(f"Erro ao limpar dados: {e}")
    
    def _rebuild_metrics(self):
        """Reconstrói métricas a partir dos dados existentes."""
        # Limpar métricas atuais
        self.waypoint_metrics.clear()
        self.type_metrics.clear()
        self.route_metrics.clear()
        
        # Reconstruir a partir das execuções
        for execution in self.waypoint_executions:
            self._update_waypoint_metrics(execution)
            self._update_type_metrics(execution)
        
        for route_execution in self.route_executions:
            self._update_route_metrics(route_execution)
    
    def _get_cached_report(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Busca relatório no cache unificado."""
        if self.use_unified_cache and self.unified_cache:
            full_key = f"analytics_report_{cache_key}"
            return self.unified_cache.get('waypoint_analytics', full_key)
        return None
    
    def _cache_report(self, cache_key: str, report: Dict[str, Any]):
        """Armazena relatório no cache unificado."""
        if self.use_unified_cache and self.unified_cache:
            full_key = f"analytics_report_{cache_key}"
            self.unified_cache.put('waypoint_analytics', full_key, report)
    
    def _invalidate_cache(self):
        """Invalida cache quando necessário."""
        # Invalidar cache a cada 50 novas execuções
        if len(self.waypoint_executions) % 50 == 0:
            self._clear_cache()
    
    def _clear_cache(self):
        """Limpa cache de relatórios."""
        if self.use_unified_cache and self.unified_cache:
            self.unified_cache.clear('waypoint_analytics')
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Retorna dados formatados para dashboard."""
        try:
            return {
                'current_status': {
                    'total_executions': len(self.waypoint_executions),
                    'recent_success_rate': self._get_recent_success_rate(),
                    'avg_duration': self._get_recent_avg_duration(),
                    'active_waypoints': len(self.waypoint_metrics)
                },
                'quick_stats': {
                    'total_waypoints': len(self.waypoint_metrics),
                    'total_routes': len(self.route_executions),
                    'best_performing_type': self._get_best_performing_type(),
                    'optimal_strategy': self._get_optimal_strategy()
                },
                'recent_insights': self._generate_performance_insights()[-3:],
                'performance_indicator': self._get_performance_indicator()
            }
        except Exception as e:
            self.logger.error(f"Erro ao gerar dados do dashboard: {e}")
            return {}
    
    def _get_recent_success_rate(self) -> float:
        """Taxa de sucesso das últimas 50 execuções."""
        if not self.waypoint_executions:
            return 0.0
        
        recent = list(self.waypoint_executions)[-50:]
        return sum(1 for ex in recent if ex.success) / len(recent)
    
    def _get_recent_avg_duration(self) -> float:
        """Duração média das últimas 50 execuções."""
        if not self.waypoint_executions:
            return 0.0
        
        recent = list(self.waypoint_executions)[-50:]
        return statistics.mean([ex.duration for ex in recent])
    
    def _get_best_performing_type(self) -> str:
        """Tipo de waypoint com melhor performance."""
        type_analytics = self.get_type_analytics()
        if not type_analytics:
            return "N/A"
        
        best_type = max(type_analytics.items(), key=lambda x: x[1]['success_rate'])
        return best_type[0]
    
    def _get_optimal_strategy(self) -> str:
        """Estratégia de rota com melhor performance."""
        route_analytics = self.get_route_analytics()
        if not route_analytics:
            return "N/A"
        
        best_strategy = max(route_analytics.items(), key=lambda x: x[1]['success_rate'])
        return best_strategy[0]
    
    def _get_performance_indicator(self) -> str:
        """Indicador geral de performance."""
        if len(self.waypoint_executions) < 10:
            return "insufficient_data"
        
        recent_success = self._get_recent_success_rate()
        
        if recent_success >= 0.9:
            return "excellent"
        elif recent_success >= 0.8:
            return "good"
        elif recent_success >= 0.6:
            return "fair"
        else:
            return "poor"