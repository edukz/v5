"""
Cautious Movement Strategy
=========================

Conservative strategy with enhanced safety checks and slow movement.
Best for dangerous areas or when stability is more important than speed.
"""

import time
import logging
from typing import Dict, List, Optional, Set
from ..interfaces import IMovementStrategy, IObstacleTracker
from utils.logging_factory import get_module_logger


class CautiousMovementStrategy(IMovementStrategy):
    """
    Strategy that prioritizes safety over speed.
    
    Characteristics:
    - Enhanced safety checks
    - Slower movement with pauses
    - Conservative obstacle avoidance
    - Multiple validation steps
    - Best for dangerous areas
    """
    
    def __init__(self, obstacle_tracker: Optional[IObstacleTracker] = None, 
                 config: Optional[Dict] = None):
        """
        Initialize cautious movement strategy.
        
        Args:
            obstacle_tracker: Optional obstacle tracking system
            config: Optional configuration parameters
        """
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.obstacle_tracker = obstacle_tracker
        self.config = config or {}
        
        # Configuration defaults - Conservative values
        self.step_delay = self.config.get('step_delay', 0.5)  # Delay between steps
        self.validation_checks = self.config.get('validation_checks', 3)  # Steps to validate
        self.safety_margin = self.config.get('safety_margin', 2)  # Distance from obstacles
        self.max_retries = self.config.get('max_retries', 3)  # Retry attempts per step
        self.diagonal_movement = self.config.get('diagonal_movement', False)  # Disabled by default
        self.pre_move_validation = self.config.get('pre_move_validation', True)
        self.post_move_validation = self.config.get('post_move_validation', True)
        
        # Internal state
        self._validated_positions = set()  # Known safe positions
        self._danger_zones = set()  # Known dangerous areas
        self._step_history = []  # Movement history for analysis
        
        self.logger.debug(f"CautiousMovementStrategy initialized with config: {self.config}")
    
    def calculate_path(self, start: Dict[str, int], target: Dict[str, int]) -> List[Dict[str, int]]:
        """
        Calculate conservative path with safety checks.
        
        Args:
            start: Starting position {'x': int, 'y': int, 'z': int}
            target: Target position {'x': int, 'y': int, 'z': int}
            
        Returns:
            List of validated safe positions
        """
        try:
            self.logger.debug(f"Calculating cautious path from {start} to {target}")
            
            path = []
            current = start.copy()
            steps_calculated = 0
            max_steps = 200  # Safety limit
            
            # Validate starting position
            if not self._validate_position_safety(current):
                self.logger.warning(f"Starting position {current} may not be safe")
            
            while (current['x'] != target['x'] or current['y'] != target['y']) and steps_calculated < max_steps:
                # Calculate next safe step
                next_pos = self._calculate_next_safe_step(current, target)
                
                if next_pos:
                    # Validate the step before adding to path
                    if self._validate_step_safety(current, next_pos):
                        path.append(next_pos)
                        current = next_pos
                        steps_calculated += 1
                        
                        # Add delay for safety (simulated)
                        if self.step_delay > 0:
                            time.sleep(min(self.step_delay, 0.1))  # Limit actual delay for testing
                    else:
                        self.logger.warning(f"Step {current} -> {next_pos} failed safety validation")
                        break
                else:
                    self.logger.warning(f"Cannot calculate safe next step from {current}")
                    break
            
            if steps_calculated >= max_steps:
                self.logger.warning(f"Cautious path calculation exceeded max steps ({max_steps})")
            
            self.logger.info(f"Cautious path calculated: {len(path)} validated steps")
            return path
            
        except Exception as e:
            self.logger.error(f"Error calculating cautious path: {e}")
            return []
    
    def handle_obstacle(self, current: Dict[str, int], blocked: Dict[str, int], 
                       target: Dict[str, int]) -> List[Dict[str, int]]:
        """
        Handle obstacle with maximum caution and multiple safety checks.
        
        Args:
            current: Current position
            blocked: Position that is blocked
            target: Final target position
            
        Returns:
            Ultra-safe alternative path
        """
        try:
            self.logger.info(f"Cautious obstacle handling at {blocked}")
            
            # Mark obstacle and surrounding area as dangerous
            self._mark_danger_zone(blocked)
            
            # Find safe alternative with large safety margin
            safe_alternatives = self._find_safe_alternatives(current, blocked, target)
            
            if not safe_alternatives:
                self.logger.warning("No safe alternatives found for obstacle")
                return []
            
            # Try each alternative with multiple validation steps
            for alternative in safe_alternatives:
                try:
                    # Validate alternative thoroughly
                    if self._comprehensive_safety_check(alternative):
                        # Create path through validated alternative
                        alternative_path = [alternative]
                        
                        # Continue cautiously from alternative to target
                        remaining_path = self.calculate_path(alternative, target)
                        alternative_path.extend(remaining_path)
                        
                        self.logger.info(f"Safe alternative path found via {alternative}: {len(alternative_path)} steps")
                        return alternative_path
                    
                except Exception as e:
                    self.logger.debug(f"Alternative {alternative} validation failed: {e}")
                    continue
            
            # If no safe alternative found, recommend stopping
            self.logger.warning("No safe path around obstacle found - recommending stop")
            return []
            
        except Exception as e:
            self.logger.error(f"Error in cautious obstacle handling: {e}")
            return []
    
    def get_strategy_name(self) -> str:
        """Return strategy name."""
        return "cautious_movement"
    
    def _calculate_next_safe_step(self, current: Dict[str, int], target: Dict[str, int]) -> Optional[Dict[str, int]]:
        """Calculate next step with safety prioritized over efficiency."""
        try:
            # Calculate direction to target
            dx = target['x'] - current['x']
            dy = target['y'] - current['y']
            
            # Possible moves (prioritize non-diagonal for safety)
            possible_moves = []
            
            # Cardinal directions first (safer)
            if dx != 0:
                step_x = 1 if dx > 0 else -1
                cardinal_move = {
                    'x': current['x'] + step_x,
                    'y': current['y'],
                    'z': current.get('z', 0)
                }
                possible_moves.append(cardinal_move)
            
            if dy != 0:
                step_y = 1 if dy > 0 else -1
                cardinal_move = {
                    'x': current['x'],
                    'y': current['y'] + step_y,
                    'z': current.get('z', 0)
                }
                possible_moves.append(cardinal_move)
            
            # Diagonal moves (if enabled and necessary)
            if self.diagonal_movement and dx != 0 and dy != 0:
                step_x = 1 if dx > 0 else -1
                step_y = 1 if dy > 0 else -1
                diagonal_move = {
                    'x': current['x'] + step_x,
                    'y': current['y'] + step_y,
                    'z': current.get('z', 0)
                }
                possible_moves.append(diagonal_move)
            
            # Evaluate each possible move for safety
            for move in possible_moves:
                if self._is_move_safe(current, move):
                    return move
            
            # If no safe move found, try to find any valid adjacent position
            return self._find_any_safe_adjacent(current, target)
            
        except Exception as e:
            self.logger.error(f"Error calculating next safe step: {e}")
            return None
    
    def _validate_position_safety(self, position: Dict[str, int]) -> bool:
        """Validate if a position is safe."""
        try:
            pos_tuple = (position['x'], position['y'], position.get('z', 0))
            
            # Check if position is in known danger zones
            if pos_tuple in self._danger_zones:
                return False
            
            # Check if position is near known obstacles
            if self.obstacle_tracker:
                obstacles = self.obstacle_tracker.get_known_obstacles()
                for obstacle in obstacles:
                    distance = self._calculate_distance(position, obstacle)
                    if distance < self.safety_margin:
                        return False
            
            # Check if position was previously validated as safe
            if pos_tuple in self._validated_positions:
                return True
            
            # Additional safety checks could be added here
            # For now, consider position safe if no issues found
            self._validated_positions.add(pos_tuple)
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating position safety: {e}")
            return False
    
    def _validate_step_safety(self, from_pos: Dict[str, int], to_pos: Dict[str, int]) -> bool:
        """Validate if a step is safe to execute."""
        try:
            # Pre-move validation
            if self.pre_move_validation:
                if not self._validate_position_safety(to_pos):
                    return False
            
            # Check step distance (should be exactly 1 step)
            distance = self._calculate_distance(from_pos, to_pos)
            if distance > 1.5:  # Allow some tolerance for diagonal
                self.logger.warning(f"Step distance too large: {distance}")
                return False
            
            # Additional step-specific safety checks
            if not self._check_step_environment(from_pos, to_pos):
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating step safety: {e}")
            return False
    
    def _is_move_safe(self, current: Dict[str, int], move: Dict[str, int]) -> bool:
        """Check if a move is safe."""
        # Combine position and step validation
        return (self._validate_position_safety(move) and 
                self._validate_step_safety(current, move))
    
    def _mark_danger_zone(self, center: Dict[str, int]) -> None:
        """Mark area around obstacle as dangerous."""
        center_x, center_y = center['x'], center['y']
        center_z = center.get('z', 0)
        
        # Mark area around obstacle as dangerous
        for dx in range(-self.safety_margin, self.safety_margin + 1):
            for dy in range(-self.safety_margin, self.safety_margin + 1):
                danger_pos = (center_x + dx, center_y + dy, center_z)
                self._danger_zones.add(danger_pos)
    
    def _find_safe_alternatives(self, current: Dict[str, int], blocked: Dict[str, int], 
                              target: Dict[str, int]) -> List[Dict[str, int]]:
        """Find safe alternative positions around obstacle."""
        alternatives = []
        current_z = current.get('z', 0)
        
        # Generate positions in expanding radius around current position
        for radius in range(1, self.safety_margin + 2):
            for dx in range(-radius, radius + 1):
                for dy in range(-radius, radius + 1):
                    if abs(dx) + abs(dy) != radius:  # Only positions on the radius edge
                        continue
                    
                    alt_pos = {
                        'x': current['x'] + dx,
                        'y': current['y'] + dy,
                        'z': current_z
                    }
                    
                    # Validate alternative
                    if self._comprehensive_safety_check(alt_pos):
                        alternatives.append(alt_pos)
        
        # Sort by distance to target
        def distance_to_target(pos):
            return self._calculate_distance(pos, target)
        
        alternatives.sort(key=distance_to_target)
        return alternatives
    
    def _comprehensive_safety_check(self, position: Dict[str, int]) -> bool:
        """Comprehensive safety validation."""
        try:
            # Basic position safety
            if not self._validate_position_safety(position):
                return False
            
            # Check if position is too close to danger zones
            pos_tuple = (position['x'], position['y'], position.get('z', 0))
            for danger_pos in self._danger_zones:
                distance = ((position['x'] - danger_pos[0])**2 + 
                           (position['y'] - danger_pos[1])**2)**0.5
                if distance < self.safety_margin:
                    return False
            
            # Additional environment checks
            return self._check_environment_safety(position)
            
        except Exception as e:
            self.logger.error(f"Error in comprehensive safety check: {e}")
            return False
    
    def _check_step_environment(self, from_pos: Dict[str, int], to_pos: Dict[str, int]) -> bool:
        """Check environment-specific safety for a step."""
        # Placeholder for environment-specific checks
        # Could include checks for water, lava, PvP zones, etc.
        return True
    
    def _check_environment_safety(self, position: Dict[str, int]) -> bool:
        """Check general environment safety."""
        # Placeholder for environment-specific safety checks
        # Could include terrain analysis, area danger levels, etc.
        return True
    
    def _find_any_safe_adjacent(self, current: Dict[str, int], target: Dict[str, int]) -> Optional[Dict[str, int]]:
        """Find any safe adjacent position as last resort."""
        directions = [
            (0, 1), (0, -1), (1, 0), (-1, 0),  # Cardinals first
            (1, 1), (1, -1), (-1, 1), (-1, -1)  # Diagonals
        ]
        
        for dx, dy in directions:
            adjacent = {
                'x': current['x'] + dx,
                'y': current['y'] + dy,
                'z': current.get('z', 0)
            }
            
            if self._validate_position_safety(adjacent):
                return adjacent
        
        return None
    
    def _calculate_distance(self, pos1: Dict[str, int], pos2: Dict[str, int]) -> float:
        """Calculate Euclidean distance between positions."""
        dx = pos1['x'] - pos2['x']
        dy = pos1['y'] - pos2['y']
        dz = pos1.get('z', 0) - pos2.get('z', 0)
        return (dx*dx + dy*dy + dz*dz)**0.5
    
    def clear_safety_cache(self) -> None:
        """Clear internal safety caches."""
        self._validated_positions.clear()
        self._danger_zones.clear()
        self._step_history.clear()
        self.logger.debug("Safety caches cleared")
    
    def get_safety_statistics(self) -> Dict:
        """Get safety-related statistics."""
        return {
            'strategy_name': self.get_strategy_name(),
            'validated_positions': len(self._validated_positions),
            'danger_zones': len(self._danger_zones),
            'step_history_length': len(self._step_history),
            'safety_margin': self.safety_margin,
            'step_delay': self.step_delay
        }
    
    def update_config(self, config: Dict) -> None:
        """Update strategy configuration."""
        self.config.update(config)
        self.step_delay = self.config.get('step_delay', 0.5)
        self.validation_checks = self.config.get('validation_checks', 3)
        self.safety_margin = self.config.get('safety_margin', 2)
        self.max_retries = self.config.get('max_retries', 3)
        self.diagonal_movement = self.config.get('diagonal_movement', False)
        self.pre_move_validation = self.config.get('pre_move_validation', True)
        self.post_move_validation = self.config.get('post_move_validation', True)
        
        self.logger.debug(f"CautiousMovementStrategy config updated: {self.config}")
    
    def get_config(self) -> Dict:
        """Get current strategy configuration."""
        return self.config.copy()