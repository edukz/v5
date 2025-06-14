"""
Testes para métricas não cobertas no módulo analytics.metrics.
"""

import pytest
import os
import sys
from datetime import datetime, timedelta
from dataclasses import asdict

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analytics.metrics import GlobalMetrics, PerformanceMetric


class TestGlobalMetrics:
    """Testes para a classe GlobalMetrics."""
    
    def test_initialization_defaults(self):
        """Testa inicialização com valores padrão."""
        metrics = GlobalMetrics()
        
        assert metrics.total_sessions == 0
        assert metrics.total_paths_executed == 0
        assert metrics.total_errors == 0
        assert metrics.total_distance == 0.0
        assert metrics.total_time_seconds == 0.0
        assert metrics.most_used_paths == {}
        assert metrics.average_session_duration == 0.0
        assert metrics.average_path_duration == 0.0
        assert metrics.error_rate == 0.0
        assert metrics.success_rate == 0.0
        assert metrics.peak_hours == {}
    
    def test_initialization_with_values(self):
        """Testa inicialização com valores customizados."""
        most_used = {"path1.json": 10, "path2.json": 5}
        peak_hours = {10: 5, 14: 8, 20: 3}
        
        metrics = GlobalMetrics(
            total_sessions=100,
            total_paths_executed=500,
            total_errors=10,
            total_distance=5000.5,
            total_time_seconds=36000.0,
            most_used_paths=most_used,
            average_session_duration=360.0,
            average_path_duration=72.0,
            error_rate=0.05,
            success_rate=0.95,
            peak_hours=peak_hours
        )
        
        assert metrics.total_sessions == 100
        assert metrics.total_paths_executed == 500
        assert metrics.total_errors == 10
        assert metrics.total_distance == 5000.5
        assert metrics.total_time_seconds == 36000.0
        assert metrics.most_used_paths == most_used
        assert metrics.average_session_duration == 360.0
        assert metrics.average_path_duration == 72.0
        assert metrics.error_rate == 0.05
        assert metrics.success_rate == 0.95
        assert metrics.peak_hours == peak_hours
    
    def test_post_init_none_handling(self):
        """Testa que __post_init__ trata None corretamente."""
        metrics = GlobalMetrics(
            most_used_paths=None,
            peak_hours=None
        )
        
        assert metrics.most_used_paths == {}
        assert metrics.peak_hours == {}
    
    def test_dataclass_functionality(self):
        """Testa funcionalidades de dataclass."""
        metrics1 = GlobalMetrics(total_sessions=10)
        metrics2 = GlobalMetrics(total_sessions=10)
        metrics3 = GlobalMetrics(total_sessions=20)
        
        # Teste de igualdade
        assert metrics1 == metrics2
        assert metrics1 != metrics3
        
        # Teste de conversão para dict
        metrics_dict = asdict(metrics1)
        assert isinstance(metrics_dict, dict)
        assert metrics_dict['total_sessions'] == 10
    
    def test_update_metrics(self):
        """Testa atualização de métricas."""
        metrics = GlobalMetrics()
        
        # Simular atualizações
        metrics.total_sessions += 1
        metrics.total_paths_executed += 5
        metrics.total_errors += 2
        metrics.total_distance += 250.5
        metrics.total_time_seconds += 300.0
        
        assert metrics.total_sessions == 1
        assert metrics.total_paths_executed == 5
        assert metrics.total_errors == 2
        assert metrics.total_distance == 250.5
        assert metrics.total_time_seconds == 300.0
    
    def test_most_used_paths_tracking(self):
        """Testa rastreamento de caminhos mais usados."""
        metrics = GlobalMetrics()
        
        # Simular uso de caminhos
        paths = ["path1.json", "path2.json", "path1.json", "path3.json", "path1.json"]
        
        for path in paths:
            if path in metrics.most_used_paths:
                metrics.most_used_paths[path] += 1
            else:
                metrics.most_used_paths[path] = 1
        
        assert metrics.most_used_paths["path1.json"] == 3
        assert metrics.most_used_paths["path2.json"] == 1
        assert metrics.most_used_paths["path3.json"] == 1
    
    def test_peak_hours_tracking(self):
        """Testa rastreamento de horários de pico."""
        metrics = GlobalMetrics()
        
        # Simular atividade em diferentes horas
        hours = [10, 10, 14, 14, 14, 20, 10]
        
        for hour in hours:
            if hour in metrics.peak_hours:
                metrics.peak_hours[hour] += 1
            else:
                metrics.peak_hours[hour] = 1
        
        assert metrics.peak_hours[10] == 3
        assert metrics.peak_hours[14] == 3
        assert metrics.peak_hours[20] == 1
    
    def test_rate_calculations(self):
        """Testa cálculos de taxas."""
        metrics = GlobalMetrics(
            total_sessions=100,
            total_paths_executed=1000,
            total_errors=100,
            error_rate=0.10,
            success_rate=0.90
        )
        
        # Verificar valores percentuais
        assert metrics.error_rate * 100 == 10.0
        assert metrics.success_rate * 100 == 90.0
        
        # Verificar consistência
        assert abs((metrics.error_rate + metrics.success_rate) - 1.0) < 0.001


