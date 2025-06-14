"""
Sistema de Rastreamento e Navegação Automática para Itens
"""

from .item_detector import ItemDetector
from .navigation_system import NavigationSystem
from .item_tracker import ItemTracker
from .template_manager import TemplateManager

__all__ = [
    'ItemDetector',
    'NavigationSystem', 
    'ItemTracker',
    'TemplateManager'
]