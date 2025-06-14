"""
GM Detection System v2
======================

Sistema de detecção de GM refatorado seguindo Clean Architecture.
Integrado com sistema de cache unificado para máxima performance.
"""

from gm_detection_v2.application.detection_engine import DetectionEngine, DetectionConfig
from gm_detection_v2.integration.bot_integration import GMDetectionBotAdapter, create_gm_detection_adapter
from gm_detection_v2.integration.cache_integration import create_cache_integration

__version__ = "2.0.0"
__all__ = [
    "DetectionEngine", 
    "DetectionConfig",
    "GMDetectionBotAdapter",
    "create_gm_detection_adapter",
    "create_cache_integration"
]