# Core module
from .interfaces import (
    IPathfinder, IPathCache, IObstacleTracker,
    IPositionProvider, IInputController, IMovementController,
    IMovementStrategy
)
from .movement_engine import MovementEngine
from .factory import MovementFactory
from .adapters import (
    AStarAdapter, PathCacheAdapter, ObstacleTrackerAdapter,
    KeyboardInputController, MemoryPositionProvider
)
from .strategies import (
    DirectMovementStrategy, PathfindingMovementStrategy,
    CautiousMovementStrategy, TurboMovementStrategy
)

__all__ = [
    # Interfaces
    'IPathfinder', 'IPathCache', 'IObstacleTracker',
    'IPositionProvider', 'IInputController', 'IMovementController',
    'IMovementStrategy',
    # Implementações
    'MovementEngine', 'MovementFactory',
    # Adaptadores
    'AStarAdapter', 'PathCacheAdapter', 'ObstacleTrackerAdapter',
    'KeyboardInputController', 'MemoryPositionProvider',
    # Estratégias
    'DirectMovementStrategy', 'PathfindingMovementStrategy',
    'CautiousMovementStrategy', 'TurboMovementStrategy'
]