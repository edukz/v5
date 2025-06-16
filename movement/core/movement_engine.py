"""
Motor de movimento principal usando injeção de dependências.
"""
from typing import Dict, List, Tuple, Optional, Any
import time
import random

from .interfaces import (
    IPathfinder, IPathCache, IObstacleTracker,
    IPositionProvider, IInputController, IMovementController
)
from ..navigation.direction import get_direction, break_into_single_steps
from utils.unified_logging import get_logger


class MovementEngine(IMovementController):
    """
    Motor de movimento que coordena todos os componentes usando interfaces.
    """
    
    def __init__(
        self,
        position_provider: IPositionProvider,
        input_controller: IInputController,
        pathfinder: IPathfinder,
        obstacle_tracker: IObstacleTracker,
        path_cache: Optional[IPathCache] = None,
        config: Optional[Dict] = None
    ):
        """
        Inicializa o motor com dependências injetadas.
        
        Args:
            position_provider: Provedor de posição atual
            input_controller: Controlador de entrada (teclado)
            pathfinder: Algoritmo de pathfinding
            obstacle_tracker: Rastreador de obstáculos
            path_cache: Cache de caminhos (opcional)
            config: Configurações adicionais
        """
        self.position_provider = position_provider
        self.input_controller = input_controller
        self.pathfinder = pathfinder
        self.obstacle_tracker = obstacle_tracker
        self.path_cache = path_cache
        self.logger = get_logger(__name__)
        
        # Configurações
        config = config or {}
        self.movement_wait_time = config.get('movement_wait_time', 0.12)
        self.post_move_delay = config.get('post_move_delay', 0.03)
        self.obstacle_reaction_time = config.get('obstacle_reaction_time', 0.05)
        # Configurações de movimento com variação controlada
        self.enable_random_variation = config.get('enable_random_variation', True)
        self.variation_factor = config.get('variation_factor', 0.03)  # 3% controlado
        
        # Integração com adaptive timing
        self.adaptive_timing_enabled = config.get('adaptive_timing_enabled', True)
        self._init_adaptive_timing()
        
        # Estado
        self.movement_count = 0
        self.failed_attempts = {}
        self._is_moving = False
        
        self.logger.info(f"MovementEngine inicializado com {pathfinder.get_algorithm_name()}")
    
    def move_to(self, target: Dict[str, int]) -> bool:
        """
        Move para a posição alvo usando pathfinding.
        
        Args:
            target: Posição alvo {'x': int, 'y': int, 'z': int (opcional)}
            
        Returns:
            True se chegou ao destino
        """
        self._is_moving = True
        try:
            # Obter posição atual
            current = self.position_provider.update_position()
            
            # Verificar se já está no destino
            if current['x'] == target['x'] and current['y'] == target['y']:
                return True
            
            # Calcular distância
            dx = abs(target['x'] - current['x'])
            dy = abs(target['y'] - current['y'])
            distance = max(dx, dy)
            
            # Movimento direto para distâncias curtas
            if distance <= 1:
                return self.move_single_step(target)
            
            # Para distâncias maiores, usar pathfinding tradicional
            return self._calculate_and_execute_path(current, target)
            
        finally:
            self._is_moving = False
    
    def move_single_step(self, target: Dict[str, int]) -> bool:
        """
        Move exatamente um passo (1 SQM).
        
        Args:
            target: Posição alvo adjacente
            
        Returns:
            True se o movimento foi bem-sucedido
        """
        # Obter posição atual
        current = self.position_provider.get_current_position()
        
        # Verificar se já está no alvo
        if current['x'] == target['x'] and current['y'] == target['y']:
            return True
        
        # Determinar teclas
        keys = get_direction(current, target)
        if not keys:
            return True
        
        # Executar movimento
        self.movement_count += 1
        if self.movement_count % 10 == 1:
            self.logger.info(f"Progresso: {self.movement_count} movimentos...")
        
        # Pressionar teclas
        self.input_controller.press_keys(keys, duration=0.02)
        
        # Aguardar movimento com timing adaptativo
        wait_time = self._get_optimal_movement_delay()
        time.sleep(wait_time)
        
        # Verificar sucesso com múltiplas tentativas para maior confiabilidade
        success = self._check_movement_success(target, timeout=0.2)
        
        if success:
            # Pequeno delay apenas para reprodução de caminhos
            if hasattr(self, 'reproduction_mode') and self.reproduction_mode:
                time.sleep(0.01)  # Delay mínimo para reprodução suave
            else:
                time.sleep(self._add_variation(self.post_move_delay))
        
        if not success:
            # Movimento falhou - obstáculo detectado
            position = (target['x'], target['y'])
            self.obstacle_tracker.add_obstacle(position)
            
            # Incrementar contador de falhas
            self.failed_attempts[position] = self.failed_attempts.get(position, 0) + 1
            
            # Reação ao obstáculo
            time.sleep(self._add_variation(self.obstacle_reaction_time))
        
        return success
    
    
    def _calculate_and_execute_path(self, current: Dict[str, int], target: Dict[str, int]) -> bool:
        """Calcula e executa pathfinding tradicional quando movimento direto falha."""
        # Usar pathfinding tradicional
        path = self._calculate_traditional_path(current, target)
        
        if not path:
            self.logger.warning(f"Nenhum caminho encontrado para {target}")
            return False
        
        # Executar o caminho
        for position in path:
            if not self._is_moving:
                return False
            
            # Verificar formato da posição (pode ser tupla, lista ou dict)
            if isinstance(position, (tuple, list)) and len(position) >= 2:
                step = {'x': position[0], 'y': position[1]}
            elif isinstance(position, dict):
                step = {'x': position.get('x', 0), 'y': position.get('y', 0)}
            else:
                self.logger.error(f"Formato de posição inválido: {type(position)} - {position}")
                continue
            
            if 'z' in target:
                step['z'] = target['z']
            
            if not self.move_single_step(step):
                # Obstáculo encontrado, recalcular
                obstacle_pos = (step['x'], step['y'])  # Converter para tupla
                self.obstacle_tracker.add_obstacle(obstacle_pos)
                if self.path_cache:
                    self.path_cache.invalidate_region(obstacle_pos, 3)
                return self.move_to(target)  # Tentar novamente
        
        return True
    
    def stop(self) -> None:
        """Para qualquer movimento em andamento."""
        self._is_moving = False
        self.logger.info("Movimento interrompido")
    
    def get_movement_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de movimento."""
        stats = {
            'total_movements': self.movement_count,
            'failed_attempts': len(self.failed_attempts),
            'pathfinder': self.pathfinder.get_algorithm_name(),
            'obstacles_tracked': len(self.obstacle_tracker.get_all_obstacles())
        }
        
        if self.path_cache:
            stats['cache_stats'] = self.path_cache.get_stats()
        
        return stats
    
    def _add_variation(self, base_time: float) -> float:
        """Adiciona variação aleatória ao tempo."""
        if not self.enable_random_variation:
            return base_time
        
        variation = random.uniform(-self.variation_factor, self.variation_factor)
        return base_time * (1 + variation)
    
    def _check_movement_success(self, expected_pos: Dict[str, int], timeout: float = 0.3) -> bool:
        """
        Verifica se o movimento foi bem-sucedido com múltiplas tentativas.
        
        Args:
            expected_pos: Posição esperada após o movimento
            timeout: Tempo máximo para verificar
            
        Returns:
            True se chegou na posição esperada
        """
        start_time = time.time()
        check_interval = 0.02  # Verificar rapidamente
        
        # Primeira verificação imediata
        current = self.position_provider.update_position()
        if current['x'] == expected_pos['x'] and current['y'] == expected_pos['y']:
            return True
        
        # Verificações subsequentes
        while time.time() - start_time < timeout:
            time.sleep(check_interval)
            current = self.position_provider.update_position()
            if current['x'] == expected_pos['x'] and current['y'] == expected_pos['y']:
                return True
        
        return False
    
    
    def _calculate_traditional_path(self, current: Dict[str, int], target: Dict[str, int]) -> List[Dict[str, int]]:
        """
        Calcula caminho usando método tradicional (pathfinding).
        
        Args:
            current: Posição atual
            target: Posição alvo
            
        Returns:
            Lista de posições do caminho
        """
        try:
            current_tuple = (current['x'], current['y'])
            target_tuple = (target['x'], target['y'])
            obstacles = self.obstacle_tracker.get_all_obstacles()
            
            # Buscar caminho
            path_tuples = self.pathfinder.find_path(current_tuple, target_tuple, obstacles)
            
            if path_tuples:
                # Converter para formato consistente (lista de dicts)
                path = []
                for position in path_tuples:
                    if isinstance(position, (tuple, list)) and len(position) >= 2:
                        step = {'x': position[0], 'y': position[1]}
                    elif isinstance(position, dict):
                        step = {'x': position.get('x', 0), 'y': position.get('y', 0)}
                    else:
                        self.logger.warning(f"Posição inválida ignorada: {position}")
                        continue
                    
                    if 'z' in target:
                        step['z'] = target['z']
                    path.append(step)
                
                self.logger.debug(f"Path convertido: {len(path)} passos")
                return path
            
            return []
            
        except Exception as e:
            self.logger.error(f"Erro no pathfinding tradicional: {e}")
            return []
    
    
    def _init_adaptive_timing(self):
        """Inicializa integração com adaptive timing."""
        if not self.adaptive_timing_enabled:
            return
            
        try:
            from adaptive_timing import get_timing_engine
            
            self.timing_engine = get_timing_engine()
            if self.timing_engine:
                self.logger.info("Adaptive timing integrado ao sistema de movimento")
            else:
                self.logger.warning("Adaptive timing não inicializado")
                
        except ImportError:
            self.logger.debug("Adaptive timing não disponível")
            self.adaptive_timing_enabled = False
        except Exception as e:
            self.logger.warning(f"Erro ao integrar adaptive timing: {e}")
            self.adaptive_timing_enabled = False
    
    def _get_optimal_movement_delay(self) -> float:
        """Obtém delay ótimo para movimento."""
        if self.adaptive_timing_enabled and hasattr(self, 'timing_engine') and self.timing_engine:
            try:
                # Obter delay otimizado do adaptive timing
                optimal_delay = self.timing_engine.get_optimal_delay('movement')
                
                # Aplicar variação aleatória se habilitada
                if self.enable_random_variation:
                    optimal_delay = self._add_variation(optimal_delay)
                
                return optimal_delay
                
            except Exception as e:
                self.logger.debug(f"Erro ao obter delay adaptativo: {e}")
        
        # Fallback para delay padrão
        return self._add_variation(self.movement_wait_time)
    
    def _record_movement_result(self, expected_delay: float, actual_delay: float, success: bool):
        """Registra resultado do movimento para aprendizado."""
        if self.adaptive_timing_enabled and hasattr(self, 'timing_engine') and self.timing_engine:
            try:
                from adaptive_timing import record_action_result
                
                record_action_result(
                    action_type='movement',
                    expected_delay=expected_delay,
                    actual_delay=actual_delay,
                    success=success
                )
                
            except Exception as e:
                self.logger.debug(f"Erro ao registrar resultado no adaptive timing: {e}")
    
    def get_timing_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do adaptive timing."""
        if self.adaptive_timing_enabled and hasattr(self, 'timing_engine') and self.timing_engine:
            try:
                return {
                    'adaptive_timing_enabled': True,
                    'timing_engine_active': True,
                    'performance_summary': self.timing_engine.get_performance_summary()
                }
            except Exception as e:
                return {
                    'adaptive_timing_enabled': True,
                    'timing_engine_active': False,
                    'error': str(e)
                }
        else:
            return {
                'adaptive_timing_enabled': False,
                'timing_engine_active': False
            }