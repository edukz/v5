"""
Screen Capture Service
=====================

Serviço básico de captura de tela.
"""

import logging
from typing import Optional, Tuple
import numpy as np

from gm_detection_v2.core.entities.detection_area import DetectionRegion, Bounds
from gm_detection_v2.core.interfaces.services import IScreenCaptureService


class BasicScreenCaptureService(IScreenCaptureService):
    """Implementação básica do serviço de captura de tela."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.BasicScreenCaptureService")
        self._mss = None
        self._available = None
    
    def _get_mss(self):
        """Obtém instância MSS thread-safe."""
        if self._mss is None:
            try:
                import mss
                self._mss = mss.mss()
                self._available = True
            except ImportError:
                self.logger.error("MSS não disponível - instale com: pip install mss")
                self._available = False
            except Exception as e:
                self.logger.error(f"Erro ao inicializar MSS: {e}")
                self._available = False
        return self._mss
    
    async def capture_region(self, region: DetectionRegion) -> Optional[np.ndarray]:
        """Captura região específica da tela."""
        if not region.bounds:
            self.logger.warning(f"Região {region.name} sem bounds definidos")
            return None
        
        return await self.capture_bounds(region.bounds)
    
    async def capture_full_screen(self, monitor: int = 1) -> Optional[np.ndarray]:
        """Captura tela inteira."""
        mss_instance = self._get_mss()
        if not mss_instance:
            return None
        
        try:
            import cv2
            
            # Capturar monitor especificado
            screenshot = mss_instance.grab(mss_instance.monitors[monitor])
            
            # Converter para numpy array
            img = np.array(screenshot)
            
            # Converter BGRA para BGR
            return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            
        except Exception as e:
            self.logger.error(f"Erro ao capturar tela: {e}")
            return None
    
    async def capture_bounds(self, bounds: Bounds) -> Optional[np.ndarray]:
        """Captura área delimitada."""
        mss_instance = self._get_mss()
        if not mss_instance:
            return None
        
        try:
            import cv2
            
            # Definir região para MSS
            region = {
                "left": bounds.x,
                "top": bounds.y,
                "width": bounds.width,
                "height": bounds.height
            }
            
            # Capturar região
            screenshot = mss_instance.grab(region)
            
            # Converter para numpy array
            img = np.array(screenshot)
            
            # Converter BGRA para BGR
            return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            
        except Exception as e:
            self.logger.error(f"Erro ao capturar bounds: {e}")
            return None
    
    def get_screen_size(self, monitor: int = 1) -> Tuple[int, int]:
        """Obtém tamanho da tela."""
        mss_instance = self._get_mss()
        if not mss_instance:
            return (1920, 1080)  # Fallback padrão
        
        try:
            mon = mss_instance.monitors[monitor]
            return (mon["width"], mon["height"])
        except Exception as e:
            self.logger.error(f"Erro ao obter tamanho da tela: {e}")
            return (1920, 1080)
    
    def get_monitor_count(self) -> int:
        """Obtém número de monitores."""
        mss_instance = self._get_mss()
        if not mss_instance:
            return 1
        
        try:
            return len(mss_instance.monitors) - 1  # Excluir monitor "all"
        except Exception as e:
            self.logger.error(f"Erro ao contar monitores: {e}")
            return 1
    
    def is_available(self) -> bool:
        """Verifica se captura está disponível."""
        if self._available is None:
            self._get_mss()
        return self._available or False