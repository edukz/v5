"""
Estratégias de busca para memory scanning.
"""

from .pattern_search import PatternSearchStrategy
from .double_scan import DoubleScanStrategy  
from .auto_detect import AutoDetectStrategy

__all__ = [
    'PatternSearchStrategy',
    'DoubleScanStrategy',
    'AutoDetectStrategy'
]