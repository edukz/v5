"""
Sistema de cálculo de direções e navegação.
"""
from typing import Dict, List, Tuple, Set, Optional
from utils.unified_logging import get_module_logger


class DirectionPriority:
    """
    Sistema para calcular melhores direções baseado no destino,
    PRIORIZANDO DIAGONAIS que mantêm o sentido do movimento original.
    """
    
    logger = get_module_logger(__name__, "DirectionPriority")
    
    @staticmethod
    def get_priority_directions(current: Tuple[int, int], target: Tuple[int, int], 
                               blocked: Set[Tuple[int, int]] = None) -> List[Tuple[int, int]]:
        """
        Retorna lista ordenada de direções, PRIORIZANDO DIAGONAIS
        que mantêm o sentido do movimento original.
        
        Args:
            current: (x, y) posição atual
            target: (x, y) posição alvo
            blocked: conjunto de posições bloqueadas
            
        Returns:
            [(dx, dy), ...] ordenado por prioridade
        """
        if blocked is None:
            blocked = set()
        
        DirectionPriority.logger.debug(f"Calculando direções prioritárias de {current} para {target}, "
                                     f"{len(blocked)} obstáculos bloqueados")
            
        # Calcular direção geral para o target
        dx = 1 if target[0] > current[0] else -1 if target[0] < current[0] else 0
        dy = 1 if target[1] > current[1] else -1 if target[1] < current[1] else 0
        
        # Lista de todas as direções possíveis
        all_directions = [
            (0, -1),   # Norte
            (1, -1),   # Nordeste
            (1, 0),    # Leste
            (1, 1),    # Sudeste
            (0, 1),    # Sul
            (-1, 1),   # Sudoeste
            (-1, 0),   # Oeste
            (-1, -1)   # Noroeste
        ]
        
        # Classificar direções por prioridade
        priority_dirs = []
        
        # PRIORIDADE 1: Diagonal exata na direção do alvo
        if dx != 0 and dy != 0:
            ideal_diagonal = (dx, dy)
            if ideal_diagonal in all_directions:
                next_pos = (current[0] + dx, current[1] + dy)
                if next_pos not in blocked:
                    priority_dirs.append(ideal_diagonal)
        
        # PRIORIDADE 2: Movimentos que mantêm pelo menos uma componente
        for d in all_directions:
            if d not in priority_dirs:
                # Verifica se mantém pelo menos uma direção desejada
                if (dx != 0 and d[0] == dx) or (dy != 0 and d[1] == dy):
                    next_pos = (current[0] + d[0], current[1] + d[1])
                    if next_pos not in blocked:
                        priority_dirs.append(d)
        
        # PRIORIDADE 3: Outros movimentos (quando não há escolha melhor)
        for d in all_directions:
            if d not in priority_dirs:
                next_pos = (current[0] + d[0], current[1] + d[1])
                if next_pos not in blocked:
                    priority_dirs.append(d)
        
        DirectionPriority.logger.debug(f"Direções prioritárias calculadas: {len(priority_dirs)} opções disponíveis")
        return priority_dirs


def get_direction(cur: Dict[str, int], nxt: Dict[str, int]) -> List[str]:
    """
    Determina teclas de direção para mover de uma posição para outra.
    
    Args:
        cur: Posição atual {x, y}
        nxt: Próxima posição {x, y}
        
    Returns:
        Lista de teclas a pressionar (w, a, s, d)
    """
    logger = get_module_logger(__name__, "get_direction")
    
    dx, dy = nxt['x'] - cur['x'], nxt['y'] - cur['y']
    keys: List[str] = []
    if dy < 0: keys.append('w')  # Norte
    if dy > 0: keys.append('s')  # Sul
    if dx > 0: keys.append('d')  # Leste
    if dx < 0: keys.append('a')  # Oeste
    
    logger.debug(f"Teclas calculadas para movimento de {cur} para {nxt}: {keys}")
    return keys


def break_into_single_steps(start: Dict[str, int], end: Dict[str, int]) -> List[Dict[str, int]]:
    """
    Quebra um movimento de múltiplos SQMs em passos de 1 SQM.
    
    Args:
        start: Posição inicial {x, y, [z]}
        end: Posição final {x, y, [z]}
        
    Returns:
        Lista de posições intermediárias de 1 SQM cada
    """
    logger = get_module_logger(__name__, "break_into_single_steps")
    
    steps = []
    current_x, current_y = start['x'], start['y']
    target_x, target_y = end['x'], end['y']
    
    # Incluir z se disponível
    z = start.get('z', end.get('z'))
    
    logger.debug(f"Quebrando movimento de {start} para {end} em passos únicos")
    
    while current_x != target_x or current_y != target_y:
        # Mover primeiro na diagonal se possível
        next_x = current_x
        next_y = current_y
        
        if current_x < target_x and current_y < target_y:
            # Diagonal sudeste
            next_x += 1
            next_y += 1
        elif current_x < target_x and current_y > target_y:
            # Diagonal nordeste
            next_x += 1
            next_y -= 1
        elif current_x > target_x and current_y < target_y:
            # Diagonal sudoeste
            next_x -= 1
            next_y += 1
        elif current_x > target_x and current_y > target_y:
            # Diagonal noroeste
            next_x -= 1
            next_y -= 1
        elif current_x < target_x:
            # Apenas leste
            next_x += 1
        elif current_x > target_x:
            # Apenas oeste
            next_x -= 1
        elif current_y < target_y:
            # Apenas sul
            next_y += 1
        elif current_y > target_y:
            # Apenas norte
            next_y -= 1
        
        step = {'x': next_x, 'y': next_y}
        if z is not None:
            step['z'] = z
        
        steps.append(step)
        current_x, current_y = next_x, next_y
    
    logger.debug(f"Movimento quebrado em {len(steps)} passos únicos")
    return steps