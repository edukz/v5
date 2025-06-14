"""
Sistema de integração de waypoints para batalhas automatizadas.
Este módulo gerencia pontos estratégicos no mapa onde batalhas devem ocorrer.
"""

from .core.waypoint_manager import WaypointManager, BattleWaypoint, WaypointType, WaypointPriority
from .core.battle_context import BattleContext, WaypointBattleLogic, BattleState, ContextPriority
from .detectors.waypoint_detector import WaypointDetector, DetectionMethod, DetectionCandidate
from .optimization.route_optimizer import RouteOptimizer, OptimizationStrategy, OptimizedRoute, RouteSegment
from .analytics.waypoint_analytics import WaypointAnalytics, WaypointExecution, RouteExecution
from .integration.waypoint_integration import WaypointIntegration

__all__ = [
    # Core components
    'WaypointManager',
    'BattleWaypoint',
    'BattleContext', 
    'WaypointBattleLogic',
    'WaypointDetector',
    'RouteOptimizer',
    'WaypointAnalytics',
    'WaypointIntegration',
    
    # Enums
    'WaypointType',
    'WaypointPriority',
    'BattleState',
    'ContextPriority',
    'DetectionMethod',
    'OptimizationStrategy',
    
    # Data classes
    'DetectionCandidate',
    'OptimizedRoute',
    'RouteSegment',
    'WaypointExecution',
    'RouteExecution'
]