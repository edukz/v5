"""
Otimizador principal de timing.
"""

import time
import statistics
from typing import Dict, Any, List, Optional
from collections import defaultdict, deque
from dataclasses import dataclass

from ..core.interfaces import ITimingOptimizer, LagContext, TimingMeasurement
from utils.unified_logging import get_logger


@dataclass
class OptimizationStrategy:
    """Estratégia de otimização de timing."""
    name: str
    description: str
    aggressive_factor: float  # 0.5 = conservador, 1.5 = agressivo
    learning_rate: float     # Taxa de aprendizado
    safety_margin: float     # Margem de segurança adicional
    min_samples: int         # Amostras mínimas para otimização


class TimingOptimizer(ITimingOptimizer):
    """
    Otimizador inteligente de timing que aprende e se adapta.
    """
    
    def __init__(self, strategy: str = "balanced"):
        self.logger = get_logger('TimingOptimizer')
        
        # Estratégias disponíveis
        self.strategies = {
            'conservative': OptimizationStrategy(
                name='conservative',
                description='Prioriza confiabilidade sobre velocidade',
                aggressive_factor=0.7,
                learning_rate=0.1,
                safety_margin=1.3,
                min_samples=10
            ),
            'balanced': OptimizationStrategy(
                name='balanced',
                description='Equilibra velocidade e confiabilidade',
                aggressive_factor=1.0,
                learning_rate=0.2,
                safety_margin=1.1,
                min_samples=5
            ),
            'aggressive': OptimizationStrategy(
                name='aggressive',
                description='Prioriza velocidade sobre segurança',
                aggressive_factor=1.3,
                learning_rate=0.3,
                safety_margin=0.9,
                min_samples=3
            ),
            'adaptive': OptimizationStrategy(
                name='adaptive',
                description='Adapta estratégia baseado em performance',
                aggressive_factor=1.0,
                learning_rate=0.25,
                safety_margin=1.05,
                min_samples=4
            )
        }
        
        self.current_strategy = self.strategies[strategy]
        
        # Dados de aprendizado
        self.action_statistics: Dict[str, Dict] = defaultdict(lambda: {
            'success_rate': deque(maxlen=50),
            'timing_history': deque(maxlen=100),
            'optimal_delays': deque(maxlen=30),
            'lag_correlations': deque(maxlen=40)
        })
        
        # Configurações adaptativas
        self.base_delays = {
            'movement': 0.2,
            'battle_attack': 0.8,
            'item_use': 0.5,
            'menu_navigation': 0.3,
            'skill_cast': 1.0
        }
        
        # Estado do otimizador
        self.learning_enabled = True
        self.optimization_active = True
        self.confidence_threshold = 0.6
        
        self.logger.info(f"Timing optimizer inicializado com estratégia '{strategy}'")
    
    def optimize_timing(self, action_type: str, lag_context: LagContext) -> float:
        """Otimiza timing para ação específica baseado no contexto de lag."""
        try:
            # Obter dados históricos da ação
            action_data = self.action_statistics[action_type]
            
            # Calcular delay base
            base_delay = self.base_delays.get(action_type, 0.5)
            
            # Aplicar otimizações
            optimized_delay = self._calculate_optimized_delay(
                action_type, base_delay, lag_context, action_data
            )
            
            # Aplicar margem de segurança
            final_delay = optimized_delay * self.current_strategy.safety_margin
            
            # Limites de sanidade
            min_delay = base_delay * 0.3
            max_delay = base_delay * 5.0
            final_delay = max(min_delay, min(max_delay, final_delay))
            
            self.logger.debug(f"Otimizado {action_type}: {base_delay:.3f}s → {final_delay:.3f}s")
            
            return final_delay
            
        except Exception as e:
            self.logger.error(f"Erro na otimização de timing: {e}")
            return self.base_delays.get(action_type, 0.5)
    
    def _calculate_optimized_delay(self, action_type: str, base_delay: float, 
                                 lag_context: LagContext, action_data: Dict) -> float:
        """Calcula delay otimizado baseado em múltiplos fatores."""
        
        # Fator 1: Ajuste baseado no lag atual
        lag_factor = self._calculate_lag_factor(lag_context)
        
        # Fator 2: Aprendizado histórico
        learning_factor = self._calculate_learning_factor(action_type, action_data)
        
        # Fator 3: Taxa de sucesso recente
        success_factor = self._calculate_success_factor(action_data)
        
        # Fator 4: Correlação com lag
        correlation_factor = self._calculate_correlation_factor(lag_context, action_data)
        
        # Combinar fatores
        combined_factor = (
            lag_factor * 0.3 +
            learning_factor * 0.25 +
            success_factor * 0.25 +
            correlation_factor * 0.2
        )
        
        # Aplicar agressividade da estratégia
        final_factor = combined_factor * self.current_strategy.aggressive_factor
        
        return base_delay * final_factor
    
    def _calculate_lag_factor(self, lag_context: LagContext) -> float:
        """Calcula fator de ajuste baseado no lag atual."""
        if not lag_context.is_valid:
            return 1.0
        
        # Converter lag para fator multiplicativo
        total_lag_ms = lag_context.total_lag
        
        if total_lag_ms <= 50:
            return 0.8  # Lag baixo = delays menores
        elif total_lag_ms <= 100:
            return 1.0  # Lag normal
        elif total_lag_ms <= 300:
            return 1.2  # Lag moderado
        elif total_lag_ms <= 500:
            return 1.5  # Lag alto
        else:
            return 2.0  # Lag muito alto
    
    def _calculate_learning_factor(self, action_type: str, action_data: Dict) -> float:
        """Calcula fator baseado no aprendizado histórico."""
        optimal_delays = list(action_data['optimal_delays'])
        
        if len(optimal_delays) < self.current_strategy.min_samples:
            return 1.0  # Dados insuficientes
        
        # Calcular delay ótimo médio baseado no histórico
        recent_optimal = optimal_delays[-10:]  # Últimos 10
        avg_optimal = statistics.mean(recent_optimal)
        base_delay = self.base_delays.get(action_type, 0.5)
        
        # Fator baseado na diferença do delay ótimo
        learning_factor = avg_optimal / base_delay
        
        # Suavizar mudanças com taxa de aprendizado
        current_factor = 1.0
        adjusted_factor = (
            current_factor * (1 - self.current_strategy.learning_rate) +
            learning_factor * self.current_strategy.learning_rate
        )
        
        return max(0.5, min(2.0, adjusted_factor))
    
    def _calculate_success_factor(self, action_data: Dict) -> float:
        """Calcula fator baseado na taxa de sucesso recente."""
        success_rates = list(action_data['success_rate'])
        
        if len(success_rates) < 3:
            return 1.0
        
        # Taxa de sucesso recente
        recent_success = statistics.mean(success_rates[-10:])
        
        if recent_success >= 0.95:
            return 0.9   # Alta taxa de sucesso = pode reduzir delays
        elif recent_success >= 0.85:
            return 1.0   # Taxa boa = manter
        elif recent_success >= 0.70:
            return 1.1   # Taxa moderada = aumentar ligeiramente
        else:
            return 1.3   # Taxa baixa = aumentar delays
    
    def _calculate_correlation_factor(self, lag_context: LagContext, action_data: Dict) -> float:
        """Calcula fator baseado na correlação entre lag e sucesso."""
        correlations = list(action_data['lag_correlations'])
        
        if len(correlations) < 5:
            return 1.0
        
        # Analisar se há correlação entre lag alto e falhas
        high_lag_failures = sum(1 for c in correlations[-10:] if c['lag'] > 200 and not c['success'])
        total_recent = min(10, len(correlations))
        
        if total_recent == 0:
            return 1.0
        
        failure_rate_high_lag = high_lag_failures / total_recent
        
        # Se há muitas falhas com lag alto, ser mais conservador
        if failure_rate_high_lag > 0.3:
            return 1.2
        elif failure_rate_high_lag > 0.1:
            return 1.1
        else:
            return 1.0
    
    def learn_from_result(self, measurement: TimingMeasurement):
        """Aprende com resultado de execução."""
        if not self.learning_enabled:
            return
        
        try:
            action_type = measurement.action_type
            action_data = self.action_statistics[action_type]
            
            # Registrar taxa de sucesso
            action_data['success_rate'].append(1.0 if measurement.success else 0.0)
            
            # Registrar histórico de timing
            action_data['timing_history'].append({
                'timestamp': measurement.timestamp,
                'expected': measurement.expected_delay,
                'actual': measurement.measured_delay,
                'success': measurement.success
            })
            
            # Se ação foi bem-sucedida, considerar o delay como potencialmente ótimo
            if measurement.success:
                # Calcular delay "ideal" baseado no resultado
                ideal_delay = self._calculate_ideal_delay(measurement)
                action_data['optimal_delays'].append(ideal_delay)
            
            # Registrar correlação com lag
            if measurement.context and 'lag_context' in measurement.context:
                lag_context = measurement.context['lag_context']
                action_data['lag_correlations'].append({
                    'lag': lag_context.total_lag,
                    'success': measurement.success,
                    'delay_used': measurement.expected_delay
                })
            
            # Adaptação da estratégia (apenas para estratégia adaptativa)
            if self.current_strategy.name == 'adaptive':
                self._adapt_strategy(action_type, action_data)
            
            self.logger.debug(f"Aprendizado registrado para {action_type}: sucesso={measurement.success}")
            
        except Exception as e:
            self.logger.error(f"Erro no aprendizado: {e}")
    
    def _calculate_ideal_delay(self, measurement: TimingMeasurement) -> float:
        """Calcula delay ideal baseado no resultado."""
        # Se ação foi bem-sucedida, o delay usado pode estar próximo do ideal
        base_ideal = measurement.expected_delay
        
        # Ajustar baseado na diferença entre esperado e real
        if measurement.delay_difference > 0:
            # Ação demorou mais que esperado - delay pode ser reduzido
            ideal = base_ideal * 0.95
        else:
            # Ação foi mais rápida - delay estava bom ou pode ser ainda menor
            ideal = base_ideal * 0.98
        
        return max(0.1, ideal)  # Nunca menor que 100ms
    
    def _adapt_strategy(self, action_type: str, action_data: Dict):
        """Adapta estratégia baseado na performance."""
        success_rates = list(action_data['success_rate'])
        
        if len(success_rates) < 20:  # Precisa de dados suficientes
            return
        
        recent_success = statistics.mean(success_rates[-10:])
        
        # Ajustar agressividade baseado no sucesso
        if recent_success >= 0.95:
            # Alta taxa de sucesso - pode ser mais agressivo
            self.current_strategy.aggressive_factor = min(1.4, self.current_strategy.aggressive_factor * 1.05)
            self.current_strategy.safety_margin = max(0.9, self.current_strategy.safety_margin * 0.98)
        elif recent_success < 0.80:
            # Taxa baixa - ser mais conservador
            self.current_strategy.aggressive_factor = max(0.7, self.current_strategy.aggressive_factor * 0.95)
            self.current_strategy.safety_margin = min(1.3, self.current_strategy.safety_margin * 1.02)
    
    def get_optimization_strategy(self) -> str:
        """Retorna estratégia de otimização atual."""
        return self.current_strategy.name
    
    def set_strategy(self, strategy_name: str):
        """Muda estratégia de otimização."""
        if strategy_name in self.strategies:
            self.current_strategy = self.strategies[strategy_name]
            self.logger.info(f"Estratégia alterada para '{strategy_name}'")
        else:
            self.logger.warning(f"Estratégia '{strategy_name}' não encontrada")
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Retorna resumo de performance por ação."""
        summary = {}
        
        for action_type, data in self.action_statistics.items():
            success_rates = list(data['success_rate'])
            timing_history = list(data['timing_history'])
            optimal_delays = list(data['optimal_delays'])
            
            if success_rates:
                summary[action_type] = {
                    'total_samples': len(success_rates),
                    'success_rate': statistics.mean(success_rates),
                    'recent_success': statistics.mean(success_rates[-10:]) if len(success_rates) >= 10 else statistics.mean(success_rates),
                    'optimal_delay_avg': statistics.mean(optimal_delays) if optimal_delays else None,
                    'learning_confidence': min(1.0, len(success_rates) / 20)
                }
        
        return summary
    
    def reset_learning_data(self, action_type: Optional[str] = None):
        """Reseta dados de aprendizado."""
        if action_type:
            if action_type in self.action_statistics:
                del self.action_statistics[action_type]
                self.logger.info(f"Dados de aprendizado resetados para '{action_type}'")
        else:
            self.action_statistics.clear()
            self.logger.info("Todos os dados de aprendizado resetados")
    
    def export_learning_data(self) -> Dict[str, Any]:
        """Exporta dados de aprendizado para análise."""
        export_data = {}
        
        for action_type, data in self.action_statistics.items():
            export_data[action_type] = {
                'success_rates': list(data['success_rate']),
                'timing_history': list(data['timing_history']),
                'optimal_delays': list(data['optimal_delays']),
                'lag_correlations': list(data['lag_correlations'])
            }
        
        return export_data
    
    def get_optimization_insights(self) -> List[str]:
        """Gera insights sobre otimização."""
        insights = []
        
        for action_type, data in self.action_statistics.items():
            success_rates = list(data['success_rate'])
            optimal_delays = list(data['optimal_delays'])
            
            if len(success_rates) >= 10:
                recent_success = statistics.mean(success_rates[-10:])
                
                if recent_success < 0.8:
                    insights.append(f"⚠️ {action_type}: Taxa de sucesso baixa ({recent_success:.1%})")
                elif recent_success > 0.95:
                    insights.append(f"✅ {action_type}: Excelente taxa de sucesso ({recent_success:.1%})")
                
                if optimal_delays:
                    base_delay = self.base_delays.get(action_type, 0.5)
                    avg_optimal = statistics.mean(optimal_delays)
                    if avg_optimal < base_delay * 0.8:
                        insights.append(f"🚀 {action_type}: Pode usar delays menores (ótimo: {avg_optimal:.3f}s)")
                    elif avg_optimal > base_delay * 1.5:
                        insights.append(f"🐌 {action_type}: Precisa de delays maiores (ótimo: {avg_optimal:.3f}s)")
        
        if not insights:
            insights.append("📊 Coletando dados para gerar insights...")
        
        return insights