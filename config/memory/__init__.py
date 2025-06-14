"""
Módulo modular de memory scanning.
"""

from .regions import MemoryRegion, MemoryRegionManager
from .patterns import CoordinatePattern, PatternMatcher
from .heuristics import HeuristicCoordinateFinder, CoordinateRange
from .validators import CoordinateValidator, AddressValidator, MovementValidator, PatternValidator
from .strategies import PatternSearchStrategy, DoubleScanStrategy, AutoDetectStrategy

__all__ = [
    # Regiões de memória
    'MemoryRegion',
    'MemoryRegionManager',
    
    # Padrões
    'CoordinatePattern',
    'PatternMatcher',
    
    # Heurísticas
    'HeuristicCoordinateFinder',
    'CoordinateRange',
    
    # Validadores
    'CoordinateValidator',
    'AddressValidator',
    'MovementValidator',
    'PatternValidator',
    
    # Estratégias
    'PatternSearchStrategy',
    'DoubleScanStrategy',
    'AutoDetectStrategy'
]