class TestPerformanceMetric:
    """Testes para a classe PerformanceMetric."""
    
    def test_initialization(self):
        """Testa inicialização básica."""
        timestamp = datetime.now()
        
        metric = PerformanceMetric(
            timestamp=timestamp,
            cpu_percent=45.5,
            memory_mb=512.3,
            pathfinding_time_ms=15.2,
            action_execution_time_ms=8.7
        )
        
        assert metric.timestamp == timestamp
        assert metric.cpu_percent == 45.5
        assert metric.memory_mb == 512.3
        assert metric.pathfinding_time_ms == 15.2
        assert metric.action_execution_time_ms == 8.7
        assert metric.fps == 0.0
    
    def test_initialization_with_fps(self):
        """Testa inicialização com FPS."""
        timestamp = datetime.now()
        
        metric = PerformanceMetric(
            timestamp=timestamp,
            cpu_percent=30.0,
            memory_mb=256.0,
            pathfinding_time_ms=10.0,
            action_execution_time_ms=5.0,
            fps=60.0
        )
        
        assert metric.fps == 60.0
    
    def test_performance_boundaries(self):
        """Testa valores limites de performance."""
        timestamp = datetime.now()
        
        # CPU máximo
        metric_high_cpu = PerformanceMetric(
            timestamp=timestamp,
            cpu_percent=100.0,
            memory_mb=1024.0,
            pathfinding_time_ms=50.0,
            action_execution_time_ms=30.0
        )
        assert metric_high_cpu.cpu_percent == 100.0
        
        # Valores mínimos
        metric_low = PerformanceMetric(
            timestamp=timestamp,
            cpu_percent=0.0,
            memory_mb=0.0,
            pathfinding_time_ms=0.0,
            action_execution_time_ms=0.0
        )
        assert metric_low.cpu_percent == 0.0
        assert metric_low.memory_mb == 0.0
    
    def test_total_processing_time(self):
        """Testa cálculo de tempo total de processamento."""
        metric = PerformanceMetric(
            timestamp=datetime.now(),
            cpu_percent=50.0,
            memory_mb=512.0,
            pathfinding_time_ms=20.0,
            action_execution_time_ms=15.0
        )
        
        # Tempo total de processamento
        total_time = metric.pathfinding_time_ms + metric.action_execution_time_ms
        assert total_time == 35.0
    
    def test_dataclass_comparison(self):
        """Testa comparação entre métricas."""
        timestamp1 = datetime.now()
        timestamp2 = timestamp1 + timedelta(seconds=1)
        
        metric1 = PerformanceMetric(
            timestamp=timestamp1,
            cpu_percent=50.0,
            memory_mb=512.0,
            pathfinding_time_ms=10.0,
            action_execution_time_ms=5.0
        )
        
        metric2 = PerformanceMetric(
            timestamp=timestamp1,
            cpu_percent=50.0,
            memory_mb=512.0,
            pathfinding_time_ms=10.0,
            action_execution_time_ms=5.0
        )
        
        metric3 = PerformanceMetric(
            timestamp=timestamp2,
            cpu_percent=60.0,
            memory_mb=600.0,
            pathfinding_time_ms=12.0,
            action_execution_time_ms=6.0
        )
        
        assert metric1 == metric2
        assert metric1 != metric3
    
    def test_performance_series(self):
        """Testa série de métricas de performance."""
        metrics = []
        base_time = datetime.now()
        
        # Simular 10 medições
        for i in range(10):
            metric = PerformanceMetric(
                timestamp=base_time + timedelta(seconds=i),
                cpu_percent=30.0 + i * 2,  # CPU aumentando
                memory_mb=256.0 + i * 10,  # Memória aumentando
                pathfinding_time_ms=10.0 + i * 0.5,
                action_execution_time_ms=5.0 + i * 0.2,
                fps=60.0 - i  # FPS diminuindo
            )
            metrics.append(metric)
        
        # Verificar tendências
        assert metrics[0].cpu_percent < metrics[-1].cpu_percent
        assert metrics[0].memory_mb < metrics[-1].memory_mb
        assert metrics[0].fps > metrics[-1].fps
        
        # Calcular médias
        avg_cpu = sum(m.cpu_percent for m in metrics) / len(metrics)
        avg_memory = sum(m.memory_mb for m in metrics) / len(metrics)
        
        assert 35 < avg_cpu < 45  # Média esperada
        assert 290 < avg_memory < 310  # Média esperada
    
    def test_conversion_to_dict(self):
        """Testa conversão para dicionário."""
        timestamp = datetime.now()
        
        metric = PerformanceMetric(
            timestamp=timestamp,
            cpu_percent=45.5,
            memory_mb=512.3,
            pathfinding_time_ms=15.2,
            action_execution_time_ms=8.7,
            fps=30.0
        )
        
        metric_dict = asdict(metric)
        
        assert isinstance(metric_dict, dict)
        assert metric_dict['cpu_percent'] == 45.5
        assert metric_dict['memory_mb'] == 512.3
        assert metric_dict['pathfinding_time_ms'] == 15.2
        assert metric_dict['action_execution_time_ms'] == 8.7
        assert metric_dict['fps'] == 30.0
        assert metric_dict['timestamp'] == timestamp


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])