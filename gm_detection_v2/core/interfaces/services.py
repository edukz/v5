"""
Service Interfaces
==================

Interfaces para serviços externos e utilitários.
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List, Tuple
import numpy as np
from ..entities.detection_area import DetectionRegion, Bounds
from ..entities.detection_result import DetectionResult


class IScreenCaptureService(ABC):
    """Interface para serviço de captura de tela."""
    
    @abstractmethod
    async def capture_region(self, region: DetectionRegion) -> Optional[np.ndarray]:
        """Captura região específica da tela."""
        pass
    
    @abstractmethod
    async def capture_full_screen(self, monitor: int = 1) -> Optional[np.ndarray]:
        """Captura tela inteira."""
        pass
    
    @abstractmethod
    async def capture_bounds(self, bounds: Bounds) -> Optional[np.ndarray]:
        """Captura área delimitada."""
        pass
    
    @abstractmethod
    def get_screen_size(self, monitor: int = 1) -> Tuple[int, int]:
        """Obtém tamanho da tela."""
        pass
    
    @abstractmethod
    def get_monitor_count(self) -> int:
        """Obtém número de monitores."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Verifica se captura está disponível."""
        pass


class IOCRService(ABC):
    """Interface para serviço de OCR."""
    
    @abstractmethod
    async def extract_text(self, image: np.ndarray, config: Optional[Dict[str, Any]] = None) -> str:
        """Extrai texto de imagem."""
        pass
    
    @abstractmethod
    async def extract_text_with_confidence(self, image: np.ndarray, 
                                          config: Optional[Dict[str, Any]] = None) -> List[Tuple[str, float]]:
        """Extrai texto com nível de confiança."""
        pass
    
    @abstractmethod
    async def find_text_regions(self, image: np.ndarray, target_text: str) -> List[Bounds]:
        """Encontra regiões que contêm texto específico."""
        pass
    
    @abstractmethod
    def preprocess_image(self, image: np.ndarray, for_text_type: str = "default") -> np.ndarray:
        """Pré-processa imagem para melhor OCR."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Verifica se OCR está disponível."""
        pass


class ITemplateMatchingService(ABC):
    """Interface para serviço de correspondência de templates."""
    
    @abstractmethod
    async def match_template(self, image: np.ndarray, template: np.ndarray, 
                           threshold: float = 0.8) -> List[Tuple[int, int, float]]:
        """Encontra correspondências de template na imagem."""
        pass
    
    @abstractmethod
    async def match_multiple_templates(self, image: np.ndarray, 
                                     templates: Dict[str, np.ndarray],
                                     threshold: float = 0.8) -> Dict[str, List[Tuple[int, int, float]]]:
        """Encontra correspondências de múltiplos templates."""
        pass
    
    @abstractmethod
    async def match_with_scale(self, image: np.ndarray, template: np.ndarray,
                             scales: List[float], threshold: float = 0.8) -> List[Tuple[int, int, float, float]]:
        """Encontra correspondências com diferentes escalas."""
        pass
    
    @abstractmethod
    def preprocess_template(self, template: np.ndarray) -> np.ndarray:
        """Pré-processa template para melhor correspondência."""
        pass
    
    @abstractmethod
    def create_multi_scale_templates(self, template: np.ndarray, 
                                   scales: List[float]) -> Dict[float, np.ndarray]:
        """Cria templates em múltiplas escalas."""
        pass


class IColorAnalysisService(ABC):
    """Interface para serviço de análise de cores."""
    
    @abstractmethod
    async def extract_dominant_colors(self, image: np.ndarray, k: int = 5) -> List[Tuple[int, int, int]]:
        """Extrai cores dominantes da imagem."""
        pass
    
    @abstractmethod
    async def find_color_regions(self, image: np.ndarray, target_color: Tuple[int, int, int],
                               tolerance: int = 20) -> List[Bounds]:
        """Encontra regiões com cor específica."""
        pass
    
    @abstractmethod
    async def analyze_text_colors(self, image: np.ndarray) -> List[Tuple[str, Tuple[int, int, int], float]]:
        """Analisa cores de texto na imagem."""
        pass
    
    @abstractmethod
    def color_distance(self, color1: Tuple[int, int, int], color2: Tuple[int, int, int]) -> float:
        """Calcula distância entre duas cores."""
        pass
    
    @abstractmethod
    def is_similar_color(self, color1: Tuple[int, int, int], color2: Tuple[int, int, int], 
                        tolerance: int = 20) -> bool:
        """Verifica se duas cores são similares."""
        pass


