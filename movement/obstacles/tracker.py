"""
Rastreador de obstáculos e padrões de movimento.
"""
import time
from typing import Set, Tuple, Dict
from collections import deque
from utils.unified_logging import get_module_logger


class ObstacleTracker:
    """
    Rastreador de obstáculos e padrões de movimento.
    """
    def __init__(self, logger=None):
        # Usar logger fornecido ou criar novo com sistema unificado
        if logger:
            self.logger = logger  # Compatibilidade com código legado
        else:
            self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.static_obstacles = set()  # Obstáculos que não se movem
        self.dynamic_obstacles = {}    # Obstáculos móveis {pos: timestamp}
        self.failed_positions = deque(maxlen=50)  # Últimas posições que falharam
        self.stuck_counter = 0
        self.last_successful_pos = None
        self.movement_history = deque(maxlen=10)
        self.instant_blocks = set()  # Posições para bloquear instantaneamente
        
    def add_obstacle(self, pos: Tuple[int, int], is_static: bool = False):
        """Adiciona um obstáculo detectado."""
        if is_static:
            self.static_obstacles.add(pos)
            self.logger.debug(f"Obstáculo estático adicionado em {pos}")
        else:
            self.dynamic_obstacles[pos] = time.time()
            self.logger.debug(f"Obstáculo dinâmico detectado em {pos}")
            
    def clean_old_obstacles(self, timeout: float = 5.0):
        """Remove obstáculos dinâmicos antigos com decay gradual."""
        current_time = time.time()
        to_remove = []
        renewed = []
        
        for pos, timestamp in self.dynamic_obstacles.items():
            age = current_time - timestamp
            if age > timeout:
                to_remove.append(pos)
            elif age > timeout * 0.7:  # 70% do timeout
                # Dar uma segunda chance - resetar timestamp parcialmente
                self.dynamic_obstacles[pos] = timestamp + (timeout * 0.3)
                renewed.append(pos)
        
        if to_remove:
            self.logger.debug(f"Removendo {len(to_remove)} obstáculos dinâmicos expirados")
            for pos in to_remove:
                del self.dynamic_obstacles[pos]
        
        if renewed:
            self.logger.debug(f"Renovando {len(renewed)} obstáculos dinâmicos próximos ao vencimento")
            
    def get_all_obstacles(self) -> Set[Tuple[int, int]]:
        """Retorna todos os obstáculos conhecidos."""
        self.clean_old_obstacles()
        return self.static_obstacles | set(self.dynamic_obstacles.keys())
    
    def is_stuck(self, current_pos: Tuple[int, int]) -> bool:
        """Detecta se o bot está travado com análise mais suave."""
        self.movement_history.append(current_pos)
        
        # Verificar se está na mesma posição há muito tempo
        if len(self.movement_history) >= 5:
            if all(pos == self.movement_history[0] for pos in self.movement_history):
                self.logger.warning(f"Bot travado na mesma posição {current_pos}")
                return True
                
        # Verificar se está "dançando" entre 2-3 posições
        if len(self.movement_history) >= 6:
            unique_positions = list(set(self.movement_history))
            if len(unique_positions) <= 2:  # Preso entre 2 posições
                self.logger.warning(f"Bot oscilando entre 2 posições: {unique_positions}")
                return True
            elif len(unique_positions) == 3:  # Possível loop triangular
                # Verificar se está em padrão repetitivo
                pattern_size = 3
                if len(self.movement_history) >= pattern_size * 2:
                    pattern = list(self.movement_history)[-pattern_size:]
                    prev_pattern = list(self.movement_history)[-pattern_size*2:-pattern_size]
                    if pattern == prev_pattern:
                        self.logger.warning(f"Bot em loop triangular: {unique_positions}")
                        return True
                
        return False