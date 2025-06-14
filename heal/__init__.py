"""
Heal System Package
==================

Sistema completo de cura para o bot, incluindo:
- Detecção de HP via OCR
- Seletor de região HP
- Lógica de cura integrada ao cavebot
"""

from .heal_system import HealSystem
from .ocr_reader import OCRReader
from .hp_region_selector import HPRegionSelector

__all__ = ['HealSystem', 'OCRReader', 'HPRegionSelector']