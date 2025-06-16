"""
Detector de lag específico do jogo.
"""

import time
import cv2
import numpy as np
import threading
from typing import Optional, Dict, Any, Tuple
from collections import deque

from ..core.interfaces import ITimingDetector
from utils.unified_logging import get_logger
import mss


class GameResponseDetector(ITimingDetector):
    """
    Detector de lag do jogo baseado em análise visual e resposta de ações.
    """
    
    def __init__(self, game_window_region: Optional[Tuple[int, int, int, int]] = None):
        self.logger = get_logger('GameResponseDetector')
        
        # Região do jogo na tela
        self.game_region = game_window_region  # (x, y, width, height)
        
        # Buffer de medições
        self.response_history: deque = deque(maxlen=30)
        self.frame_history: deque = deque(maxlen=5)
        
        # Estado
        self.last_measurement = 0.0
        self.last_confidence = 0.0
        self.is_measuring = False
        self.measurement_lock = threading.Lock()
        
        # Para detecção de mudanças visuais
        self.last_frame = None
        self.frame_comparison_threshold = 1000  # Threshold para considerar mudança significativa
        
        # Configurações
        self.max_response_time = 5000  # 5 segundos máximo
        self.min_confidence_samples = 3
        
        self.logger.info("Game response detector inicializado")
    
    def measure_lag(self) -> float:
        """Mede lag baseado na resposta visual do jogo."""
        with self.measurement_lock:
            if self.is_measuring:
                return self.last_measurement
            
            self.is_measuring = True
            
            try:
                # Método 1: Análise de frame rate
                frame_lag = self._measure_frame_response()
                
                # Método 2: Teste de ação-resposta (se possível)
                action_lag = self._measure_action_response()
                
                # Combinar medições
                if frame_lag is not None and action_lag is not None:
                    combined_lag = (frame_lag + action_lag) / 2
                    confidence = 0.9
                elif frame_lag is not None:
                    combined_lag = frame_lag
                    confidence = 0.7
                elif action_lag is not None:
                    combined_lag = action_lag
                    confidence = 0.6
                else:
                    # Fallback baseado em histórico
                    combined_lag = self._estimate_from_history()
                    confidence = 0.3
                
                # Adicionar ao histórico
                measurement = {
                    'timestamp': time.time(),
                    'frame_lag': frame_lag,
                    'action_lag': action_lag,
                    'combined_lag': combined_lag
                }
                self.response_history.append(measurement)
                
                # Suavizar com histórico
                if len(self.response_history) >= 3:
                    recent_lags = [m['combined_lag'] for m in list(self.response_history)[-3:]]
                    self.last_measurement = sum(recent_lags) / len(recent_lags)
                else:
                    self.last_measurement = combined_lag
                
                self.last_confidence = confidence
                
                self.logger.debug(f"Game lag: {self.last_measurement:.1f}ms (confidence: {confidence:.2f})")
                
                return self.last_measurement
                
            except Exception as e:
                self.logger.error(f"Erro ao medir lag do jogo: {e}")
                self.last_measurement = 200.0  # Lag moderado como fallback
                self.last_confidence = 0.2
                return self.last_measurement
            
            finally:
                self.is_measuring = False
    
    def _measure_frame_response(self) -> Optional[float]:
        """Mede resposta baseada em análise de frames."""
        try:
            if not self.game_region:
                return None
            
            # Capturar frame atual
            current_frame = self._capture_game_frame()
            if current_frame is None:
                return None
            
            # Adicionar ao histórico de frames
            frame_info = {
                'timestamp': time.time(),
                'frame': current_frame,
                'hash': self._calculate_frame_hash(current_frame)
            }
            self.frame_history.append(frame_info)
            
            # Precisa de pelo menos 2 frames para comparar
            if len(self.frame_history) < 2:
                return None
            
            # Analisar tempo entre mudanças significativas
            changes = self._detect_frame_changes()
            
            if changes:
                # Estimar lag baseado na frequência de mudanças
                avg_change_interval = sum(changes) / len(changes)
                
                # Converter para lag estimado
                # Intervalos maiores que o esperado indicam lag
                expected_interval = 100  # 100ms esperado entre mudanças
                estimated_lag = max(0, avg_change_interval - expected_interval)
                
                return min(estimated_lag, 1000)  # Cap em 1000ms
            
            return None
            
        except Exception as e:
            self.logger.debug(f"Erro na análise de frames: {e}")
            return None
    
    def _measure_action_response(self) -> Optional[float]:
        """Mede lag através de teste de ação simples."""
        try:
            # Por segurança, não executamos ações automáticas
            # Este método seria implementado quando integrado com o sistema de input
            # Por enquanto, retorna None para focar na análise visual
            return None
            
        except Exception as e:
            self.logger.debug(f"Erro no teste de ação: {e}")
            return None
    
    def _capture_game_frame(self) -> Optional[np.ndarray]:
        """Captura frame da região do jogo."""
        try:
            with mss.mss() as sct:
                if self.game_region:
                    x, y, width, height = self.game_region
                    region = {
                        'top': y,
                        'left': x,
                        'width': width,
                        'height': height
                    }
                    screenshot = sct.grab(region)
                else:
                    # Usar monitor principal se região não definida
                    screenshot = sct.grab(sct.monitors[1])
                
                # Converter para numpy array
                frame = np.array(screenshot)
                
                # Converter BGRA para BGR
                if frame.shape[2] == 4:
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                
                return frame
                
        except Exception as e:
            self.logger.debug(f"Erro ao capturar frame: {e}")
            return None
    
    def _calculate_frame_hash(self, frame: np.ndarray) -> int:
        """Calcula hash simples do frame para comparação."""
        try:
            # Redimensionar para análise mais rápida
            small_frame = cv2.resize(frame, (64, 64))
            
            # Converter para escala de cinza
            gray = cv2.cvtColor(small_frame, cv2.COLOR_BGR2GRAY)
            
            # Calcular hash baseado em média
            return hash(gray.mean())
            
        except Exception:
            return 0
    
    def _detect_frame_changes(self) -> list:
        """Detecta mudanças significativas entre frames."""
        changes = []
        
        try:
            if len(self.frame_history) < 2:
                return changes
            
            frames = list(self.frame_history)
            
            for i in range(1, len(frames)):
                prev_frame = frames[i-1]
                curr_frame = frames[i]
                
                # Comparar hashes
                if prev_frame['hash'] != curr_frame['hash']:
                    time_diff = (curr_frame['timestamp'] - prev_frame['timestamp']) * 1000  # ms
                    changes.append(time_diff)
            
            return changes
            
        except Exception as e:
            self.logger.debug(f"Erro ao detectar mudanças: {e}")
            return []
    
    def _estimate_from_history(self) -> float:
        """Estima lag baseado no histórico."""
        if not self.response_history:
            return 100.0  # Lag padrão moderado
        
        # Usar média das últimas medições válidas
        recent_measurements = list(self.response_history)[-5:]
        valid_lags = [m['combined_lag'] for m in recent_measurements if m['combined_lag'] is not None]
        
        if valid_lags:
            return sum(valid_lags) / len(valid_lags)
        else:
            return 100.0
    
    def get_confidence(self) -> float:
        """Retorna confiança da medição atual."""
        # Confiança baseada em vários fatores
        confidence_factors = []
        
        # Fator 1: Disponibilidade de região do jogo
        if self.game_region:
            confidence_factors.append(0.8)
        else:
            confidence_factors.append(0.4)
        
        # Fator 2: Quantidade de dados históricos
        history_factor = min(1.0, len(self.response_history) / 10)
        confidence_factors.append(history_factor)
        
        # Fator 3: Consistência das medições
        if len(self.response_history) >= 3:
            recent_lags = [m['combined_lag'] for m in list(self.response_history)[-3:]]
            valid_lags = [lag for lag in recent_lags if lag is not None]
            
            if len(valid_lags) >= 2:
                variance = max(valid_lags) - min(valid_lags)
                consistency_factor = max(0.0, 1.0 - variance / 500.0)  # Baixa variância = alta confiança
                confidence_factors.append(consistency_factor)
        
        # Fator 4: Idade da última medição
        if self.response_history:
            last_age = time.time() - self.response_history[-1]['timestamp']
            age_factor = max(0.0, 1.0 - last_age / 30.0)  # 30 segundos para expirar
            confidence_factors.append(age_factor)
        
        return sum(confidence_factors) / len(confidence_factors) if confidence_factors else 0.0
    
    def is_available(self) -> bool:
        """Verifica se detector está disponível."""
        try:
            # Testar captura de frame
            test_frame = self._capture_game_frame()
            return test_frame is not None
        except Exception:
            return False
    
    def get_detector_type(self) -> str:
        """Retorna tipo do detector."""
        return "game_response"
    
    def set_game_region(self, region: Tuple[int, int, int, int]):
        """Define região do jogo na tela."""
        self.game_region = region
        self.logger.info(f"Região do jogo definida: {region}")
    
    def get_game_performance_metrics(self) -> Dict[str, Any]:
        """Retorna métricas de performance do jogo."""
        if not self.response_history:
            return {}
        
        recent_data = list(self.response_history)[-10:]
        
        frame_lags = [m['frame_lag'] for m in recent_data if m['frame_lag'] is not None]
        action_lags = [m['action_lag'] for m in recent_data if m['action_lag'] is not None]
        combined_lags = [m['combined_lag'] for m in recent_data if m['combined_lag'] is not None]
        
        metrics = {
            'measurements_count': len(recent_data),
            'frame_analysis_available': len(frame_lags) > 0,
            'action_analysis_available': len(action_lags) > 0
        }
        
        if combined_lags:
            metrics.update({
                'avg_lag': sum(combined_lags) / len(combined_lags),
                'min_lag': min(combined_lags),
                'max_lag': max(combined_lags),
                'lag_stability': 1.0 - (max(combined_lags) - min(combined_lags)) / 1000.0
            })
        
        return metrics
    
    def calibrate_for_game(self, calibration_duration: float = 10.0):
        """Calibra detector para o jogo específico."""
        self.logger.info(f"Iniciando calibração do detector por {calibration_duration}s")
        
        start_time = time.time()
        calibration_data = []
        
        while time.time() - start_time < calibration_duration:
            # Capturar frame e analisar
            frame = self._capture_game_frame()
            if frame is not None:
                calibration_data.append({
                    'timestamp': time.time(),
                    'frame_size': frame.shape,
                    'frame_mean': frame.mean(),
                    'frame_std': frame.std()
                })
            
            time.sleep(0.5)
        
        if calibration_data:
            # Analisar dados de calibração
            frame_means = [d['frame_mean'] for d in calibration_data]
            frame_stds = [d['frame_std'] for d in calibration_data]
            
            # Ajustar threshold baseado na variabilidade observada
            mean_variability = max(frame_means) - min(frame_means)
            self.frame_comparison_threshold = max(500, mean_variability * 2)
            
            self.logger.info(f"Calibração concluída. Threshold: {self.frame_comparison_threshold}")
        else:
            self.logger.warning("Calibração falhou - nenhum frame capturado")