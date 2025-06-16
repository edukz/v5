"""
Módulo de movimentação com pathfinding dinâmico A* adaptativo

DEPRECATED: Este módulo está deprecado. Use movement.core.MovementEngine ao invés.
Para migração gradual, use MovementFactory.create_simple_movement_manager_wrapper().
"""
import time
import keyboard
import ctypes
from typing import Dict, List, Tuple, Optional, Set
import random
import warnings

# Importar módulos necessários
import sys
import os
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sys.path.insert(0, project_root)

from memory.memory_manager import SimpleMemoryManager
from config.config_utils import get_config
from utils.unified_logging import get_module_logger

# Importar componentes refatorados
from .pathfinding.cache import PathCache
from .pathfinding.astar import AStar
from .obstacles.tracker import ObstacleTracker
from .navigation.direction import DirectionPriority, get_direction, break_into_single_steps


def get_coordinates_from_memory(memory, config_path="config/config.json") -> Dict[str, int]:
    """
    Obtém as coordenadas atuais do personagem a partir da memória.
    Versão simplificada sem mapeamento de eixos.
    """
    config = get_config(config_path)
    include_z = config.get("include_z", True)
    
    # Resolver endereços para cada eixo
    pointer_chains = config.get_pointer_chains()
    
    # Usar endereços base diretamente (SimpleMemoryManager)
    addr_x = pointer_chains['x']['base_offset']
    addr_y = pointer_chains['y']['base_offset']
    addr_z = pointer_chains['z']['base_offset'] if include_z else None
    
    # Ler valores da memória diretamente
    try:
        x = memory.read_memory(addr_x, ctypes.c_int32)
        y = memory.read_memory(addr_y, ctypes.c_int32)
        
        pos = {'x': x, 'y': y}
        if include_z and addr_z:
            pos['z'] = memory.read_memory(addr_z, ctypes.c_int32)
            
        return pos
    except Exception as e:
        logger = get_module_logger(__name__, "get_coordinates_from_memory")
        # Mensagem mais amigável para o usuário
        if "Error 299" in str(e) or "ReadProcessMemory" in str(e):
            logger.debug(f"🎮 Aguardando PokeTibia iniciar para ler coordenadas...")
        else:
            logger.error(f"Erro ao ler coordenadas: {e}")
        raise

