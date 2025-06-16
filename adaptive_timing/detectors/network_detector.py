"""
Detector de latência de rede.
"""

import subprocess
import statistics
import time
import threading
from typing import List, Optional
from collections import deque

from ..core.interfaces import ITimingDetector
from utils.unified_logging import get_logger


class NetworkLatencyDetector(ITimingDetector):
    """
    Detector de latência de rede usando ping e análise de pacotes.
    """
    
    def __init__(self, target_hosts: List[str] = None, measurement_window: int = 10):
        self.logger = get_logger('NetworkLatencyDetector')
        
        # Hosts para testar latência
        self.target_hosts = target_hosts or [
            '8.8.8.8',          # Google DNS
            '1.1.1.1',          # Cloudflare DNS
            'google.com',       # Google
            'cloudflare.com'    # Cloudflare
        ]
        
        # Buffer de medições para análise
        self.measurement_window = measurement_window
        self.ping_history: deque = deque(maxlen=measurement_window)
        
        # Estado do detector
        self.last_measurement = 0.0
        self.last_confidence = 0.0
        self.is_measuring = False
        self.measurement_lock = threading.Lock()
        
        # Configurações
        self.ping_timeout = 3.0
        self.ping_count = 3
        self.max_acceptable_loss = 0.3  # 30% packet loss
        
        self.logger.info(f"Network detector inicializado com {len(self.target_hosts)} hosts")
    
    def measure_lag(self) -> float:
        """Mede latência de rede atual em milissegundos."""
        with self.measurement_lock:
            if self.is_measuring:
                return self.last_measurement
            
            self.is_measuring = True
            
            try:
                # Coletar pings de múltiplos hosts
                ping_results = []
                
                for host in self.target_hosts[:2]:  # Usar apenas 2 hosts para velocidade
                    ping_result = self._ping_host(host)
                    if ping_result is not None:
                        ping_results.append(ping_result)
                
                if ping_results:
                    # Usar mediana para reduzir impacto de outliers
                    median_ping = statistics.median(ping_results)
                    
                    # Adicionar ao histórico
                    self.ping_history.append({
                        'timestamp': time.time(),
                        'ping': median_ping,
                        'samples': len(ping_results)
                    })
                    
                    self.last_measurement = median_ping
                    self.last_confidence = min(1.0, len(ping_results) / len(self.target_hosts))
                    
                    self.logger.debug(f"Network lag: {median_ping:.1f}ms (confidence: {self.last_confidence:.2f})")
                else:
                    # Sem resultados válidos
                    self.last_measurement = 1000.0  # Assumir lag alto
                    self.last_confidence = 0.0
                    self.logger.warning("Não foi possível medir latência de rede")
                
                return self.last_measurement
                
            except Exception as e:
                self.logger.error(f"Erro ao medir latência de rede: {e}")
                self.last_measurement = 500.0
                self.last_confidence = 0.0
                return self.last_measurement
            
            finally:
                self.is_measuring = False
    
    def _ping_host(self, host: str) -> Optional[float]:
        """Executa ping para um host específico."""
        try:
            # Comando ping multiplataforma
            import platform
            system = platform.system().lower()
            
            if system == "windows":
                cmd = ['ping', '-n', str(self.ping_count), '-w', str(int(self.ping_timeout * 1000)), host]
            else:
                cmd = ['ping', '-c', str(self.ping_count), '-W', str(int(self.ping_timeout)), host]
            
            # Executar ping
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.ping_timeout + 2
            )
            
            if result.returncode == 0:
                return self._parse_ping_output(result.stdout, system)
            else:
                self.logger.debug(f"Ping falhou para {host}: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            self.logger.debug(f"Ping timeout para {host}")
            return None
        except Exception as e:
            self.logger.debug(f"Erro ao pingar {host}: {e}")
            return None
    
    def _parse_ping_output(self, output: str, system: str) -> Optional[float]:
        """Extrai tempo de ping da saída do comando."""
        try:
            lines = output.split('\n')
            ping_times = []
            
            for line in lines:
                if system == "windows":
                    # Windows: "Reply from ... time=23ms"
                    if "time=" in line and "ms" in line:
                        time_part = line.split("time=")[1].split("ms")[0]
                        ping_times.append(float(time_part))
                else:
                    # Linux/Mac: "64 bytes from ... time=23.4 ms"
                    if "time=" in line:
                        time_part = line.split("time=")[1].split(" ")[0]
                        ping_times.append(float(time_part))
            
            if ping_times:
                return statistics.mean(ping_times)
            else:
                return None
                
        except (ValueError, IndexError) as e:
            self.logger.debug(f"Erro ao parsear ping: {e}")
            return None
    
    def get_confidence(self) -> float:
        """Retorna confiança da medição atual."""
        # Confiança baseada em:
        # 1. Número de hosts que responderam
        # 2. Consistência das medições recentes
        # 3. Idade da última medição
        
        base_confidence = self.last_confidence
        
        # Reduzir confiança se medição é muito antiga
        if self.ping_history:
            last_measurement_age = time.time() - self.ping_history[-1]['timestamp']
            if last_measurement_age > 30:  # 30 segundos
                base_confidence *= 0.5
        
        # Aumentar confiança se medições são consistentes
        if len(self.ping_history) >= 3:
            recent_pings = [m['ping'] for m in list(self.ping_history)[-3:]]
            ping_variance = statistics.variance(recent_pings)
            
            if ping_variance < 50:  # Baixa variância = alta confiança
                base_confidence = min(1.0, base_confidence * 1.2)
        
        return max(0.0, min(1.0, base_confidence))
    
    def is_available(self) -> bool:
        """Verifica se detector está disponível."""
        try:
            # Teste rápido de ping
            import platform
            system = platform.system().lower()
            
            if system == "windows":
                cmd = ['ping', '-n', '1', '-w', '1000', '8.8.8.8']
            else:
                cmd = ['ping', '-c', '1', '-W', '1', '8.8.8.8']
            
            result = subprocess.run(cmd, capture_output=True, timeout=3)
            return result.returncode == 0
            
        except Exception:
            return False
    
    def get_detector_type(self) -> str:
        """Retorna tipo do detector."""
        return "network_latency"
    
    def get_network_quality_score(self) -> float:
        """Calcula score de qualidade da rede (0.0 - 1.0)."""
        if not self.ping_history:
            return 0.5
        
        recent_pings = [m['ping'] for m in list(self.ping_history)[-5:]]
        avg_ping = statistics.mean(recent_pings)
        
        # Score baseado em latência
        if avg_ping <= 50:
            return 1.0  # Excelente
        elif avg_ping <= 100:
            return 0.8  # Boa
        elif avg_ping <= 200:
            return 0.6  # Regular
        elif avg_ping <= 500:
            return 0.4  # Ruim
        else:
            return 0.2  # Muito ruim
    
    def get_ping_statistics(self) -> dict:
        """Retorna estatísticas detalhadas de ping."""
        if not self.ping_history:
            return {}
        
        pings = [m['ping'] for m in self.ping_history]
        
        return {
            'count': len(pings),
            'min': min(pings),
            'max': max(pings),
            'mean': statistics.mean(pings),
            'median': statistics.median(pings),
            'stdev': statistics.stdev(pings) if len(pings) > 1 else 0,
            'quality_score': self.get_network_quality_score()
        }