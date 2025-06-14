"""
Turbo Movement Strategy
======================

High-speed strategy optimized for maximum performance and minimal delays.
Best for safe, open areas where speed is critical.
"""

import logging
from typing import Dict, List, Optional, Tuple
from ..interfaces import IMovementStrategy
from utils.logging_factory import get_module_logger


class TurboMovementStrategy(IMovementStrategy):
    """
    Strategy optimized for maximum movement speed.
    
    Characteristics:
    - Minimal safety checks
    - Maximum movement speed
    - Aggressive pathfinding
    - Optimized for performance
    - Best for safe, known areas
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize turbo movement strategy.
        
        Args:
            config: Optional configuration parameters
        """
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.config = config or {}
        
        # Configuration defaults - Optimized for speed
        self.enable_diagonal_movement = self.config.get('enable_diagonal_movement', True)
        self.aggressive_pathfinding = self.config.get('aggressive_pathfinding', True)
        self.minimal_safety_checks = self.config.get('minimal_safety_checks', True)
        self.max_step_distance = self.config.get('max_step_distance', 2)  # Allow larger steps
        self.skip_redundant_checks = self.config.get('skip_redundant_checks', True)
        self.optimize_straight_lines = self.config.get('optimize_straight_lines', True)
        self.batch_movement = self.config.get('batch_movement', True)
        
        # Performance optimization settings
        self.path_optimization_enabled = self.config.get('path_optimization_enabled', True)
        self.straight_line_threshold = self.config.get('straight_line_threshold', 5)
        self.batch_size = self.config.get('batch_size', 3)  # Steps to batch together
        
        # Internal state for optimization
        self._last_direction = None
        self._straight_line_count = 0
        self._cached_calculations = {}
        
        self.logger.debug(f"TurboMovementStrategy initialized with config: {self.config}")
    
    def calculate_path(self, start: Dict[str, int], target: Dict[str, int]) -> List[Dict[str, int]]:
        """
        Calculate optimized high-speed path.
        
        Args:
            start: Starting position {'x': int, 'y': int, 'z': int}
            target: Target position {'x': int, 'y': int, 'z': int}
            
        Returns:
            Optimized path for maximum speed
        """
        try:
            self.logger.debug(f"Calculating turbo path from {start} to {target}")
            
            # Check cache first for performance
            cache_key = (tuple(start.items()), tuple(target.items()))
            if cache_key in self._cached_calculations:
                self.logger.debug("Using cached path calculation")
                return self._cached_calculations[cache_key].copy()
            
            # Fast path calculation
            if self.optimize_straight_lines and self._is_straight_line_path(start, target):
                path = self._calculate_straight_line_path(start, target)
            else:
                path = self._calculate_optimized_path(start, target)
            
            # Apply optimizations
            if self.path_optimization_enabled:
                path = self._optimize_path(path)
            
            # Cache result for future use
            if len(path) < 50:  # Only cache reasonable-sized paths
                self._cached_calculations[cache_key] = path.copy()
            
            self.logger.info(f"Turbo path calculated: {len(path)} optimized steps")
            return path
            
        except Exception as e:
            self.logger.error(f"Error calculating turbo path: {e}")
            return self._fallback_direct_path(start, target)
    
    def handle_obstacle(self, current: Dict[str, int], blocked: Dict[str, int], 
                       target: Dict[str, int]) -> List[Dict[str, int]]:
        """
        Handle obstacle with high-speed alternative routing.
        
        Args:
            current: Current position
            blocked: Position that is blocked
            target: Final target position
            
        Returns:
            Fast alternative path
        """
        try:
            self.logger.debug(f"Turbo obstacle handling at {blocked}")
            
            # Fast obstacle avoidance - try immediate alternatives
            quick_alternatives = self._find_quick_alternatives(current, blocked, target)
            
            if quick_alternatives:
                # Choose the fastest alternative (shortest path)
                best_alternative = min(quick_alternatives, 
                                     key=lambda alt: self._estimate_path_length(alt, target))
                
                # Create fast path through alternative
                alternative_path = [best_alternative]
                remaining_path = self.calculate_path(best_alternative, target)
                alternative_path.extend(remaining_path)
                
                self.logger.debug(f"Fast alternative found via {best_alternative}: {len(alternative_path)} steps")
                return alternative_path
            
            # If quick alternatives fail, use aggressive pathfinding
            if self.aggressive_pathfinding:
                aggressive_path = self._aggressive_obstacle_bypass(current, blocked, target)
                if aggressive_path:
                    self.logger.debug(f"Aggressive bypass path: {len(aggressive_path)} steps")
                    return aggressive_path
            
            # Last resort: direct alternative calculation
            return self._direct_obstacle_alternative(current, blocked, target)
            
        except Exception as e:
            self.logger.error(f"Error in turbo obstacle handling: {e}")
            return []
    
    def get_strategy_name(self) -> str:
        """Return strategy name."""
        return "turbo_movement"
    
    def _is_straight_line_path(self, start: Dict[str, int], target: Dict[str, int]) -> bool:
        """Check if path is essentially a straight line."""
        dx = abs(target['x'] - start['x'])
        dy = abs(target['y'] - start['y'])
        
        # Consider it a straight line if one dimension is much larger than the other
        if dx == 0 or dy == 0:
            return True  # Perfect straight line
        
        # Check if it's close to diagonal
        ratio = max(dx, dy) / min(dx, dy) if min(dx, dy) > 0 else float('inf')
        return ratio <= 1.5  # Close to diagonal
    
    def _calculate_straight_line_path(self, start: Dict[str, int], target: Dict[str, int]) -> List[Dict[str, int]]:
        """Calculate optimized straight-line path."""
        path = []
        current = start.copy()
        
        while current['x'] != target['x'] or current['y'] != target['y']:
            # Calculate optimal step size
            dx = target['x'] - current['x']
            dy = target['y'] - current['y']
            
            # Use maximum step size for speed
            step_x = 0 if dx == 0 else (min(self.max_step_distance, abs(dx)) * (1 if dx > 0 else -1))
            step_y = 0 if dy == 0 else (min(self.max_step_distance, abs(dy)) * (1 if dy > 0 else -1))
            
            # Ensure diagonal movement if enabled
            if self.enable_diagonal_movement and step_x != 0 and step_y != 0:
                # Keep both components
                pass
            elif not self.enable_diagonal_movement and step_x != 0 and step_y != 0:
                # Choose the axis with larger distance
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
        
        return path
    
    def _calculate_optimized_path(self, start: Dict[str, int], target: Dict[str, int]) -> List[Dict[str, int]]:
        """Calculate path with speed optimizations."""
        path = []
        current = start.copy()
        
        while current['x'] != target['x'] or current['y'] != target['y']:
            # Calculate direction
            dx = target['x'] - current['x']
            dy = target['y'] - current['y']
            
            # Determine step size based on distance
            if abs(dx) + abs(dy) > 10:
                # Long distance - use larger steps
                step_size = min(self.max_step_distance, 2)
            else:
                # Short distance - use normal steps
                step_size = 1
            
            step_x = 0 if dx == 0 else (step_size * (1 if dx > 0 else -1))
            step_y = 0 if dy == 0 else (step_size * (1 if dy > 0 else -1))
            
            # Apply diagonal movement rules
            if not self.enable_diagonal_movement and step_x != 0 and step_y != 0:
                # Prioritize the axis with larger distance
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
            if len(path) > 200:
                self.logger.warning("Optimized path calculation exceeded limit")
                break
        
        return path
    
    def _optimize_path(self, path: List[Dict[str, int]]) -> List[Dict[str, int]]:
        """Apply post-calculation optimizations to path."""
        if not path or len(path) < 3:
            return path
        
        optimized = []
        i = 0
        
        while i < len(path):
            current_pos = path[i]
            
            # Look ahead for optimization opportunities
            if self.batch_movement and i + self.batch_size < len(path):
                # Try to batch consecutive steps
                batch_end = min(i + self.batch_size, len(path))
                if self._can_batch_steps(path[i:batch_end]):
                    # Add only the final position of the batch
                    optimized.append(path[batch_end - 1])
                    i = batch_end
                    continue
            
            # Check for redundant intermediate steps
            if i + 2 < len(path) and self._is_redundant_step(path[i], path[i+1], path[i+2]):
                # Skip intermediate step
                i += 1
                continue
            
            optimized.append(current_pos)
            i += 1
        
        return optimized
    
    def _find_quick_alternatives(self, current: Dict[str, int], blocked: Dict[str, int], 
                               target: Dict[str, int]) -> List[Dict[str, int]]:
        """Find immediate alternative positions for fast obstacle avoidance."""
        alternatives = []
        current_z = current.get('z', 0)
        
        # Generate immediate alternatives around current position
        quick_directions = [
            (1, 0), (-1, 0), (0, 1), (0, -1),  # Cardinals
            (1, 1), (1, -1), (-1, 1), (-1, -1)  # Diagonals
        ]
        
        for dx, dy in quick_directions:
            alt_pos = {
                'x': current['x'] + dx,
                'y': current['y'] + dy,
                'z': current_z
            }
            
            # Skip if this is the blocked position
            if (alt_pos['x'] == blocked['x'] and 
                alt_pos['y'] == blocked['y'] and 
                alt_pos['z'] == blocked.get('z', 0)):
                continue
            
            # Quick validation (minimal checks for speed)
            if self.minimal_safety_checks or self._quick_position_check(alt_pos):
                alternatives.append(alt_pos)
        
        # Sort by estimated path length to target
        alternatives.sort(key=lambda pos: self._estimate_path_length(pos, target))
        
        return alternatives[:3]  # Return top 3 for speed
    
    def _aggressive_obstacle_bypass(self, current: Dict[str, int], blocked: Dict[str, int], 
                                  target: Dict[str, int]) -> List[Dict[str, int]]:
        """Aggressive obstacle bypass for maximum speed."""
        # Try to go around obstacle with larger steps
        bypass_directions = [
            (2, 0), (-2, 0), (0, 2), (0, -2),  # Extended cardinals
            (2, 2), (2, -2), (-2, 2), (-2, -2),  # Extended diagonals
            (1, 2), (2, 1), (-1, 2), (-2, 1)   # Knight moves
        ]
        
        current_z = current.get('z', 0)
        
        for dx, dy in bypass_directions:
            bypass_pos = {
                'x': current['x'] + dx,
                'y': current['y'] + dy,
                'z': current_z
            }
            
            # Quick check if this bypass makes sense
            bypass_distance = self._estimate_path_length(bypass_pos, target)
            current_distance = self._estimate_path_length(current, target)
            
            if bypass_distance <= current_distance + 3:  # Allow small detour
                # Create path through bypass
                bypass_path = [bypass_pos]
                remaining = self.calculate_path(bypass_pos, target)
                bypass_path.extend(remaining)
                return bypass_path
        
        return []
    
    def _direct_obstacle_alternative(self, current: Dict[str, int], blocked: Dict[str, int], 
                                   target: Dict[str, int]) -> List[Dict[str, int]]:
        """Direct alternative calculation as fallback."""
        # Simple fallback - try to go around blocked position
        alternatives = []
        
        # Try positions adjacent to blocked position
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                
                alt_pos = {
                    'x': blocked['x'] + dx,
                    'y': blocked['y'] + dy,
                    'z': current.get('z', 0)
                }
                
                alternatives.append(alt_pos)
        
        if alternatives:
            # Choose closest to target
            best_alt = min(alternatives, key=lambda pos: self._estimate_path_length(pos, target))
            
            path = [best_alt]
            remaining = self._fallback_direct_path(best_alt, target)
            path.extend(remaining)
            return path
        
        return []
    
    def _fallback_direct_path(self, start: Dict[str, int], target: Dict[str, int]) -> List[Dict[str, int]]:
        """Simple direct path fallback."""
        path = []
        current = start.copy()
        
        while current['x'] != target['x'] or current['y'] != target['y']:
            dx = target['x'] - current['x']
            dy = target['y'] - current['y']
            
            step_x = 0 if dx == 0 else (1 if dx > 0 else -1)
            step_y = 0 if dy == 0 else (1 if dy > 0 else -1)
            
            next_pos = {
                'x': current['x'] + step_x,
                'y': current['y'] + step_y,
                'z': current.get('z', 0)
            }
            
            path.append(next_pos)
            current = next_pos
            
            if len(path) > 100:  # Safety limit
                break
        
        return path
    
    def _estimate_path_length(self, start: Dict[str, int], target: Dict[str, int]) -> int:
        """Fast estimation of path length."""
        dx = abs(target['x'] - start['x'])
        dy = abs(target['y'] - start['y'])
        
        if self.enable_diagonal_movement:
            # Diagonal movement - use Chebyshev distance
            return max(dx, dy)
        else:
            # No diagonal - use Manhattan distance
            return dx + dy
    
    def _can_batch_steps(self, steps: List[Dict[str, int]]) -> bool:
        """Check if steps can be batched together."""
        if len(steps) < 2:
            return False
        
        # Check if all steps are in the same direction
        first_dx = steps[1]['x'] - steps[0]['x']
        first_dy = steps[1]['y'] - steps[0]['y']
        
        for i in range(2, len(steps)):
            dx = steps[i]['x'] - steps[i-1]['x']
            dy = steps[i]['y'] - steps[i-1]['y']
            
            if dx != first_dx or dy != first_dy:
                return False
        
        return True
    
    def _is_redundant_step(self, pos1: Dict[str, int], pos2: Dict[str, int], pos3: Dict[str, int]) -> bool:
        """Check if middle step is redundant."""
        # If pos1 -> pos3 is a straight line and pos2 is on that line, it's redundant
        dx1 = pos2['x'] - pos1['x']
        dy1 = pos2['y'] - pos1['y']
        dx2 = pos3['x'] - pos2['x']
        dy2 = pos3['y'] - pos2['y']
        
        # Same direction means redundant
        return dx1 == dx2 and dy1 == dy2
    
    def _quick_position_check(self, position: Dict[str, int]) -> bool:
        """Minimal position validation for speed."""
        # In turbo mode, we skip most checks for speed
        # Only basic sanity checks
        return True
    
    def clear_cache(self) -> None:
        """Clear optimization caches."""
        self._cached_calculations.clear()
        self._last_direction = None
        self._straight_line_count = 0
        self.logger.debug("Turbo strategy caches cleared")
    
    def get_performance_statistics(self) -> Dict:
        """Get performance-related statistics."""
        return {
            'strategy_name': self.get_strategy_name(),
            'cached_calculations': len(self._cached_calculations),
            'diagonal_movement_enabled': self.enable_diagonal_movement,
            'aggressive_pathfinding': self.aggressive_pathfinding,
            'max_step_distance': self.max_step_distance,
            'batch_size': self.batch_size
        }
    
    def update_config(self, config: Dict) -> None:
        """Update strategy configuration."""
        self.config.update(config)
        self.enable_diagonal_movement = self.config.get('enable_diagonal_movement', True)
        self.aggressive_pathfinding = self.config.get('aggressive_pathfinding', True)
        self.minimal_safety_checks = self.config.get('minimal_safety_checks', True)
        self.max_step_distance = self.config.get('max_step_distance', 2)
        self.skip_redundant_checks = self.config.get('skip_redundant_checks', True)
        self.optimize_straight_lines = self.config.get('optimize_straight_lines', True)
        self.batch_movement = self.config.get('batch_movement', True)
        self.path_optimization_enabled = self.config.get('path_optimization_enabled', True)
        self.straight_line_threshold = self.config.get('straight_line_threshold', 5)
        self.batch_size = self.config.get('batch_size', 3)
        
        self.logger.debug(f"TurboMovementStrategy config updated: {self.config}")
    
    def get_config(self) -> Dict:
        """Get current strategy configuration."""
        return self.config.copy()