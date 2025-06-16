"""
Detector de performance do sistema.
"""

import psutil
import time
import threading
from typing import Dict, Any, Optional
from collections import deque

from ..core.interfaces import ITimingDetector
from utils.unified_logging import get_logger


class SystemPerformanceDetector(ITimingDetector):
    """
    Detector de performance do sistema baseado em métricas de CPU, memória e I/O.
    """
    
    def __init__(self, measurement_window: int = 20):
        self.logger = get_logger('SystemPerformanceDetector')
        
        # Buffer de medições
        self.measurement_window = measurement_window
        self.performance_history: deque = deque(maxlen=measurement_window)
        
        # Estado
        self.last_measurement = 0.0
        self.last_confidence = 0.0
        self.measurement_lock = threading.Lock()
        
        # Baseline do sistema
        self.baseline_cpu = None
        self.baseline_memory = None
        self.baseline_disk_io = None
        
        # Configurações
        self.cpu_weight = 0.4
        self.memory_weight = 0.3
        self.disk_weight = 0.2
        self.network_weight = 0.1
        
        self._establish_baseline()
        self.logger.info("System performance detector inicializado")
    
    def _establish_baseline(self):
        """Estabelece baseline de performance do sistema."""
        try:
            # Coletar várias amostras para baseline
            cpu_samples = []
            memory_samples = []
            
            for _ in range(5):
                cpu_samples.append(psutil.cpu_percent(interval=0.1))
                memory_samples.append(psutil.virtual_memory().percent)
                time.sleep(0.2)
            
            self.baseline_cpu = sum(cpu_samples) / len(cpu_samples)
            self.baseline_memory = sum(memory_samples) / len(memory_samples)
            
            # I/O baseline
            disk_io = psutil.disk_io_counters()
            if disk_io:
                self.baseline_disk_io = disk_io.read_time + disk_io.write_time
            
            self.logger.info(f"Baseline estabelecido: CPU={self.baseline_cpu:.1f}%, RAM={self.baseline_memory:.1f}%")
            
        except Exception as e:
            self.logger.error(f"Erro ao estabelecer baseline: {e}")
            self.baseline_cpu = 20.0  # Valores padrão conservadores
            self.baseline_memory = 40.0
    
    def measure_lag(self) -> float:
        """Calcula lag baseado na performance do sistema."""
        with self.measurement_lock:
            try:
                # Coletar métricas atuais
                current_metrics = self._collect_system_metrics()
                
                # Calcular score de performance
                performance_score = self._calculate_performance_score(current_metrics)
                
                # Converter para lag (menor performance = maior lag)
                # Score de 1.0 = 0ms lag, Score de 0.0 = 1000ms lag
                calculated_lag = (1.0 - performance_score) * 1000.0
                
                # Adicionar ao histórico
                measurement = {
                    'timestamp': time.time(),
                    'metrics': current_metrics,
                    'performance_score': performance_score,
                    'calculated_lag': calculated_lag
                }
                self.performance_history.append(measurement)
                
                # Suavizar com histórico recente
                if len(self.performance_history) >= 3:
                    recent_lags = [m['calculated_lag'] for m in list(self.performance_history)[-3:]]
                    self.last_measurement = sum(recent_lags) / len(recent_lags)
                else:
                    self.last_measurement = calculated_lag
                
                # Calcular confiança
                self.last_confidence = self._calculate_confidence(current_metrics)
                
                self.logger.debug(f"System lag: {self.last_measurement:.1f}ms (score: {performance_score:.2f})")
                
                return self.last_measurement
                
            except Exception as e:
                self.logger.error(f"Erro ao medir performance do sistema: {e}")
                self.last_measurement = 100.0  # Lag moderado como fallback
                self.last_confidence = 0.3
                return self.last_measurement
    
    def _collect_system_metrics(self) -> Dict[str, Any]:
        """Coleta métricas atuais do sistema."""
        metrics = {}
        
        try:
            # CPU
            metrics['cpu_percent'] = psutil.cpu_percent(interval=0.1)
            metrics['cpu_count'] = psutil.cpu_count()
            metrics['load_avg'] = psutil.getloadavg() if hasattr(psutil, 'getloadavg') else [0, 0, 0]
            
            # Memória
            memory = psutil.virtual_memory()
            metrics['memory_percent'] = memory.percent
            metrics['memory_available'] = memory.available
            metrics['memory_used'] = memory.used
            
            # Swap
            swap = psutil.swap_memory()
            metrics['swap_percent'] = swap.percent
            
            # Disco I/O
            disk_io = psutil.disk_io_counters()
            if disk_io:
                metrics['disk_read_time'] = disk_io.read_time
                metrics['disk_write_time'] = disk_io.write_time
                metrics['disk_busy_time'] = disk_io.read_time + disk_io.write_time
            else:
                metrics['disk_busy_time'] = 0
            
            # Rede I/O
            net_io = psutil.net_io_counters()
            if net_io:
                metrics['network_packets_sent'] = net_io.packets_sent
                metrics['network_packets_recv'] = net_io.packets_recv
                metrics['network_errors'] = net_io.errin + net_io.errout
            
            # Processos
            metrics['process_count'] = len(psutil.pids())
            
            # Boot time (para uptime)
            metrics['boot_time'] = psutil.boot_time()
            metrics['uptime'] = time.time() - psutil.boot_time()
            
        except Exception as e:
            self.logger.error(f"Erro ao coletar métricas: {e}")
        
        return metrics
    
    def _calculate_performance_score(self, metrics: Dict[str, Any]) -> float:
        """Calcula score de performance (0.0 - 1.0)."""
        scores = {}
        
        # Score de CPU
        cpu_usage = metrics.get('cpu_percent', 0)
        if cpu_usage <= 30:
            scores['cpu'] = 1.0
        elif cpu_usage <= 60:
            scores['cpu'] = 0.8
        elif cpu_usage <= 80:
            scores['cpu'] = 0.5
        else:
            scores['cpu'] = 0.2
        
        # Score de memória
        memory_usage = metrics.get('memory_percent', 0)
        if memory_usage <= 50:
            scores['memory'] = 1.0
        elif memory_usage <= 70:
            scores['memory'] = 0.8
        elif memory_usage <= 85:
            scores['memory'] = 0.5
        else:
            scores['memory'] = 0.2
        
        # Score de disco
        disk_busy = metrics.get('disk_busy_time', 0)
        baseline_disk = self.baseline_disk_io or 0
        if disk_busy <= baseline_disk * 1.5:
            scores['disk'] = 1.0
        elif disk_busy <= baseline_disk * 3:
            scores['disk'] = 0.7
        else:
            scores['disk'] = 0.4
        
        # Score de rede (baseado em erros)
        network_errors = metrics.get('network_errors', 0)
        if network_errors == 0:
            scores['network'] = 1.0
        elif network_errors < 10:
            scores['network'] = 0.8
        else:
            scores['network'] = 0.5
        
        # Score ponderado
        weighted_score = (
            scores['cpu'] * self.cpu_weight +
            scores['memory'] * self.memory_weight +
            scores['disk'] * self.disk_weight +
            scores['network'] * self.network_weight
        )
        
        return max(0.0, min(1.0, weighted_score))
    
    def _calculate_confidence(self, metrics: Dict[str, Any]) -> float:
        """Calcula confiança da medição."""
        confidence_factors = []
        
        # Confiança baseada na disponibilidade de métricas
        expected_keys = ['cpu_percent', 'memory_percent', 'process_count']
        available_keys = sum(1 for key in expected_keys if key in metrics and metrics[key] is not None)
        availability_confidence = available_keys / len(expected_keys)
        confidence_factors.append(availability_confidence)
        
        # Confiança baseada na estabilidade de medições
        if len(self.performance_history) >= 3:
            recent_scores = [m['performance_score'] for m in list(self.performance_history)[-3:]]
            score_variance = max(recent_scores) - min(recent_scores)
            stability_confidence = max(0.0, 1.0 - score_variance * 2)  # Baixa variância = alta confiança
            confidence_factors.append(stability_confidence)
        
        # Confiança baseada no uptime (sistema recém reiniciado = menor confiança)
        uptime = metrics.get('uptime', 0)
        if uptime > 3600:  # 1 hora
            uptime_confidence = 1.0
        elif uptime > 600:  # 10 minutos
            uptime_confidence = 0.8
        else:
            uptime_confidence = 0.5
        confidence_factors.append(uptime_confidence)
        
        return sum(confidence_factors) / len(confidence_factors)
    
    def get_confidence(self) -> float:
        """Retorna confiança da medição atual."""
        return self.last_confidence
    
    def is_available(self) -> bool:
        """Verifica se detector está disponível."""
        try:
            # Teste básico das funções do psutil
            psutil.cpu_percent(interval=None)
            psutil.virtual_memory()
            return True
        except Exception:
            return False
    
    def get_detector_type(self) -> str:
        """Retorna tipo do detector."""
        return "system_performance"
    
    def get_system_status(self) -> Dict[str, Any]:
        """Retorna status detalhado do sistema."""
        if not self.performance_history:
            return {}
        
        latest = self.performance_history[-1]
        metrics = latest['metrics']
        
        return {
            'cpu_usage': metrics.get('cpu_percent', 0),
            'memory_usage': metrics.get('memory_percent', 0),
            'disk_busy': metrics.get('disk_busy_time', 0),
            'process_count': metrics.get('process_count', 0),
            'performance_score': latest['performance_score'],
            'calculated_lag': latest['calculated_lag'],
            'uptime_hours': metrics.get('uptime', 0) / 3600,
            'status': self._get_status_text(latest['performance_score'])
        }
    
    def _get_status_text(self, score: float) -> str:
        """Converte score em texto descritivo."""
        if score >= 0.8:
            return "Excelente"
        elif score >= 0.6:
            return "Boa"
        elif score >= 0.4:
            return "Regular"
        elif score >= 0.2:
            return "Ruim"
        else:
            return "Crítica"
    
    def get_resource_recommendations(self) -> list:
        """Gera recomendações baseadas no estado atual."""
        if not self.performance_history:
            return []
        
        latest = self.performance_history[-1]
        metrics = latest['metrics']
        recommendations = []
        
        # CPU
        cpu_usage = metrics.get('cpu_percent', 0)
        if cpu_usage > 80:
            recommendations.append("🔴 CPU alta - considere fechar programas desnecessários")
        elif cpu_usage > 60:
            recommendations.append("🟡 CPU moderada - monitore performance")
        
        # Memória
        memory_usage = metrics.get('memory_percent', 0)
        if memory_usage > 85:
            recommendations.append("🔴 Memória alta - feche aplicações ou adicione mais RAM")
        elif memory_usage > 70:
            recommendations.append("🟡 Memória moderada - monitore uso")
        
        # Swap
        swap_usage = metrics.get('swap_percent', 0)
        if swap_usage > 50:
            recommendations.append("🔴 Swap alto - sistema pode estar lento")
        
        # Geral
        if latest['performance_score'] < 0.3:
            recommendations.append("🔴 Performance crítica - reinicialização recomendada")
        
        return recommendations