class SimpleMovementManager:
    """
    Gerenciador de movimentos com pathfinding dinâmico A* adaptativo.
    
    DEPRECATED: Use movement.core.MovementEngine ou MovementEngineWrapper.
    """
    def __init__(self, memory_manager, config_path="config/config.json"):
        """
        Inicializa o gerenciador de movimentos simples.
        
        DEPRECATED: Use MovementFactory.create_simple_movement_manager_wrapper()
        ou MovementFactory.create_default_movement_engine().
        """
        warnings.warn(
            "SimpleMovementManager está deprecado. Use MovementFactory.create_simple_movement_manager_wrapper() "
            "para compatibilidade ou MovementFactory.create_default_movement_engine() para novo código.",
            DeprecationWarning,
            stacklevel=2
        )
        self.memory = memory_manager
        self.config = get_config(config_path)
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        
        # Log de inicialização
        self.logger.info("SimpleMovementManager inicializado")
        
        # Obter configurações relevantes
        self.include_z = self.config.get("include_z", True)
        self.playback_timeout = self.config.get("playback_timeout", 1.0)
        self.playback_delay = self.config.get("playback_delay", 0.2)
        
        # Timeouts FIXOS para reprodução consistente
        self.key_press_duration = 0.03  # Tempo que a tecla fica pressionada (30ms)
        self.movement_wait_time = 0.15  # Tempo para esperar o movimento (150ms) - FIXO
        self.post_move_delay = 0.05    # Delay após movimento (50ms) - FIXO
        
        # Configurações FIXAS para reprodução fiel
        self.smooth_diagonal_delay = 0.03  # Delay extra para diagonais - FIXO
        self.obstacle_reaction_time = 0.1   # Tempo de reação ao obstáculo - FIXO
        self.path_recalc_cooldown = 0.3   # Cooldown entre recálculos - FIXO
        self.last_recalc_time = 0
        
        # SEM variação aleatória para reprodução fiel
        self.enable_random_variation = False  # DESABILITADO para consistência
        self.variation_factor = 0.0  # Zero variação
        
        self.logger.info(f"Configurações de movimento: press={self.key_press_duration}s, wait={self.movement_wait_time}s, delay={self.post_move_delay}s")
        
        # Resolver endereços para cada eixo
        pointer_chains = self.config.get_pointer_chains()
        self.raw_addrs = {
            axis: info['base_offset']
            for axis, info in pointer_chains.items()
        }
        
        # Estado da navegação
        self.current_pos = None
        self.movement_count = 0  # Contador de movimentos para log
        
        # Sistema de pathfinding SIMPLIFICADO para reprodução fiel
        self.obstacle_tracker = ObstacleTracker(self.logger)
        self.failed_attempts = {}  # {target_pos: attempt_count}
        self.max_retry_attempts = 1  # Falhar rapidamente para consistência
        self.use_pathfinding = True  # Ativo mas simplificado
        self.last_move_time = 0
        self.stuck_threshold = 2  # Detectar stuck mais rápido
        
        # SEM auto-limpeza para reprodução consistente
        self.auto_clear_interval = 999999.0  # Efetivamente desabilitado
        self.last_clear_time = time.time()
        
        # Proteção anti-recursão mais agressiva
        self._recursion_depth = 0
        self._max_recursion_depth = 2  # Máximo 2 níveis
        
        # Modo turbo desabilitado por padrão
        self.turbo_mode = False
        self.instant_fail_cache = set()
        
        # Cache simplificado para reprodução fiel
        self.path_cache = PathCache(max_size=50, ttl=60.0)  # Cache menor e duradouro
        self.logger.info("PathCache SIMPLIFICADO inicializado para reprodução fiel")
        
        # Instância do AStar para pathfinding
        self.astar = AStar()
    
    def update_position(self) -> Dict[str, int]:
        """
        Atualiza a posição atual lendo da memória.
        """
        try:
            pos = get_coordinates_from_memory(self.memory, self.config.config_path)
            self.current_pos = pos
            return pos
        except Exception as e:
            self.logger.error(f"Erro ao ler posição atual: {e}")
            raise
    
    def _check_movement_success(self, expected_pos: Dict[str, int], timeout: float = 0.15) -> bool:
        """
        Verifica se o movimento foi bem-sucedido com timing consistente.
        
        Args:
            expected_pos: Posição esperada após o movimento
            timeout: Tempo máximo para verificar (FIXO para consistência)
            
        Returns:
            True se chegou na posição esperada
        """
        start_time = time.time()
        check_interval = 0.02  # Verificar ainda mais rápido
        
        # Primeira verificação imediata
        current = self.update_position()
        if current['x'] == expected_pos['x'] and current['y'] == expected_pos['y']:
            return True
            
        # Verificações subsequentes
        while time.time() - start_time < timeout:
            time.sleep(check_interval)
            current = self.update_position()
            if current['x'] == expected_pos['x'] and current['y'] == expected_pos['y']:
                return True
        return False
    
    def _find_local_detour(self, current_pos: Tuple[int, int], blocked_pos: Tuple[int, int], 
                          original_target: Tuple[int, int]) -> List[Tuple[int, int]]:
        """
        Encontra um desvio local PRIORIZANDO DIAGONAIS na direção do destino.
        
        Args:
            current_pos: (x, y) posição atual
            blocked_pos: (x, y) onde está o obstáculo
            original_target: (x, y) para onde queremos ir
            
        Returns:
            Lista de posições para contornar o obstáculo
        """
        # Obter direções prioritárias
        obstacles = self.obstacle_tracker.get_all_obstacles()
        obstacles.add(blocked_pos)
        
        # Adicionar uma margem de segurança ao redor do obstáculo conhecido
        # para evitar colisões muito próximas
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                margin_pos = (blocked_pos[0] + dx, blocked_pos[1] + dy)
                # Só adicionar se não for a posição atual ou alvo
                if margin_pos != current_pos and margin_pos != original_target:
                    # Verificar se já é um obstáculo conhecido
                    if margin_pos not in self.obstacle_tracker.static_obstacles:
                        obstacles.add(margin_pos)
        
        priority_dirs = DirectionPriority.get_priority_directions(
            current_pos, original_target, obstacles
        )
        
        # Tentar contorno simples primeiro
        for direction in priority_dirs[:3]:  # Tentar as 3 melhores direções
            detour_pos = (current_pos[0] + direction[0], current_pos[1] + direction[1])
            if detour_pos not in obstacles:
                # Verificar se consegue voltar ao caminho original
                path_back = self.astar.find_path(detour_pos, original_target, obstacles, max_search_area=10, path_cache=self.path_cache)
                if path_back:
                    return [detour_pos] + path_back[:2]  # Retornar desvio + primeiros passos de volta
        
        # Se contorno simples falhou, usar A* para rota mais complexa
        full_path = self.astar.find_path(current_pos, original_target, obstacles, path_cache=self.path_cache)
        return full_path[:5] if full_path else []  # Retornar apenas os primeiros passos
    
    def move_to_single_sqm(self, target: Dict[str, int], smooth_mode: bool = True) -> bool:
        """
        Move o personagem exatamente 1 SQM na direção do alvo com detecção de obstáculos.
        
        Args:
            target: Posição alvo {x, y, [z]} (deve estar a 1 SQM de distância)
            smooth_mode: Se True, usa movimento mais suave
            
        Returns:
            True se o movimento foi executado com sucesso
        """
        # Atualizar posição atual
        current = self.update_position()
        self._last_known_pos = current
        
        # Verificar se já está no alvo
        if current['x'] == target['x'] and current['y'] == target['y']:
            self.obstacle_tracker.last_successful_pos = (current['x'], current['y'])
            return True
        
        # Converter para tuplas para uso interno
        current_tuple = (current['x'], current['y'])
        target_tuple = (target['x'], target['y'])
        
        # Verificação simplificada de stuck (sem logs frequentes)
        if self.obstacle_tracker.is_stuck(current_tuple):
            self.obstacle_tracker.stuck_counter += 1
            
            # Falhar rapidamente para reprodução consistente
            if self.obstacle_tracker.stuck_counter > 1:  # Apenas 1 retry
                self.obstacle_tracker.add_obstacle(target_tuple, is_static=False)
                return False
        else:
            self.obstacle_tracker.stuck_counter = 0
            
        # Determinar teclas
        keys = get_direction(current, target)
        if not keys:
            return True
            
        # Log MÍNIMO para não afetar timing
        self.movement_count += 1
        # Log apenas a cada 25 movimentos para reduzir impacto no timing
        if self.movement_count % 25 == 1:
            self.logger.info(f"Movimentos: {self.movement_count}")
        
        # Executar movimento com timing otimizado
        if smooth_mode:
            # Movimento diagonal precisa de timing especial
            is_diagonal = len(keys) > 1
            
            if is_diagonal:
                # Para diagonais, pressionar com micro-delay para garantir registro
                for i, k in enumerate(keys):
                    keyboard.press(k)
                    if i == 0:  # Micro-delay apenas após primeira tecla
                        time.sleep(0.005)
                time.sleep(self.key_press_duration + self.smooth_diagonal_delay)
                for k in reversed(keys):  # Soltar em ordem reversa
                    keyboard.release(k)
                    time.sleep(0.005)
            else:
                # Movimento cardinal simples
                keyboard.press(keys[0])
                time.sleep(self.key_press_duration)
                keyboard.release(keys[0])
        else:
            for k in keys:
                keyboard.press(k)
            time.sleep(self.key_press_duration)
            for k in keys:
                keyboard.release(k)
        
        # Aguardar movimento com tempo FIXO (sem variação)
        time.sleep(self.movement_wait_time)
        
        # Verificar se o movimento foi bem-sucedido com timeout FIXO
        success = self._check_movement_success(target, timeout=0.15)
        
        if success:
            self._last_known_pos = target
            self.obstacle_tracker.last_successful_pos = target_tuple
            # Limpar contador de falhas para este alvo
            if target_tuple in self.failed_attempts:
                del self.failed_attempts[target_tuple]
            return True
        else:
            # Movimento falhou - pausa FIXA para reação consistente
            time.sleep(self.obstacle_reaction_time)
            
            # Adicionar como obstáculo
            self.obstacle_tracker.add_obstacle(target_tuple, is_static=False)
            self.obstacle_tracker.failed_positions.append(target_tuple)
            
            # Invalidar região no cache quando encontrar obstáculo
            self.path_cache.invalidate_region(target_tuple, radius=3)
            
            # Incrementar contador de falhas
            self.failed_attempts[target_tuple] = self.failed_attempts.get(target_tuple, 0) + 1
            
            # Se falhou muitas vezes, marcar como obstáculo estático
            if self.failed_attempts[target_tuple] >= self.max_retry_attempts:
                self.obstacle_tracker.add_obstacle(target_tuple, is_static=True)
                # Log apenas na primeira vez que marca como obstáculo
                if self.failed_attempts[target_tuple] == self.max_retry_attempts:
                    self.logger.info(f"Posição ({target['x']}, {target['y']}) marcada como obstáculo permanente")
                
            return False
    
    def move_to(self, target: Dict[str, int], use_pathfinding: bool = None) -> bool:
        """
        Move o personagem para a posição alvo com pathfinding adaptativo.
        
        Args:
            target: Posição alvo {x, y, [z]}
            use_pathfinding: DEPRECATED - pathfinding está sempre ativo
            
        Returns:
            True se executou o movimento com sucesso
        """
        # Proteção contra recursão infinita
        self._recursion_depth += 1
        if self._recursion_depth > self._max_recursion_depth:
            self._recursion_depth = 0
            self.logger.error(f"Limite de recursão atingido para alvo ({target['x']}, {target['y']}). Abortando.")
            return False
            
        try:
            # Pathfinding SEMPRE ativo - ignorar parâmetro
            use_pathfinding = True
            
            # Auto-limpeza periódica de obstáculos dinâmicos
            current_time = time.time()
            if current_time - self.last_clear_time > self.auto_clear_interval:
                self.obstacle_tracker.clean_old_obstacles(timeout=10.0)
                self.last_clear_time = current_time
                
            # Atualizar posição atual
            current = self.update_position()
            self._last_known_pos = current
            
            # Verificar se já está na posição alvo
            if current['x'] == target['x'] and current['y'] == target['y']:
                return True
            
            # Calcular distância
            dx = abs(target['x'] - current['x'])
            dy = abs(target['y'] - current['y'])
            total_dist = max(dx, dy)
            
            # Converter para tuplas
            current_tuple = (current['x'], current['y'])
            target_tuple = (target['x'], target['y'])
        
            # Para movimento de 1 SQM
            if total_dist == 1:
                result = self.move_to_single_sqm(target, smooth_mode=True)
            
                if not result:
                    # Movimento falhou - tentar contorno local
                
                    # Buscar desvio local
                    detour = self._find_local_detour(current_tuple, target_tuple, target_tuple)
                    
                    if detour:
                        # Sem pausa - reação instantânea ao obstáculo
                        
                        # Executar o desvio rapidamente
                        for i, pos in enumerate(detour):
                            step_dict = {'x': pos[0], 'y': pos[1]}
                            if 'z' in target:
                                step_dict['z'] = target['z']
                            
                            if not self.move_to_single_sqm(step_dict, smooth_mode=True):
                                # Desvio bloqueado - retornar falha
                                return False
                            
                            # Delay mínimo entre movimentos do desvio
                            if i < len(detour) - 1:
                                time.sleep(0.02)  # Delay fixo e rápido
                        return True
                    else:
                        # Sem desvio disponível
                        return False
                
                time.sleep(self.post_move_delay)
                return result
            
            else:
                # Distância maior - usar pathfinding automaticamente
                if total_dist > 3:
                
                    # Obter obstáculos conhecidos
                    obstacles = self.obstacle_tracker.get_all_obstacles()
                    
                    # Calcular caminho com A*
                    path = self.astar.find_path(current_tuple, target_tuple, obstacles, path_cache=self.path_cache)
                    
                    if path:
                        success = True
                        
                        # Executar o caminho
                        for i, pos in enumerate(path):
                            step_dict = {'x': pos[0], 'y': pos[1]}
                            if 'z' in target:
                                step_dict['z'] = target['z']
                            
                            if not self.move_to_single_sqm(step_dict, smooth_mode=True):
                                # Se falhou e ainda há caminho, tentar recalcular
                                if i < len(path) - 1 and i < 3 and self._recursion_depth < self._max_recursion_depth:
                                    current_pos = self.update_position()
                                    # Adicionar posição falhada como obstáculo
                                    self.obstacle_tracker.add_obstacle((step_dict['x'], step_dict['y']), is_static=False)
                                    # Tentar recalcular UMA vez
                                    result = self.move_to(target)
                                    return result
                                success = False
                                break
                            
                            time.sleep(0.02)
                        
                        return success
                    # Se A* falhou, tentar método tradicional
            
                # Fallback: método tradicional (quebrar em passos)
                
                steps = break_into_single_steps(current, target)
                success = True
                
                for i, step in enumerate(steps):
                    if not self.move_to_single_sqm(step, smooth_mode=True):
                        # Limitar tentativas para evitar recursão infinita
                        if i == 0 and self._recursion_depth < self._max_recursion_depth:
                            current_pos = self.update_position()
                            # Adicionar obstáculo e tentar UMA vez com pathfinding
                            self.obstacle_tracker.add_obstacle((step['x'], step['y']), is_static=False)
                            obstacles = self.obstacle_tracker.get_all_obstacles()
                            new_path = self.astar.find_path(
                                (current_pos['x'], current_pos['y']),
                                target_tuple,
                                obstacles,
                                path_cache=self.path_cache
                            )
                            if new_path and len(new_path) < 20:  # Caminho razoável
                                # Executar novo caminho
                                for pos in new_path:
                                    step_dict = {'x': pos[0], 'y': pos[1]}
                                    if 'z' in target:
                                        step_dict['z'] = target['z']
                                    if not self.move_to_single_sqm(step_dict, smooth_mode=True):
                                        return False
                                    time.sleep(0.02)
                                return True
                        success = False
                        break
                    time.sleep(0.02)
                
                return success
        finally:
            # Sempre decrementar contador de recursão
            self._recursion_depth = max(0, self._recursion_depth - 1)
    


    def _add_random_variation(self, base_time: float) -> float:
        """Adiciona variação aleatória ao tempo para movimento mais humano."""
        if not hasattr(self, 'enable_random_variation') or not self.enable_random_variation:
            return base_time
        
        # Variação de -15% a +15% do tempo base
        variation = random.uniform(-self.variation_factor, self.variation_factor)
        return base_time * (1 + variation)
    
    def set_turbo_mode(self, enabled: bool) -> None:
        """Ativa/desativa modo turbo com tempos FIXOS (sem variações)."""
        self.turbo_mode = enabled
        if enabled:
            # Valores turbo FIXOS
            self.movement_wait_time = 0.08
            self.post_move_delay = 0.02
            self.obstacle_reaction_time = 0.05
            self.variation_factor = 0.0  # ZERO variação sempre
            self.logger.info("⚡ MODO TURBO ATIVADO - Movimento rápido e consistente")
        else:
            # Valores normais FIXOS (mesmos definidos no __init__)
            self.movement_wait_time = 0.15
            self.post_move_delay = 0.05
            self.obstacle_reaction_time = 0.1
            self.variation_factor = 0.0  # ZERO variação sempre
            self.logger.info("Modo turbo desativado - Movimento normal e consistente")
    
        
    def clear_obstacles(self) -> None:
        """Limpa apenas obstáculos dinâmicos. Obstáculos estáticos são mantidos."""
        # Manter obstáculos estáticos (paredes, objetos fixos)
        # Limpar apenas dinâmicos (pokémons, players)
        self.obstacle_tracker.dynamic_obstacles.clear()
        self.failed_attempts.clear()
        self.logger.debug("Obstáculos dinâmicos limpos (estáticos mantidos)")
        
        # Limpar cache quando limpar obstáculos
        self.path_cache.clear()
        self.logger.debug("PathCache limpo")
    
    def get_cache_stats(self) -> Dict[str, float]:
        """
        Retorna as estatísticas do cache de pathfinding.
        
        Returns:
            Dicionário com hits, misses, hit_rate, size, max_size
        """
        return self.path_cache.get_stats()


