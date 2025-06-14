"""
Direct Movement Strategy
=======================

Simple strategy that moves directly towards the target without pathfinding.
Best for simple, unobstructed movements.
"""

import math
import logging
from typing import Dict, List, Optional
from ..interfaces import IMovementStrategy
from utils.logging_factory import get_module_logger


class DirectMovementStrategy(IMovementStrategy):
    """
    Strategy that calculates direct line movement to target.
    
    Characteristics:
    - Fast calculation
    - Direct path to target
    - Simple obstacle avoidance
    - Best for open areas
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize direct movement strategy.
        
        Args:
            config: Optional configuration parameters
        """
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.config = config or {}
        
        # Configuration defaults
        self.max_step_distance = self.config.get('max_step_distance', 1)
        self.diagonal_movement = self.config.get('diagonal_movement', True)
        self.obstacle_avoidance_attempts = self.config.get('obstacle_avoidance_attempts', 3)
        
        self.logger.debug(f"DirectMovementStrategy initialized with config: {self.config}")
    
    def calculate_path(self, start: Dict[str, int], target: Dict[str, int]) -> List[Dict[str, int]]:
        """
        Calculate direct path from start to target.
        
        Args:
            start: Starting position {'x': int, 'y': int, 'z': int}
            target: Target position {'x': int, 'y': int, 'z': int}
            
        Returns:
            List of positions representing direct path
        """
        try:
            path = []
            current = start.copy()
            
            # Calculate total distance
            dx = target['x'] - start['x']
            dy = target['y'] - start['y']
            dz = target.get('z', 0) - start.get('z', 0)
            
            # Handle Z-level change first if needed
            if dz != 0:
                z_steps = self._calculate_z_movement(current, target)
                path.extend(z_steps)
                current = z_steps[-1] if z_steps else current
            
            # Calculate horizontal movement
            while current['x'] != target['x'] or current['y'] != target['y']:
                next_pos = self._calculate_next_direct_step(current, target)
                
                if next_pos:
                    path.append(next_pos)
                    current = next_pos
                else:
                    # If we can't calculate next step, stop
                    self.logger.warning(f"Cannot calculate next step from {current} to {target}")
                    break
            
            self.logger.debug(f"Direct path calculated: {len(path)} steps from {start} to {target}")
            return path
            
        except Exception as e:
            self.logger.error(f"Error calculating direct path: {e}")
            return []
    
    def handle_obstacle(self, current: Dict[str, int], blocked: Dict[str, int], 
                       target: Dict[str, int]) -> List[Dict[str, int]]:
        """
        Handle obstacle by finding simple alternative path.
        
        Args:
            current: Current position
            blocked: Position that is blocked
            target: Final target position
            
        Returns:
            Alternative path around obstacle
        """
        try:
            self.logger.debug(f"Handling obstacle at {blocked}, current: {current}, target: {target}")
            
            # Try different directions around obstacle
            alternatives = self._generate_obstacle_alternatives(current, blocked, target)
            
            # Test each alternative
            for attempt, alternative_pos in enumerate(alternatives):
                if attempt >= self.obstacle_avoidance_attempts:
                    break
                
                # Check if this alternative makes sense
                if self._is_valid_alternative(current, alternative_pos, target):
                    # Create path through alternative
                    alternative_path = []
                    alternative_path.append(alternative_pos)
                    
                    # Continue from alternative to target
                    remaining_path = self.calculate_path(alternative_pos, target)
                    alternative_path.extend(remaining_path)
                    
                    self.logger.debug(f"Found alternative path via {alternative_pos}: {len(alternative_path)} steps")
                    return alternative_path
            
            # If no alternative found, try to step back and recalculate
            self.logger.warning(f"No alternative found for obstacle at {blocked}")
            return []
            
        except Exception as e:
            self.logger.error(f"Error handling obstacle: {e}")
            return []
    
    def get_strategy_name(self) -> str:
        """Return strategy name."""
        return "direct_movement"
    
    def _calculate_next_direct_step(self, current: Dict[str, int], target: Dict[str, int]) -> Optional[Dict[str, int]]:
        """Calculate the next step in direct movement."""
        try:
            dx = target['x'] - current['x']
            dy = target['y'] - current['y']
            
            # Calculate step direction
            step_x = 0
            step_y = 0
            
            if dx != 0:
                step_x = 1 if dx > 0 else -1
            
            if dy != 0:
                step_y = 1 if dy > 0 else -1
            
            # If diagonal movement is disabled, move in axis with larger distance
            if not self.diagonal_movement and step_x != 0 and step_y != 0:
                if abs(dx) > abs(dy):
                    step_y = 0
                else:
                    step_x = 0
            
            next_pos = {
                'x': current['x'] + step_x,
                'y': current['y'] + step_y,
                'z': current.get('z', 0)
            }
            
            return next_pos
            
        except Exception as e:
            self.logger.error(f"Error calculating next direct step: {e}")
            return None
    
    def _calculate_z_movement(self, current: Dict[str, int], target: Dict[str, int]) -> List[Dict[str, int]]:
        """Calculate Z-level movement steps."""
        z_steps = []
        current_z = current.get('z', 0)
        target_z = target.get('z', 0)
        
        if current_z == target_z:
            return z_steps
        
        # Move one Z-level at a time
        z_direction = 1 if target_z > current_z else -1
        
        while current_z != target_z:
            current_z += z_direction
            z_step = {
                'x': current['x'],
                'y': current['y'],
                'z': current_z
            }
            z_steps.append(z_step)
        
        return z_steps
    
    def _generate_obstacle_alternatives(self, current: Dict[str, int], blocked: Dict[str, int], 
                                      target: Dict[str, int]) -> List[Dict[str, int]]:
        """Generate alternative positions around obstacle."""
        alternatives = []
        
        # Generate positions around the blocked tile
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
            
            # Skip if this is the current position
            if (alt_pos['x'] == current['x'] and 
                alt_pos['y'] == current['y'] and 
                alt_pos['z'] == current_z):
                continue
            
            alternatives.append(alt_pos)
        
        # Sort alternatives by distance to target
        def distance_to_target(pos):
            return math.sqrt((pos['x'] - target['x'])**2 + (pos['y'] - target['y'])**2)
        
        alternatives.sort(key=distance_to_target)
        
        return alternatives
    
    def _is_valid_alternative(self, current: Dict[str, int], alternative: Dict[str, int], 
                            target: Dict[str, int]) -> bool:
        """Check if alternative position is valid."""
        try:
            # Check if alternative is adjacent to current position
            dx = abs(alternative['x'] - current['x'])
            dy = abs(alternative['y'] - current['y'])
            
            if dx > 1 or dy > 1:
                return False
            
            # Check if alternative moves closer to target
            current_dist = math.sqrt((current['x'] - target['x'])**2 + (current['y'] - target['y'])**2)
            alt_dist = math.sqrt((alternative['x'] - target['x'])**2 + (alternative['y'] - target['y'])**2)
            
            # Alternative should not move significantly further from target
            return alt_dist <= current_dist + 1.5
            
        except Exception as e:
            self.logger.error(f"Error validating alternative: {e}")
            return False
    
    def update_config(self, config: Dict) -> None:
        """Update strategy configuration."""
        self.config.update(config)
        self.max_step_distance = self.config.get('max_step_distance', 1)
        self.diagonal_movement = self.config.get('diagonal_movement', True)
        self.obstacle_avoidance_attempts = self.config.get('obstacle_avoidance_attempts', 3)
        
        self.logger.debug(f"DirectMovementStrategy config updated: {self.config}")
    
    def get_config(self) -> Dict:
        """Get current strategy configuration."""
        return self.config.copy()