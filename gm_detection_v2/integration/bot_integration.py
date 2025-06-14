"""
Bot Integration
==============

Adaptador para integração com o sistema de bot.
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime

from gm_detection_v2.application.detection_engine import DetectionEngine, DetectionConfig
from gm_detection_v2.core.entities.detection_result import DetectionResult
from gm_detection_v2.core.entities.detection_area import DetectionRegion, AreaProfile, AreaType, Bounds
from gm_detection_v2.core.entities.gm_profile import GMProfile


class GMDetectionBotAdapter:
    """Adaptador para integrar GM Detection v2 com o bot."""
    
    def __init__(self, detection_engine: DetectionEngine):
        self.detection_engine = detection_engine
        self.logger = logging.getLogger(f"{__name__}.GMDetectionBotAdapter")
        
        # Callbacks para eventos
        self._detection_callbacks: List[Callable] = []
        
        # Estado
        self._detection_history = []
        
        self.logger.info("GM Detection Bot Adapter initialized")
    
    async def start(self) -> None:
        """Inicia o sistema de detecção."""
        try:
            await self.detection_engine.initialize()
            await self.detection_engine.start_detection()
            
            # Adicionar callback para manter histórico
            self.detection_engine.add_detection_callback(self._handle_detection)
            
            self.logger.info("GM Detection system started via bot adapter")
        except Exception as e:
            self.logger.error(f"Error starting GM Detection: {e}")
            raise
    
    async def stop(self) -> None:
        """Para o sistema de detecção."""
        try:
            await self.detection_engine.stop_detection()
            self.logger.info("GM Detection system stopped via bot adapter")
        except Exception as e:
            self.logger.error(f"Error stopping GM Detection: {e}")
    
    def _handle_detection(self, result: DetectionResult) -> None:
        """Processa detecção para manter histórico."""
        # Adicionar ao histórico
        self._detection_history.append(result)
        
        # Manter apenas últimas 100 detecções
        if len(self._detection_history) > 100:
            self._detection_history = self._detection_history[-100:]
        
        # Chamar callbacks
        for callback in self._detection_callbacks:
            try:
                callback(result)
            except Exception as e:
                self.logger.error(f"Error in detection callback: {e}")
    
    def add_detection_callback(self, callback: Callable[[DetectionResult], None]) -> None:
        """Adiciona callback para detecções."""
        self._detection_callbacks.append(callback)
        self.logger.debug("Detection callback added")
    
    def get_detection_history(self) -> List[DetectionResult]:
        """Retorna histórico de detecções."""
        return self._detection_history.copy()
    
    def clear_history(self) -> None:
        """Limpa histórico de detecções."""
        self._detection_history.clear()
        self.logger.info("Detection history cleared")
    
    def get_status(self) -> Dict[str, Any]:
        """Obtém status do sistema."""
        return self.detection_engine.get_status()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Obtém estatísticas do sistema."""
        return self.detection_engine.get_statistics()
    
    async def test_detection(self) -> List[DetectionResult]:
        """Executa teste de detecção manual."""
        self.logger.info("Manual detection test triggered")
        
        try:
            results = await self.detection_engine.manual_detection()
            self.logger.info(f"Manual detection completed: {len(results)} results")
            return results
        except Exception as e:
            self.logger.error(f"Error in manual detection: {e}")
            return []
    
    async def update_config(self, config: Dict[str, Any]) -> None:
        """Atualiza configuração."""
        try:
            await self.detection_engine.update_config(config)
            self.logger.info("Configuration updated via bot adapter")
        except Exception as e:
            self.logger.error(f"Error updating configuration: {e}")


def create_gm_detection_adapter(detection_engine: DetectionEngine) -> GMDetectionBotAdapter:
    """Factory para criar adaptador do bot."""
    return GMDetectionBotAdapter(detection_engine)