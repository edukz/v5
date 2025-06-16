"""
Sistema de contexto de batalha para waypoints.
Gerencia lógica específica de cada waypoint durante execução.
"""

import time
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from enum import Enum

from .waypoint_manager import BattleWaypoint, WaypointType
from utils.unified_logging import get_logger


class BattleState(Enum):
    """Estados possíveis de uma batalha em waypoint."""
    IDLE = "idle"
    PREPARING = "preparing"
    BATTLING = "battling"
    FLEEING = "fleeing"
    HEALING = "healing"
    COMPLETED = "completed"
    FAILED = "failed"


class ContextPriority(Enum):
    """Prioridades de contexto de batalha."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    EMERGENCY = 4


@dataclass
class BattleContext:
    """
    Contexto de execução de batalha em um waypoint.
    Mantém estado e configurações específicas da batalha atual.
    """
    waypoint: BattleWaypoint
    state: BattleState = BattleState.IDLE
    priority: ContextPriority = ContextPriority.NORMAL
    
    # Timing e controle
    start_time: Optional[float] = None
    last_action_time: Optional[float] = None
    max_duration: float = 60.0
    
    # Estatísticas da batalha atual
    actions_taken: int = 0
    damage_dealt: int = 0
    damage_received: int = 0
    items_used: int = 0
    
    # Configurações específicas
    custom_config: Dict[str, Any] = field(default_factory=dict)
    
    # Flags de controle
    auto_heal: bool = True
    auto_flee: bool = True
    use_items: bool = True
    
    # Condições de parada
    hp_threshold: float = 0.2  # Fugir quando HP < 20%
    mp_threshold: float = 0.1  # Parar quando MP < 10%
    
    # Callbacks customizados
    on_battle_start: Optional[Callable] = None
    on_battle_end: Optional[Callable] = None
    on_low_health: Optional[Callable] = None
    on_victory: Optional[Callable] = None
    on_defeat: Optional[Callable] = None
    
    def __post_init__(self):
        """Inicialização pós-criação."""
        if not self.start_time:
            self.start_time = time.time()
    
    @property
    def elapsed_time(self) -> float:
        """Tempo decorrido desde início da batalha."""
        if not self.start_time:
            return 0.0
        return time.time() - self.start_time
    
    @property
    def is_timeout(self) -> bool:
        """Verifica se batalha excedeu tempo limite."""
        return self.elapsed_time > self.max_duration
    
    @property
    def time_since_last_action(self) -> float:
        """Tempo desde última ação."""
        if not self.last_action_time:
            return 0.0
        return time.time() - self.last_action_time
    
    def record_action(self, action_type: str, **kwargs):
        """Registra uma ação realizada."""
        self.actions_taken += 1
        self.last_action_time = time.time()
        
        # Registrar estatísticas específicas
        if action_type == 'damage':
            self.damage_dealt += kwargs.get('amount', 0)
        elif action_type == 'receive_damage':
            self.damage_received += kwargs.get('amount', 0)
        elif action_type == 'use_item':
            self.items_used += 1
    
    def should_flee(self, current_hp_percent: float) -> bool:
        """Determina se deve fugir baseado em condições."""
        if not self.auto_flee:
            return False
        
        # Verificar HP baixo
        if current_hp_percent < self.hp_threshold:
            return True
        
        # Verificar timeout
        if self.is_timeout:
            return True
        
        # Verificar condições customizadas
        flee_conditions = self.custom_config.get('flee_conditions', [])
        for condition in flee_conditions:
            if self._evaluate_condition(condition):
                return True
        
        return False
    
    def should_heal(self, current_hp_percent: float, current_mp_percent: float) -> bool:
        """Determina se deve usar cura."""
        if not self.auto_heal:
            return False
        
        # Configurações de cura
        heal_config = self.custom_config.get('heal_config', {})
        hp_heal_threshold = heal_config.get('hp_threshold', 0.5)
        mp_heal_threshold = heal_config.get('mp_threshold', 0.3)
        
        return (current_hp_percent < hp_heal_threshold or 
                current_mp_percent < mp_heal_threshold)
    
    def can_use_item(self, item_type: str) -> bool:
        """Verifica se pode usar um item específico."""
        if not self.use_items:
            return False
        
        # Verificar configurações de itens
        item_config = self.custom_config.get('items', {})
        item_settings = item_config.get(item_type, {})
        
        if not item_settings.get('enabled', True):
            return False
        
        # Verificar cooldown de item
        last_used = item_settings.get('last_used', 0)
        cooldown = item_settings.get('cooldown', 0)
        
        return (time.time() - last_used) >= cooldown
    
    def get_next_action(self) -> Optional[str]:
        """Determina próxima ação baseada no contexto."""
        # Ações baseadas no estado atual
        if self.state == BattleState.PREPARING:
            return "start_battle"
        elif self.state == BattleState.BATTLING:
            return "continue_battle"
        elif self.state == BattleState.FLEEING:
            return "flee"
        elif self.state == BattleState.HEALING:
            return "heal"
        
        return None
    
    def _evaluate_condition(self, condition: Dict[str, Any]) -> bool:
        """Avalia uma condição customizada."""
        try:
            condition_type = condition.get('type')
            
            if condition_type == 'elapsed_time':
                return self.elapsed_time > condition.get('value', 0)
            elif condition_type == 'actions_count':
                return self.actions_taken > condition.get('value', 0)
            elif condition_type == 'damage_received':
                return self.damage_received > condition.get('value', 0)
            
            return False
            
        except Exception:
            return False


class WaypointBattleLogic:
    """
    Lógica central de batalha para waypoints.
    Coordena execução de batalhas baseada em contexto.
    """
    
    def __init__(self):
        self.logger = get_logger('WaypointBattleLogic')
        
        # Contextos ativos
        self.active_contexts: Dict[str, BattleContext] = {}
        
        # Estatísticas globais
        self.total_battles = 0
        self.successful_battles = 0
        self.failed_battles = 0
        
        # Configurações globais
        self.global_config = {
            'max_concurrent_battles': 1,
            'default_timeout': 60.0,
            'auto_save_frequency': 10
        }
        
        # Cache de configurações por tipo de waypoint
        self.type_configs: Dict[WaypointType, Dict[str, Any]] = {}
        
        self._load_default_configs()
    
    def create_battle_context(self, waypoint: BattleWaypoint, 
                            custom_config: Dict[str, Any] = None) -> BattleContext:
        """
        Cria contexto de batalha para um waypoint.
        
        Args:
            waypoint: Waypoint onde batalha ocorrerá
            custom_config: Configurações customizadas
        
        Returns:
            Contexto de batalha criado
        """
        try:
            # Verificar se já existe contexto ativo
            if waypoint.id in self.active_contexts:
                self.logger.warning(f"Contexto já ativo para waypoint {waypoint.id}")
                return self.active_contexts[waypoint.id]
            
            # Mesclar configurações
            merged_config = self._merge_configs(waypoint, custom_config)
            
            # Criar contexto
            context = BattleContext(
                waypoint=waypoint,
                max_duration=merged_config.get('max_duration', 60.0),
                custom_config=merged_config,
                auto_heal=merged_config.get('auto_heal', True),
                auto_flee=merged_config.get('auto_flee', True),
                use_items=merged_config.get('use_items', True),
                hp_threshold=merged_config.get('hp_threshold', 0.2),
                mp_threshold=merged_config.get('mp_threshold', 0.1)
            )
            
            # Registrar contexto ativo
            self.active_contexts[waypoint.id] = context
            
            self.logger.info(f"Contexto de batalha criado para: {waypoint.name}")
            return context
            
        except Exception as e:
            self.logger.error(f"Erro ao criar contexto de batalha: {e}")
            raise
    
    def execute_battle(self, context: BattleContext) -> bool:
        """
        Executa batalha usando contexto fornecido.
        
        Args:
            context: Contexto da batalha
        
        Returns:
            True se batalha foi bem-sucedida
        """
        try:
            waypoint = context.waypoint
            self.logger.info(f"Iniciando batalha em: {waypoint.name}")
            
            # Marcar início da batalha
            context.state = BattleState.PREPARING
            context.start_time = time.time()
            
            # Callback de início
            if context.on_battle_start:
                context.on_battle_start(context)
            
            # Loop principal da batalha
            battle_result = self._battle_loop(context)
            
            # Callback de fim
            if context.on_battle_end:
                context.on_battle_end(context, battle_result)
            
            # Registrar resultado
            waypoint.record_usage(battle_result)
            self._record_battle_result(battle_result)
            
            # Remover contexto ativo
            if waypoint.id in self.active_contexts:
                del self.active_contexts[waypoint.id]
            
            return battle_result
            
        except Exception as e:
            self.logger.error(f"Erro durante batalha: {e}")
            context.state = BattleState.FAILED
            return False
    
    def _battle_loop(self, context: BattleContext) -> bool:
        """
        Loop principal de execução da batalha.
        
        Args:
            context: Contexto da batalha
        
        Returns:
            True se batalha foi bem-sucedida
        """
        try:
            context.state = BattleState.BATTLING
            
            while context.state == BattleState.BATTLING:
                # Verificar timeout
                if context.is_timeout:
                    self.logger.warning("Batalha excedeu tempo limite")
                    context.state = BattleState.FAILED
                    break
                
                # Simular verificação de status (seria implementado com detectors reais)
                current_hp_percent = self._get_current_hp_percent(context)
                current_mp_percent = self._get_current_mp_percent(context)
                
                # Verificar se deve fugir
                if context.should_flee(current_hp_percent):
                    self.logger.info("Condições de fuga atendidas")
                    context.state = BattleState.FLEEING
                    break
                
                # Verificar se deve curar
                if context.should_heal(current_hp_percent, current_mp_percent):
                    self.logger.info("Executando cura")
                    context.state = BattleState.HEALING
                    self._execute_heal(context)
                    context.state = BattleState.BATTLING
                    continue
                
                # Executar ação de batalha
                action_result = self._execute_battle_action(context)
                context.record_action('battle_action', success=action_result)
                
                # Verificar se batalha terminou (vitória/derrota)
                if self._check_battle_end(context):
                    context.state = BattleState.COMPLETED
                    break
                
                # Pequena pausa entre ações
                time.sleep(0.1)
            
            # Determinar resultado final
            success = context.state == BattleState.COMPLETED
            
            if success and context.on_victory:
                context.on_victory(context)
            elif not success and context.on_defeat:
                context.on_defeat(context)
            
            return success
            
        except Exception as e:
            self.logger.error(f"Erro no loop de batalha: {e}")
            return False
    
    def _execute_battle_action(self, context: BattleContext) -> bool:
        """
        Executa uma ação de batalha.
        
        Args:
            context: Contexto da batalha
        
        Returns:
            True se ação foi bem-sucedida
        """
        try:
            # Aqui seria implementada a lógica real de batalha
            # Por enquanto, simula ação bem-sucedida
            
            waypoint = context.waypoint
            battle_config = waypoint.battle_config
            
            # Simular diferentes tipos de ação baseado na configuração
            action_type = battle_config.get('default_action', 'attack')
            
            if action_type == 'attack':
                return self._simulate_attack(context)
            elif action_type == 'cast_skill':
                return self._simulate_skill_cast(context)
            elif action_type == 'use_item':
                return self._simulate_item_use(context)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao executar ação de batalha: {e}")
            return False
    
    def _simulate_attack(self, context: BattleContext) -> bool:
        """Simula ataque (placeholder)."""
        context.record_action('damage', amount=10)
        return True
    
    def _simulate_skill_cast(self, context: BattleContext) -> bool:
        """Simula cast de skill (placeholder)."""
        context.record_action('skill_cast')
        return True
    
    def _simulate_item_use(self, context: BattleContext) -> bool:
        """Simula uso de item (placeholder)."""
        context.record_action('use_item')
        return True
    
    def _execute_heal(self, context: BattleContext):
        """Executa cura."""
        context.record_action('heal')
        self.logger.debug("Cura executada")
    
    def _get_current_hp_percent(self, context: BattleContext) -> float:
        """Obtém HP atual (placeholder - seria implementado com OCR real)."""
        # Simular HP que diminui ao longo do tempo
        elapsed = context.elapsed_time
        return max(0.1, 1.0 - (elapsed / 120.0))  # HP diminui em 2 minutos
    
    def _get_current_mp_percent(self, context: BattleContext) -> float:
        """Obtém MP atual (placeholder)."""
        # Simular MP que diminui com ações
        actions = context.actions_taken
        return max(0.0, 1.0 - (actions * 0.05))  # MP diminui 5% por ação
    
    def _check_battle_end(self, context: BattleContext) -> bool:
        """Verifica se batalha terminou."""
        # Simular fim de batalha após 30 ações ou 30 segundos
        return (context.actions_taken >= 30 or 
                context.elapsed_time >= 30.0)
    
    def _merge_configs(self, waypoint: BattleWaypoint, 
                      custom_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """Mescla configurações de diferentes fontes."""
        # Configuração base por tipo
        base_config = self.type_configs.get(waypoint.waypoint_type, {}).copy()
        
        # Configuração do waypoint
        waypoint_config = waypoint.battle_config.copy()
        
        # Configuração customizada
        if custom_config:
            custom_config = custom_config.copy()
        else:
            custom_config = {}
        
        # Mesclar em ordem de prioridade
        merged = {}
        merged.update(base_config)
        merged.update(waypoint_config)
        merged.update(custom_config)
        
        return merged
    
    def _load_default_configs(self):
        """Carrega configurações padrão por tipo de waypoint."""
        self.type_configs = {
            WaypointType.BATTLE: {
                'max_duration': 60.0,
                'auto_heal': True,
                'auto_flee': True,
                'use_items': True,
                'hp_threshold': 0.3,
                'mp_threshold': 0.2
            },
            WaypointType.BOSS: {
                'max_duration': 300.0,  # 5 minutos para boss
                'auto_heal': True,
                'auto_flee': False,     # Não fugir de boss
                'use_items': True,
                'hp_threshold': 0.2,
                'mp_threshold': 0.1
            },
            WaypointType.FARMING: {
                'max_duration': 30.0,   # Farming rápido
                'auto_heal': True,
                'auto_flee': True,
                'use_items': False,     # Não gastar itens em farm
                'hp_threshold': 0.5,
                'mp_threshold': 0.3
            }
        }
    
    def _record_battle_result(self, success: bool):
        """Registra resultado da batalha nas estatísticas."""
        self.total_battles += 1
        if success:
            self.successful_battles += 1
        else:
            self.failed_battles += 1
    
    def get_active_contexts(self) -> List[BattleContext]:
        """Retorna lista de contextos ativos."""
        return list(self.active_contexts.values())
    
    def cancel_battle(self, waypoint_id: str) -> bool:
        """
        Cancela batalha ativa em waypoint.
        
        Args:
            waypoint_id: ID do waypoint
        
        Returns:
            True se cancelado com sucesso
        """
        try:
            if waypoint_id in self.active_contexts:
                context = self.active_contexts[waypoint_id]
                context.state = BattleState.FAILED
                del self.active_contexts[waypoint_id]
                
                self.logger.info(f"Batalha cancelada: {context.waypoint.name}")
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Erro ao cancelar batalha: {e}")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas do sistema de batalha."""
        success_rate = 0.0
        if self.total_battles > 0:
            success_rate = self.successful_battles / self.total_battles
        
        return {
            'total_battles': self.total_battles,
            'successful_battles': self.successful_battles,
            'failed_battles': self.failed_battles,
            'success_rate': success_rate,
            'active_battles': len(self.active_contexts),
            'active_contexts': [
                {
                    'waypoint_id': ctx.waypoint.id,
                    'waypoint_name': ctx.waypoint.name,
                    'state': ctx.state.value,
                    'elapsed_time': ctx.elapsed_time,
                    'actions_taken': ctx.actions_taken
                }
                for ctx in self.active_contexts.values()
            ]
        }