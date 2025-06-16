"""
Pathfinding Movement Strategy
============================

Advanced strategy using A* pathfinding algorithm for optimal routing.
Best for complex environments with many obstacles.
"""

import logging
from typing import Dict, List, Optional, Set, Tuple
from ..interfaces import IMovementStrategy, IPathfinder, IObstacleTracker
from utils.unified_logging import get_module_logger


class PathfindingMovementStrategy(IMovementStrategy):
    """
    Strategy that uses A* pathfinding for optimal movement.
    
    Characteristics:
    - Optimal path calculation
    - Advanced obstacle avoidance
    - Considers known obstacles
    - Best for complex environments
    """
    
    def __init__(self, pathfinder: IPathfinder, obstacle_tracker: IObstacleTracker, 
                 config: Optional[Dict] = None):
        """
        Initialize pathfinding movement strategy.
        
        Args:
            pathfinder: A* pathfinding implementation
            obstacle_tracker: Obstacle tracking system
            config: Optional configuration parameters
        """
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.pathfinder = pathfinder
        self.obstacle_tracker = obstacle_tracker
        self.config = config or {}
        
        # Configuration defaults
        self.max_path_length = self.config.get('max_path_length', 100)
        self.recalculate_on_obstacle = self.config.get('recalculate_on_obstacle', True)
        self.use_diagonal_movement = self.config.get('use_diagonal_movement', True)
        self.obstacle_avoidance_radius = self.config.get('obstacle_avoidance_radius', 2)
        
        # Internal state
        self._current_path = []
        self._path_target = None
        self._failed_obstacles = set()  # Track obstacles that caused failures
        
        self.logger.debug(f"PathfindingMovementStrategy initialized with config: {self.config}")
    
    def calculate_path(self, start: Dict[str, int], target: Dict[str, int]) -> List[Dict[str, int]]:
        """
        Calculate optimal path using A* pathfinding.
        
        Args:
            start: Starting position {'x': int, 'y': int, 'z': int}
            target: Target position {'x': int, 'y': int, 'z': int}
            
        Returns:
            List of positions representing optimal path
        """
        try:
            self.logger.debug(f"Calculating A* path from {start} to {target}")
            
            # Update obstacle map
            obstacles = self.obstacle_tracker.get_known_obstacles()
            self.pathfinder.update_obstacles(obstacles)
            
            # Calculate path using A*
            path = self.pathfinder.find_path(start, target)
            
            if path:
                # Validate path length
                if len(path) > self.max_path_length:
                    self.logger.warning(f"Path too long ({len(path)} steps), truncating to {self.max_path_length}")
                    path = path[:self.max_path_length]
                
                # Store current path for reuse
                self._current_path = path
                self._path_target = target
                
                self.logger.info(f"A* path calculated: {len(path)} steps")
                return path
            else:
                self.logger.warning(f"A* pathfinding failed from {start} to {target}")
                
                # Fallback to direct movement
                return self._fallback_direct_path(start, target)
                
        except Exception as e:
            self.logger.error(f"Error calculating A* path: {e}")
            return self._fallback_direct_path(start, target)
    
    def handle_obstacle(self, current: Dict[str, int], blocked: Dict[str, int], 
                       target: Dict[str, int]) -> List[Dict[str, int]]:
        """
        Handle obstacle by recalculating optimal path.
        
        Args:
            current: Current position
            blocked: Position that is blocked
            target: Final target position
            
        Returns:
            New optimal path avoiding the obstacle
        """
        try:
            self.logger.debug(f"Handling obstacle at {blocked} via A* recalculation")
            
            # Mark obstacle as discovered
            self.obstacle_tracker.add_obstacle(blocked)
            self._failed_obstacles.add((blocked['x'], blocked['y'], blocked.get('z', 0)))
            
            if self.recalculate_on_obstacle:
                # Recalculate entire path from current position
                new_path = self.calculate_path(current, target)
                
                if new_path:
                    self.logger.info(f"Recalculated path around obstacle: {len(new_path)} steps")
                    return new_path
            
            # If recalculation fails, try local avoidance
            local_avoidance = self._local_obstacle_avoidance(current, blocked, target)
            if local_avoidance:
                self.logger.debug(f"Using local obstacle avoidance: {len(local_avoidance)} steps")
                return local_avoidance
            
            # Last resort: try to step around obstacle manually
            manual_avoidance = self._manual_obstacle_avoidance(current, blocked, target)
            if manual_avoidance:
                self.logger.debug(f"Using manual obstacle avoidance: {len(manual_avoidance)} steps")
                return manual_avoidance
            
            self.logger.warning(f"All obstacle avoidance methods failed for {blocked}")
            return []
            
        except Exception as e:
            self.logger.error(f"Error handling obstacle: {e}")
            return []
    
    def get_strategy_name(self) -> str:
        """Return strategy name."""
        return "pathfinding_astar"
    
    def _fallback_direct_path(self, start: Dict[str, int], target: Dict[str, int]) -> List[Dict[str, int]]:
        """Fallback to simple direct path when A* fails."""
        try:
            self.logger.debug("Using direct path fallback")
            path = []
            current = start.copy()
            
            while current['x'] != target['x'] or current['y'] != target['y']:
                # Calculate next step
                dx = target['x'] - current['x']
                dy = target['y'] - current['y']
                
                step_x = 0 if dx == 0 else (1 if dx > 0 else -1)
                step_y = 0 if dy == 0 else (1 if dy > 0 else -1)
                
                # If diagonal movement disabled, prioritize axis with larger distance
                if not self.use_diagonal_movement and step_x != 0 and step_y != 0:
                    if abs(dx) > abs(dy):
                        step_y = 0
                    else:
                        step_x = 0
                
                next_pos = {
                    'x': current['x'] + step_x,
                    'y': current['y'] + step_y,
                    'z': current.get('z', 0)
                }
                
                path.append(next_pos)
                current = next_pos
                
                # Safety check to prevent infinite loops
                if len(path) > self.max_path_length:
                    self.logger.warning("Direct path fallback exceeded max length")
                    break
            
            return path
            
        except Exception as e:
            self.logger.error(f"Error in direct path fallback: {e}")
            return []
    
    def _local_obstacle_avoidance(self, current: Dict[str, int], blocked: Dict[str, int], 
                                target: Dict[str, int]) -> List[Dict[str, int]]:
        """Local pathfinding around immediate obstacle."""
        try:
            # Create small local area around obstacle
            local_start = current
            local_target = target
            
            # Expand obstacle area slightly for safety
            expanded_obstacles = self._expand_obstacle_area(blocked)
            
            # Update pathfinder with expanded obstacles
            current_obstacles = self.obstacle_tracker.get_known_obstacles()
            current_obstacles.extend(expanded_obstacles)
            self.pathfinder.update_obstacles(current_obstacles)
            
            # Try pathfinding in local area
            local_path = self.pathfinder.find_path(local_start, local_target)
            
            if local_path and len(local_path) <= self.max_path_length:
                return local_path
            else:
                return []
                
        except Exception as e:
            self.logger.error(f"Error in local obstacle avoidance: {e}")
            return []
    
    def _manual_obstacle_avoidance(self, current: Dict[str, int], blocked: Dict[str, int], 
                                 target: Dict[str, int]) -> List[Dict[str, int]]:
        """Manual step-around obstacle avoidance."""
        try:
            # Find positions around the obstacle
            alternatives = []
            blocked_x, blocked_y = blocked['x'], blocked['y']
            current_z = current.get('z', 0)
            
            # 8 directions around obstacle
            directions = [
                (-1, -1), (-1, 0), (-1, 1),
                (0, -1),           (0, 1),
                (1, -1),  (1, 0),  (1, 1)
            ]
            
            for dx, dy in directions:
                alt_pos = {
                    'x': blocked_x + dx,
                    'y': blocked_y + dy,
                    'z': current_z
                }
                
                # Check if this position is known to be clear
                if not self._is_position_blocked(alt_pos):
                    alternatives.append(alt_pos)
            
            if alternatives:
                # Choose the alternative closest to target
                best_alt = min(alternatives, key=lambda pos: self._manhattan_distance(pos, target))
                
                # Create path: current -> best_alternative -> target
                path = [best_alt]
                remaining_path = self.calculate_path(best_alt, target)
                path.extend(remaining_path)
                
                return path
            
            return []
            
        except Exception as e:
            self.logger.error(f"Error in manual obstacle avoidance: {e}")
            return []
    
    def _expand_obstacle_area(self, obstacle: Dict[str, int]) -> List[Dict[str, int]]:
        """Expand obstacle area for safety margin."""
        expanded = []
        obstacle_x, obstacle_y = obstacle['x'], obstacle['y']
        obstacle_z = obstacle.get('z', 0)
        
        # Expand in radius around obstacle
        for dx in range(-self.obstacle_avoidance_radius, self.obstacle_avoidance_radius + 1):
            for dy in range(-self.obstacle_avoidance_radius, self.obstacle_avoidance_radius + 1):
                if dx == 0 and dy == 0:
                    continue  # Skip center (original obstacle)
                
                expanded_pos = {
                    'x': obstacle_x + dx,
                    'y': obstacle_y + dy,
                    'z': obstacle_z
                }
                expanded.append(expanded_pos)
        
        return expanded
    
    def _is_position_blocked(self, position: Dict[str, int]) -> bool:
        """Check if position is known to be blocked."""
        pos_tuple = (position['x'], position['y'], position.get('z', 0))
        
        # Check failed obstacles cache
        if pos_tuple in self._failed_obstacles:
            return True
        
        # Check obstacle tracker
        known_obstacles = self.obstacle_tracker.get_known_obstacles()
        for obstacle in known_obstacles:
            if (obstacle['x'] == position['x'] and 
                obstacle['y'] == position['y'] and 
                obstacle.get('z', 0) == position.get('z', 0)):
                return True
        
        return False
    
    def _manhattan_distance(self, pos1: Dict[str, int], pos2: Dict[str, int]) -> int:
        """Calculate Manhattan distance between two positions."""
        return (abs(pos1['x'] - pos2['x']) + 
                abs(pos1['y'] - pos2['y']) + 
                abs(pos1.get('z', 0) - pos2.get('z', 0)))
    
    def clear_obstacle_cache(self) -> None:
        """Clear internal obstacle cache."""
        self._failed_obstacles.clear()
        self.logger.debug("Obstacle cache cleared")
    
    def get_current_path(self) -> List[Dict[str, int]]:
        """Get the currently calculated path."""
        return self._current_path.copy()
    
    def get_path_target(self) -> Optional[Dict[str, int]]:
        """Get the target of the current path."""
        return self._path_target.copy() if self._path_target else None
    
    def update_config(self, config: Dict) -> None:
        """Update strategy configuration."""
        self.config.update(config)
        self.max_path_length = self.config.get('max_path_length', 100)
        self.recalculate_on_obstacle = self.config.get('recalculate_on_obstacle', True)
        self.use_diagonal_movement = self.config.get('use_diagonal_movement', True)
        self.obstacle_avoidance_radius = self.config.get('obstacle_avoidance_radius', 2)
        
        self.logger.debug(f"PathfindingMovementStrategy config updated: {self.config}")
    
    def get_config(self) -> Dict:
        """Get current strategy configuration."""
        return self.config.copy()
    
    def get_statistics(self) -> Dict:
        """Get strategy performance statistics."""
        return {
            'strategy_name': self.get_strategy_name(),
            'current_path_length': len(self._current_path),
            'failed_obstacles_count': len(self._failed_obstacles),
            'has_active_path': bool(self._current_path),
            'path_target': self._path_target
        }