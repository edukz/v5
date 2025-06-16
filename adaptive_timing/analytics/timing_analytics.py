"""
Sistema de analytics para timing adaptativo.
"""

import time
import statistics
import json
from typing import Dict, Any, List, Optional
from collections import defaultdict, deque
from datetime import datetime, timedelta

from ..core.interfaces import ITimingAnalytics, TimingMeasurement
from utils.unified_logging import get_logger


class TimingAnalytics(ITimingAnalytics):
    """
    Sistema completo de analytics para timing adaptativo.
    """
    
    def __init__(self, max_measurements: int = 10000):
        self.logger = get_logger('TimingAnalytics')
        
        # Armazenamento de medições
        self.max_measurements = max_measurements
        self.measurements: deque = deque(maxlen=max_measurements)
        
        # Métricas agregadas por ação
        self.action_metrics: Dict[str, Dict] = defaultdict(lambda: {
            'total_count': 0,
            'success_count': 0,
            'total_delay_expected': 0.0,
            'total_delay_actual': 0.0,
            'min_delay': float('inf'),
            'max_delay': 0.0,
            'delay_variance_sum': 0.0,
            'recent_success_rate': deque(maxlen=50)
        })
        
        # Métricas temporais
        self.hourly_stats = defaultdict(lambda: defaultdict(int))
        self.daily_stats = defaultdict(lambda: defaultdict(int))
        
        # Cache de relatórios
        self.report_cache = {}
        self.cache_expiry = {}
        
        # Configurações
        self.cache_ttl = 300  # 5 minutos
        self.insights_threshold = 50  # Mínimo de medições para insights
        
        self.logger.info("Timing analytics inicializado")
    
    def record_measurement(self, measurement: TimingMeasurement):
        """Registra uma medição para análise."""
        try:
            # Adicionar às medições
            self.measurements.append(measurement)
            
            # Atualizar métricas da ação
            self._update_action_metrics(measurement)
            
            # Atualizar métricas temporais
            self._update_temporal_metrics(measurement)
            
            # Invalidar cache se necessário
            self._invalidate_cache_if_needed()
            
            self.logger.debug(f"Medição registrada: {measurement.action_type}")
            
        except Exception as e:
            self.logger.error(f"Erro ao registrar medição: {e}")
    
    def _update_action_metrics(self, measurement: TimingMeasurement):
        """Atualiza métricas específicas da ação."""
        action = measurement.action_type
        metrics = self.action_metrics[action]
        
        # Contadores básicos
        metrics['total_count'] += 1
        if measurement.success:
            metrics['success_count'] += 1
        
        # Delays
        metrics['total_delay_expected'] += measurement.expected_delay
        metrics['total_delay_actual'] += measurement.measured_delay
        metrics['min_delay'] = min(metrics['min_delay'], measurement.expected_delay)
        metrics['max_delay'] = max(metrics['max_delay'], measurement.expected_delay)
        
        # Variância (para calcular depois)
        avg_delay = metrics['total_delay_expected'] / metrics['total_count']
        variance_contribution = (measurement.expected_delay - avg_delay) ** 2
        metrics['delay_variance_sum'] += variance_contribution
        
        # Taxa de sucesso recente
        metrics['recent_success_rate'].append(1.0 if measurement.success else 0.0)
    
    def _update_temporal_metrics(self, measurement: TimingMeasurement):
        """Atualiza métricas temporais."""
        timestamp = datetime.fromtimestamp(measurement.timestamp)
        
        # Métricas por hora
        hour_key = timestamp.strftime('%H')
        self.hourly_stats[hour_key]['total'] += 1
        if measurement.success:
            self.hourly_stats[hour_key]['success'] += 1
        
        # Métricas por dia da semana
        day_key = timestamp.strftime('%A')
        self.daily_stats[day_key]['total'] += 1
        if measurement.success:
            self.daily_stats[day_key]['success'] += 1
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Retorna métricas de performance completas."""
        # Verificar cache
        cache_key = 'performance_metrics'
        if self._is_cache_valid(cache_key):
            return self.report_cache[cache_key]
        
        try:
            metrics = {
                'overview': self._get_overview_metrics(),
                'by_action': self._get_action_metrics(),
                'temporal': self._get_temporal_metrics(),
                'performance_trends': self._get_performance_trends(),
                'efficiency_scores': self._get_efficiency_scores()
            }
            
            # Cache resultado
            self._cache_result(cache_key, metrics)
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar métricas: {e}")
            return {}
    
    def _get_overview_metrics(self) -> Dict[str, Any]:
        """Métricas gerais do sistema."""
        if not self.measurements:
            return {}
        
        total_measurements = len(self.measurements)
        successful_measurements = sum(1 for m in self.measurements if m.success)
        
        # Delays
        expected_delays = [m.expected_delay for m in self.measurements]
        actual_delays = [m.measured_delay for m in self.measurements]
        
        return {
            'total_measurements': total_measurements,
            'success_rate': successful_measurements / total_measurements,
            'avg_expected_delay': statistics.mean(expected_delays),
            'avg_actual_delay': statistics.mean(actual_delays),
            'delay_efficiency': statistics.mean(expected_delays) / statistics.mean(actual_delays) if statistics.mean(actual_delays) > 0 else 1.0,
            'measurement_period_hours': (max(m.timestamp for m in self.measurements) - min(m.timestamp for m in self.measurements)) / 3600,
            'actions_per_hour': total_measurements / max(1, (max(m.timestamp for m in self.measurements) - min(m.timestamp for m in self.measurements)) / 3600)
        }
    
    def _get_action_metrics(self) -> Dict[str, Any]:
        """Métricas detalhadas por tipo de ação."""
        action_data = {}
        
        for action_type, metrics in self.action_metrics.items():
            if metrics['total_count'] == 0:
                continue
            
            success_rate = metrics['success_count'] / metrics['total_count']
            avg_expected_delay = metrics['total_delay_expected'] / metrics['total_count']
            avg_actual_delay = metrics['total_delay_actual'] / metrics['total_count']
            
            # Calcular variância
            variance = metrics['delay_variance_sum'] / metrics['total_count']
            std_deviation = variance ** 0.5
            
            # Taxa de sucesso recente
            recent_success = list(metrics['recent_success_rate'])
            recent_success_rate = statistics.mean(recent_success) if recent_success else 0.0
            
            action_data[action_type] = {
                'total_executions': metrics['total_count'],
                'success_rate': success_rate,
                'recent_success_rate': recent_success_rate,
                'avg_expected_delay': avg_expected_delay,
                'avg_actual_delay': avg_actual_delay,
                'min_delay': metrics['min_delay'] if metrics['min_delay'] != float('inf') else 0,
                'max_delay': metrics['max_delay'],
                'delay_std_deviation': std_deviation,
                'efficiency_score': self._calculate_action_efficiency(action_type, metrics),
                'stability_score': self._calculate_action_stability(recent_success)
            }
        
        return action_data
    
    def _get_temporal_metrics(self) -> Dict[str, Any]:
        """Métricas temporais."""
        temporal_data = {
            'by_hour': {},
            'by_day': {},
            'peak_hours': [],
            'best_performance_windows': []
        }
        
        # Por hora
        for hour, stats in self.hourly_stats.items():
            if stats['total'] > 0:
                temporal_data['by_hour'][hour] = {
                    'total_actions': stats['total'],
                    'success_rate': stats['success'] / stats['total'],
                    'actions_per_hour': stats['total']
                }
        
        # Por dia da semana
        for day, stats in self.daily_stats.items():
            if stats['total'] > 0:
                temporal_data['by_day'][day] = {
                    'total_actions': stats['total'],
                    'success_rate': stats['success'] / stats['total']
                }
        
        # Identificar horários de pico
        if temporal_data['by_hour']:
            sorted_hours = sorted(temporal_data['by_hour'].items(), 
                                key=lambda x: x[1]['total_actions'], reverse=True)
            temporal_data['peak_hours'] = [hour for hour, _ in sorted_hours[:3]]
        
        # Melhores janelas de performance
        if temporal_data['by_hour']:
            sorted_by_success = sorted(temporal_data['by_hour'].items(), 
                                     key=lambda x: x[1]['success_rate'], reverse=True)
            temporal_data['best_performance_windows'] = [hour for hour, _ in sorted_by_success[:3]]
        
        return temporal_data
    
    def _get_performance_trends(self) -> Dict[str, Any]:
        """Análise de tendências de performance."""
        if len(self.measurements) < 20:
            return {}
        
        # Dividir medições em períodos
        recent_measurements = list(self.measurements)[-100:]  # Últimas 100
        older_measurements = list(self.measurements)[:-100] if len(self.measurements) > 100 else []
        
        trends = {}
        
        if older_measurements:
            # Taxa de sucesso
            recent_success_rate = sum(1 for m in recent_measurements if m.success) / len(recent_measurements)
            older_success_rate = sum(1 for m in older_measurements if m.success) / len(older_measurements)
            
            trends['success_rate_trend'] = {
                'recent': recent_success_rate,
                'older': older_success_rate,
                'change': recent_success_rate - older_success_rate,
                'improving': recent_success_rate > older_success_rate
            }
            
            # Delays médios
            recent_avg_delay = statistics.mean([m.expected_delay for m in recent_measurements])
            older_avg_delay = statistics.mean([m.expected_delay for m in older_measurements])
            
            trends['delay_trend'] = {
                'recent': recent_avg_delay,
                'older': older_avg_delay,
                'change': recent_avg_delay - older_avg_delay,
                'improving': recent_avg_delay < older_avg_delay  # Delays menores = melhor
            }
        
        return trends
    
    def _get_efficiency_scores(self) -> Dict[str, float]:
        """Calcula scores de eficiência por ação."""
        efficiency_scores = {}
        
        for action_type, metrics in self.action_metrics.items():
            if metrics['total_count'] >= 10:  # Mínimo para cálculo confiável
                efficiency_scores[action_type] = self._calculate_action_efficiency(action_type, metrics)
        
        return efficiency_scores
    
    def _calculate_action_efficiency(self, action_type: str, metrics: Dict) -> float:
        """Calcula score de eficiência para uma ação."""
        if metrics['total_count'] == 0:
            return 0.0
        
        # Fatores de eficiência
        success_rate = metrics['success_count'] / metrics['total_count']
        
        # Consistência de delays
        avg_delay = metrics['total_delay_expected'] / metrics['total_count']
        variance = metrics['delay_variance_sum'] / metrics['total_count']
        consistency_score = 1.0 / (1.0 + variance)  # Menor variância = melhor
        
        # Score combinado (0.0 - 1.0)
        efficiency = (success_rate * 0.7) + (consistency_score * 0.3)
        
        return min(1.0, max(0.0, efficiency))
    
    def _calculate_action_stability(self, recent_success: List[float]) -> float:
        """Calcula score de estabilidade baseado em sucessos recentes."""
        if len(recent_success) < 5:
            return 0.5  # Score neutro para poucos dados
        
        # Calcular variância da taxa de sucesso
        variance = statistics.variance(recent_success)
        
        # Converter para score (0.0 - 1.0)
        stability = 1.0 / (1.0 + variance * 10)  # Menor variância = maior estabilidade
        
        return min(1.0, max(0.0, stability))
    
    def generate_insights(self) -> List[str]:
        """Gera insights baseados nos dados coletados."""
        insights = []
        
        try:
            if len(self.measurements) < self.insights_threshold:
                insights.append(f"📊 Coletando dados... ({len(self.measurements)}/{self.insights_threshold} medições)")
                return insights
            
            # Insight sobre performance geral
            overview = self._get_overview_metrics()
            if overview:
                success_rate = overview['success_rate']
                if success_rate >= 0.95:
                    insights.append("🎯 Excelente taxa de sucesso geral!")
                elif success_rate < 0.8:
                    insights.append("⚠️ Taxa de sucesso baixa - verifique configurações")
            
            # Insights por ação
            action_metrics = self._get_action_metrics()
            for action_type, metrics in action_metrics.items():
                if metrics['total_executions'] >= 20:
                    if metrics['recent_success_rate'] < 0.8:
                        insights.append(f"🔴 {action_type}: Taxa de sucesso baixa ({metrics['recent_success_rate']:.1%})")
                    elif metrics['efficiency_score'] < 0.6:
                        insights.append(f"🟡 {action_type}: Eficiência pode melhorar (score: {metrics['efficiency_score']:.2f})")
                    elif metrics['efficiency_score'] > 0.9:
                        insights.append(f"✅ {action_type}: Excelente eficiência!")
            
            # Insights temporais
            temporal = self._get_temporal_metrics()
            if temporal['peak_hours']:
                peak_hour = temporal['peak_hours'][0]
                insights.append(f"📈 Horário de pico: {peak_hour}:00")
            
            if temporal['best_performance_windows']:
                best_hour = temporal['best_performance_windows'][0]
                insights.append(f"🌟 Melhor performance: {best_hour}:00")
            
            # Insights de tendências
            trends = self._get_performance_trends()
            if trends:
                if 'success_rate_trend' in trends:
                    trend = trends['success_rate_trend']
                    if trend['improving']:
                        insights.append("📈 Taxa de sucesso melhorando!")
                    elif trend['change'] < -0.1:
                        insights.append("📉 Taxa de sucesso em declínio")
        
        except Exception as e:
            self.logger.error(f"Erro ao gerar insights: {e}")
            insights.append("❌ Erro ao gerar insights")
        
        return insights or ["📊 Dados insuficientes para insights"]
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Verifica se cache é válido."""
        if cache_key not in self.report_cache:
            return False
        
        expiry_time = self.cache_expiry.get(cache_key, 0)
        return time.time() < expiry_time
    
    def _cache_result(self, cache_key: str, result: Any):
        """Armazena resultado no cache."""
        self.report_cache[cache_key] = result
        self.cache_expiry[cache_key] = time.time() + self.cache_ttl
    
    def _invalidate_cache_if_needed(self):
        """Invalida cache quando necessário."""
        # Invalidar cache a cada 100 novas medições
        if len(self.measurements) % 100 == 0:
            self.report_cache.clear()
            self.cache_expiry.clear()
    
    def export_data(self, format: str = 'json') -> str:
        """Exporta dados para análise externa."""
        try:
            export_data = {
                'metadata': {
                    'export_timestamp': time.time(),
                    'total_measurements': len(self.measurements),
                    'format_version': '1.0'
                },
                'measurements': [
                    {
                        'timestamp': m.timestamp,
                        'action_type': m.action_type,
                        'expected_delay': m.expected_delay,
                        'measured_delay': m.measured_delay,
                        'success': m.success,
                        'context': m.context
                    }
                    for m in self.measurements
                ],
                'metrics': self.get_performance_metrics()
            }
            
            if format.lower() == 'json':
                return json.dumps(export_data, indent=2)
            else:
                # Outros formatos podem ser implementados
                return json.dumps(export_data, indent=2)
                
        except Exception as e:
            self.logger.error(f"Erro ao exportar dados: {e}")
            return "{}"
    
    def clear_data(self, older_than_hours: Optional[float] = None):
        """Limpa dados antigos."""
        try:
            if older_than_hours is None:
                # Limpar tudo
                self.measurements.clear()
                self.action_metrics.clear()
                self.hourly_stats.clear()
                self.daily_stats.clear()
                self.report_cache.clear()
                self.cache_expiry.clear()
                self.logger.info("Todos os dados de analytics limpos")
            else:
                # Limpar dados mais antigos que X horas
                cutoff_time = time.time() - (older_than_hours * 3600)
                
                # Filtrar medições
                self.measurements = deque(
                    [m for m in self.measurements if m.timestamp > cutoff_time],
                    maxlen=self.max_measurements
                )
                
                # Reconstruir métricas (simplificado)
                self.action_metrics.clear()
                for measurement in self.measurements:
                    self._update_action_metrics(measurement)
                
                self.logger.info(f"Dados mais antigos que {older_than_hours}h removidos")
                
        except Exception as e:
            self.logger.error(f"Erro ao limpar dados: {e}")
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Retorna dados formatados para dashboard."""
        try:
            return {
                'current_status': {
                    'total_measurements': len(self.measurements),
                    'recent_success_rate': self._get_recent_success_rate(),
                    'avg_delay': self._get_recent_avg_delay(),
                    'active_actions': len(self.action_metrics)
                },
                'quick_stats': self._get_overview_metrics(),
                'top_actions': self._get_top_actions(),
                'recent_insights': self.generate_insights()[-3:],  # Últimos 3 insights
                'performance_indicator': self._get_performance_indicator()
            }
        except Exception as e:
            self.logger.error(f"Erro ao gerar dados do dashboard: {e}")
            return {}
    
    def _get_recent_success_rate(self) -> float:
        """Taxa de sucesso das últimas 50 medições."""
        if not self.measurements:
            return 0.0
        
        recent = list(self.measurements)[-50:]
        return sum(1 for m in recent if m.success) / len(recent)
    
    def _get_recent_avg_delay(self) -> float:
        """Delay médio das últimas 50 medições."""
        if not self.measurements:
            return 0.0
        
        recent = list(self.measurements)[-50:]
        return statistics.mean([m.expected_delay for m in recent])
    
    def _get_top_actions(self) -> List[Dict]:
        """Ações mais executadas."""
        sorted_actions = sorted(
            self.action_metrics.items(),
            key=lambda x: x[1]['total_count'],
            reverse=True
        )
        
        return [
            {
                'action': action,
                'count': metrics['total_count'],
                'success_rate': metrics['success_count'] / metrics['total_count'] if metrics['total_count'] > 0 else 0
            }
            for action, metrics in sorted_actions[:5]
        ]
    
    def _get_performance_indicator(self) -> str:
        """Indicador geral de performance."""
        if len(self.measurements) < 10:
            return "insufficient_data"
        
        recent_success = self._get_recent_success_rate()
        
        if recent_success >= 0.95:
            return "excellent"
        elif recent_success >= 0.85:
            return "good"
        elif recent_success >= 0.70:
            return "fair"
        else:
            return "poor"