class IImageProcessingService(ABC):
    """Interface para serviço de processamento de imagem."""
    
    @abstractmethod
    async def enhance_image(self, image: np.ndarray, enhancement_type: str = "auto") -> np.ndarray:
        """Melhora qualidade da imagem."""
        pass
    
    @abstractmethod
    async def detect_shapes(self, image: np.ndarray, shape_type: str = "circles") -> List[Tuple[int, int, int]]:
        """Detecta formas geométricas na imagem."""
        pass
    
    @abstractmethod
    async def detect_edges(self, image: np.ndarray) -> np.ndarray:
        """Detecta bordas na imagem."""
        pass
    
    @abstractmethod
    async def filter_noise(self, image: np.ndarray, filter_type: str = "gaussian") -> np.ndarray:
        """Remove ruído da imagem."""
        pass
    
    @abstractmethod
    def resize_image(self, image: np.ndarray, new_size: Tuple[int, int]) -> np.ndarray:
        """Redimensiona imagem."""
        pass
    
    @abstractmethod
    def crop_image(self, image: np.ndarray, bounds: Bounds) -> np.ndarray:
        """Corta imagem."""
        pass


class IResponseService(ABC):
    """Interface para serviço de resposta a detecções."""
    
    @abstractmethod
    async def execute_response(self, detection_result: DetectionResult) -> Dict[str, Any]:
        """Executa resposta à detecção."""
        pass
    
    @abstractmethod
    async def pause_bot(self) -> bool:
        """Pausa o bot."""
        pass
    
    @abstractmethod
    async def take_screenshot(self, filename: Optional[str] = None) -> str:
        """Tira screenshot."""
        pass
    
    @abstractmethod
    async def play_alert_sound(self, sound_type: str = "default") -> bool:
        """Toca som de alerta."""
        pass
    
    @abstractmethod
    async def show_notification(self, title: str, message: str) -> bool:
        """Exibe notificação."""
        pass
    
    @abstractmethod
    async def log_detection(self, detection_result: DetectionResult) -> None:
        """Registra detecção no log."""
        pass
    
    @abstractmethod
    async def execute_stealth_actions(self) -> List[str]:
        """Executa ações furtivas."""
        pass


class ICacheService(ABC):
    """Interface para serviço de cache."""
    
    @abstractmethod
    async def get(self, cache_name: str, key: str) -> Optional[Any]:
        """Obtém valor do cache."""
        pass
    
    @abstractmethod
    async def put(self, cache_name: str, key: str, value: Any) -> None:
        """Armazena valor no cache."""
        pass
    
    @abstractmethod
    async def invalidate(self, cache_name: str, key: str) -> bool:
        """Invalida entrada do cache."""
        pass
    
    @abstractmethod
    async def clear_cache(self, cache_name: str) -> None:
        """Limpa cache específico."""
        pass
    
    @abstractmethod
    def get_cache_stats(self, cache_name: str) -> Dict[str, Any]:
        """Obtém estatísticas do cache."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Verifica se cache está disponível."""
        pass


class IEventService(ABC):
    """Interface para serviço de eventos."""
    
    @abstractmethod
    async def emit_detection_event(self, detection_result: DetectionResult) -> None:
        """Emite evento de detecção."""
        pass
    
    @abstractmethod
    async def emit_system_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """Emite evento do sistema."""
        pass
    
    @abstractmethod
    def subscribe_to_events(self, event_type: str, callback: Any) -> str:
        """Inscreve-se para receber eventos."""
        pass
    
    @abstractmethod
    def unsubscribe_from_events(self, subscription_id: str) -> bool:
        """Cancela inscrição de eventos."""
        pass
