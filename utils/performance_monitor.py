#!/usr/bin/env python3
"""
Monitor de Performance - PokeTibia Bot v4.0

Coleta métricas em tempo real para identificar gargalos e otimizações.
"""
import time
import psutil
import threading
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field
from collections import defaultdict, deque
import json
from pathlib import Path

@dataclass
class PerformanceMetric:
    """Representa uma métrica de performance."""
    name: str
    value: float
    timestamp: float
    category: str = "general"
    unit: str = "ms"

@dataclass 
class PerformanceReport:
    """Relatório de performance."""
    total_time: float
    avg_fps: float
    memory_usage: float
    cpu_usage: float
    hotspots: List[Dict] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)

class PerformanceMonitor:
    """Monitor de performance em tempo real."""
    
    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        self.timers: Dict[str, float] = {}
        self.counters: Dict[str, int] = defaultdict(int)
        self.start_time = time.time()
        self.lock = threading.Lock()
        
        # Métricas do sistema
        self.process = psutil.Process()
        self.system_metrics = deque(maxlen=100)
        
        # Thread de coleta
        self.monitoring = False
        self.monitor_thread = None
    
    def start_monitoring(self) -> None:
        """Inicia monitoramento em background."""
        if not self.enabled or self.monitoring:
            return
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._collect_system_metrics, daemon=True)
        self.monitor_thread.start()
    
    def stop_monitoring(self) -> None:
        """Para o monitoramento."""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1)
    
    def _collect_system_metrics(self) -> None:
        """Coleta métricas do sistema periodicamente."""
        while self.monitoring:
            try:
                memory_info = self.process.memory_info()
                cpu_percent = self.process.cpu_percent()
                
                metric = {
                    'timestamp': time.time(),
                    'memory_mb': memory_info.rss / 1024 / 1024,
                    'cpu_percent': cpu_percent,
                    'threads': self.process.num_threads()
                }
                
                with self.lock:
                    self.system_metrics.append(metric)
                
                time.sleep(1)  # Coleta a cada segundo
                
            except Exception:
                continue
    
    def start_timer(self, name: str) -> None:
        """Inicia timer para uma operação."""
        if not self.enabled:
            return
        self.timers[name] = time.time()
    
    def end_timer(self, name: str, category: str = "timing") -> float:
        """Finaliza timer e registra métrica."""
        if not self.enabled or name not in self.timers:
            return 0.0
        
        duration = (time.time() - self.timers[name]) * 1000  # ms
        self.add_metric(name, duration, category, "ms")
        del self.timers[name]
        return duration
    
    def add_metric(self, name: str, value: float, category: str = "general", unit: str = "ms") -> None:
        """Adiciona métrica manual."""
        if not self.enabled:
            return
        
        metric = PerformanceMetric(name, value, time.time(), category, unit)
        
        with self.lock:
            self.metrics[name].append(metric)
    
    def count_event(self, name: str) -> None:
        """Conta eventos/ocorrências."""
        if not self.enabled:
            return
        
        with self.lock:
            self.counters[name] += 1
    
    def time_function(self, func: Callable, name: Optional[str] = None) -> Callable:
        """Decorator para medir tempo de execução de função."""
        if not self.enabled:
            return func
        
        func_name = name or f"{func.__module__}.{func.__name__}"
        
        def wrapper(*args, **kwargs):
            self.start_timer(func_name)
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                self.end_timer(func_name, "function")
        
        return wrapper
    
    def get_avg_metric(self, name: str, last_n: int = 100) -> float:
        """Obtém média de uma métrica."""
        with self.lock:
            if name not in self.metrics:
                return 0.0
            
            recent_metrics = list(self.metrics[name])[-last_n:]
            if not recent_metrics:
                return 0.0
            
            return sum(m.value for m in recent_metrics) / len(recent_metrics)
    
    def get_hotspots(self, min_avg_time: float = 10.0) -> List[Dict]:
        """Identifica hotspots de performance."""
        hotspots = []
        
        with self.lock:
            for name, metrics_deque in self.metrics.items():
                if not metrics_deque:
                    continue
                
                metrics_list = list(metrics_deque)
                avg_time = sum(m.value for m in metrics_list) / len(metrics_list)
                
                if avg_time >= min_avg_time:
                    hotspots.append({
                        'name': name,
                        'avg_time': round(avg_time, 2),
                        'max_time': round(max(m.value for m in metrics_list), 2),
                        'count': len(metrics_list),
                        'category': metrics_list[0].category
                    })
        
        return sorted(hotspots, key=lambda x: x['avg_time'], reverse=True)
    
    def generate_suggestions(self, hotspots: List[Dict]) -> List[str]:
        """Gera sugestões de otimização baseadas nos hotspots."""
        suggestions = []
        
        for hotspot in hotspots[:3]:  # Top 3 hotspots
            name = hotspot['name']
            avg_time = hotspot['avg_time']
            
            if 'movement' in name.lower():
                if avg_time > 50:
                    suggestions.append(f"🚀 Reduzir delays de movimento ({name}: {avg_time}ms)")
            
            elif 'pathfinding' in name.lower():
                if avg_time > 100:
                    suggestions.append(f"🧠 Otimizar algoritmo A* ({name}: {avg_time}ms)")
            
            elif 'memory' in name.lower():
                if avg_time > 20:
                    suggestions.append(f"💾 Otimizar leitura de memória ({name}: {avg_time}ms)")
            
            elif 'stairs' in name.lower():
                if avg_time > 1500:
                    suggestions.append(f"🪜 Reduzir cooldown de escadas ({name}: {avg_time}ms)")
            
            else:
                suggestions.append(f"⚡ Otimizar operação {name} ({avg_time}ms)")
        
        return suggestions
    
    def generate_report(self) -> PerformanceReport:
        """Gera relatório completo de performance."""
        if not self.enabled:
            return PerformanceReport(0, 0, 0, 0)
        
        total_time = time.time() - self.start_time
        
        # Calcular FPS (baseado em operações de movimento)
        movement_count = self.counters.get('movement_operations', 0)
        avg_fps = movement_count / total_time if total_time > 0 else 0
        
        # Métricas do sistema
        with self.lock:
            system_data = list(self.system_metrics)
        
        if system_data:
            avg_memory = sum(m['memory_mb'] for m in system_data) / len(system_data)
            avg_cpu = sum(m['cpu_percent'] for m in system_data) / len(system_data)
        else:
            avg_memory = avg_cpu = 0
        
        # Identificar hotspots
        hotspots = self.get_hotspots()
        suggestions = self.generate_suggestions(hotspots)
        
        return PerformanceReport(
            total_time=round(total_time, 2),
            avg_fps=round(avg_fps, 2),
            memory_usage=round(avg_memory, 2),
            cpu_usage=round(avg_cpu, 2),
            hotspots=hotspots,
            suggestions=suggestions
        )
    
    def save_report(self, filepath: str = None) -> str:
        """Salva relatório em arquivo JSON."""
        if filepath is None:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filepath = f"logs/performance/report_{timestamp}.json"
        
        # Garantir que diretório existe
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        report = self.generate_report()
        
        # Converter para dict para serialização
        report_dict = {
            'timestamp': time.strftime("%Y-%m-%d %H:%M:%S"),
            'total_time': report.total_time,
            'avg_fps': report.avg_fps,
            'memory_usage': report.memory_usage,
            'cpu_usage': report.cpu_usage,
            'hotspots': report.hotspots,
            'suggestions': report.suggestions,
            'counters': dict(self.counters)
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report_dict, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def print_report(self) -> None:
        """Exibe relatório formatado."""
        report = self.generate_report()
        
        print("\n📊 RELATÓRIO DE PERFORMANCE")
        print("=" * 50)
        print(f"⏱️ Tempo total: {report.total_time}s")
        print(f"🎯 FPS médio: {report.avg_fps}")
        print(f"💾 Memória: {report.memory_usage:.1f} MB")
        print(f"🔥 CPU: {report.cpu_usage:.1f}%")
        
        if report.hotspots:
            print(f"\n🔴 HOTSPOTS DE PERFORMANCE ({len(report.hotspots)}):")
            for hotspot in report.hotspots[:5]:
                print(f"   • {hotspot['name']}: {hotspot['avg_time']}ms (máx: {hotspot['max_time']}ms)")
        
        if report.suggestions:
            print(f"\n💡 SUGESTÕES DE OTIMIZAÇÃO:")
            for suggestion in report.suggestions:
                print(f"   • {suggestion}")
        
        print(f"\n📈 EVENTOS CONTADOS:")
        for event, count in self.counters.items():
            print(f"   • {event}: {count}")

# Instância global do monitor
performance_monitor = PerformanceMonitor()

# Funções de conveniência
def start_timer(name: str) -> None:
    """Inicia timer global."""
    performance_monitor.start_timer(name)

def end_timer(name: str, category: str = "timing") -> float:
    """Finaliza timer global."""
    return performance_monitor.end_timer(name, category)

def count_event(name: str) -> None:
    """Conta evento global."""
    performance_monitor.count_event(name)

def time_function(name: str = None):
    """Decorator para timing de função."""
    def decorator(func):
        return performance_monitor.time_function(func, name)
    return decorator

if __name__ == "__main__":
    # Demonstração do sistema
    print("🧪 Testando monitor de performance...")
    
    monitor = PerformanceMonitor()
    monitor.start_monitoring()
    
    # Simular operações
    monitor.start_timer("test_operation")
    time.sleep(0.1)
    monitor.end_timer("test_operation")
    
    monitor.count_event("movement_operations")
    monitor.add_metric("custom_metric", 42.5, "test", "units")
    
    time.sleep(2)  # Aguardar coleta de métricas
    
    monitor.print_report()
    filepath = monitor.save_report()
    
    monitor.stop_monitoring()
    
    print(f"\n✅ Relatório salvo em: {filepath}")