"""
Gerenciador central de waypoints para batalhas.
Responsável por criar, editar, remover e organizar pontos de batalha.
"""

import time
import json
import uuid
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path

from utils.unified_logging import get_logger


class WaypointType(Enum):
    """Tipos de waypoints disponíveis."""
    BATTLE = "battle"           # Ponto de batalha normal
    BOSS = "boss"              # Ponto de batalha contra boss
    FARMING = "farming"        # Ponto para farm de recursos
    CHECKPOINT = "checkpoint"  # Ponto de controle/parada
    HEAL = "heal"             # Ponto de cura
    SHOP = "shop"             # Ponto de compras/vendas


class WaypointPriority(Enum):
    """Prioridades de waypoints."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class BattleWaypoint:
    """
    Representa um waypoint de batalha com todas suas propriedades.
    """
    id: str
    name: str
    x: int
    y: int
    waypoint_type: WaypointType
    priority: WaypointPriority
    
    # Configurações de batalha
    battle_config: Dict[str, Any]
    
    # Metadados
    created_at: float
    last_used: Optional[float] = None
    usage_count: int = 0
    success_count: int = 0
    
    # Flags de controle
    enabled: bool = True
    auto_detect: bool = False
    
    # Coordenadas de região (para detecção)
    region_width: int = 50
    region_height: int = 50
    
    # Configurações avançadas
    cooldown_time: float = 0.0
    max_attempts: int = 3
    timeout_seconds: float = 30.0
    
    # Condições especiais
    prerequisites: List[str] = None
    skip_conditions: List[str] = None
    
    def __post_init__(self):
        if self.prerequisites is None:
            self.prerequisites = []
        if self.skip_conditions is None:
            self.skip_conditions = []
    
    @property
    def success_rate(self) -> float:
        """Taxa de sucesso do waypoint."""
        if self.usage_count == 0:
            return 0.0
        return self.success_count / self.usage_count
    
    @property
    def is_on_cooldown(self) -> bool:
        """Verifica se waypoint está em cooldown."""
        if not self.last_used or self.cooldown_time <= 0:
            return False
        return (time.time() - self.last_used) < self.cooldown_time
    
    @property
    def region_bounds(self) -> Tuple[int, int, int, int]:
        """Retorna bounds da região (x1, y1, x2, y2)."""
        half_width = self.region_width // 2
        half_height = self.region_height // 2
        return (
            self.x - half_width,
            self.y - half_height,
            self.x + half_width,
            self.y + half_height
        )
    
    def record_usage(self, success: bool):
        """Registra uso do waypoint."""
        self.usage_count += 1
        if success:
            self.success_count += 1
        self.last_used = time.time()
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte waypoint para dicionário."""
        data = asdict(self)
        data['waypoint_type'] = self.waypoint_type.value
        data['priority'] = self.priority.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BattleWaypoint':
        """Cria waypoint a partir de dicionário."""
        data = data.copy()
        data['waypoint_type'] = WaypointType(data['waypoint_type'])
        data['priority'] = WaypointPriority(data['priority'])
        return cls(**data)


class WaypointManager:
    """
    Gerenciador central de waypoints para batalhas.
    """
    
    def __init__(self, waypoints_file: str = "waypoints/waypoints.json"):
        self.logger = get_logger('WaypointManager')
        self.waypoints_file = Path(waypoints_file)
        
        # Armazenamento de waypoints
        self.waypoints: Dict[str, BattleWaypoint] = {}
        
        # Cache de consultas
        self._sorted_cache: Optional[List[BattleWaypoint]] = None
        self._cache_dirty = True
        
        # Estatísticas
        self.total_waypoints_created = 0
        self.total_executions = 0
        self.total_successes = 0
        
        # Carregar waypoints existentes
        self._load_waypoints()
        
        self.logger.info(f"WaypointManager inicializado com {len(self.waypoints)} waypoints")
    
    def create_waypoint(self, name: str, x: int, y: int, 
                       waypoint_type: WaypointType = WaypointType.BATTLE,
                       priority: WaypointPriority = WaypointPriority.NORMAL,
                       battle_config: Dict[str, Any] = None,
                       **kwargs) -> BattleWaypoint:
        """
        Cria um novo waypoint.
        
        Args:
            name: Nome do waypoint
            x, y: Coordenadas do waypoint
            waypoint_type: Tipo do waypoint
            priority: Prioridade do waypoint
            battle_config: Configuração de batalha
            **kwargs: Parâmetros adicionais
        
        Returns:
            BattleWaypoint criado
        """
        try:
            # Gerar ID único
            waypoint_id = str(uuid.uuid4())
            
            # Configuração padrão de batalha
            if battle_config is None:
                battle_config = {
                    'auto_battle': True,
                    'flee_on_low_hp': True,
                    'use_items': True,
                    'max_battle_time': 60.0
                }
            
            # Criar waypoint
            waypoint = BattleWaypoint(
                id=waypoint_id,
                name=name,
                x=x,
                y=y,
                waypoint_type=waypoint_type,
                priority=priority,
                battle_config=battle_config,
                created_at=time.time(),
                **kwargs
            )
            
            # Adicionar ao gerenciador
            self.waypoints[waypoint_id] = waypoint
            self.total_waypoints_created += 1
            self._invalidate_cache()
            
            self.logger.info(f"Waypoint criado: {name} ({waypoint_id})")
            
            # Salvar automaticamente
            self._save_waypoints()
            
            return waypoint
            
        except Exception as e:
            self.logger.error(f"Erro ao criar waypoint: {e}")
            raise
    
    def get_waypoint(self, waypoint_id: str) -> Optional[BattleWaypoint]:
        """Busca waypoint por ID."""
        return self.waypoints.get(waypoint_id)
    
    def find_waypoints_by_name(self, name: str) -> List[BattleWaypoint]:
        """Busca waypoints por nome (busca parcial)."""
        name_lower = name.lower()
        return [wp for wp in self.waypoints.values() 
                if name_lower in wp.name.lower()]
    
    def get_waypoints_by_type(self, waypoint_type: WaypointType) -> List[BattleWaypoint]:
        """Retorna waypoints de um tipo específico."""
        return [wp for wp in self.waypoints.values() 
                if wp.waypoint_type == waypoint_type]
    
    def get_waypoints_by_priority(self, priority: WaypointPriority) -> List[BattleWaypoint]:
        """Retorna waypoints de uma prioridade específica."""
        return [wp for wp in self.waypoints.values() 
                if wp.priority == priority]
    
    def get_waypoints_in_region(self, x: int, y: int, radius: int) -> List[BattleWaypoint]:
        """
        Retorna waypoints dentro de uma região circular.
        
        Args:
            x, y: Centro da região
            radius: Raio da região
        
        Returns:
            Lista de waypoints na região
        """
        waypoints_in_region = []
        
        for waypoint in self.waypoints.values():
            distance = ((waypoint.x - x) ** 2 + (waypoint.y - y) ** 2) ** 0.5
            if distance <= radius:
                waypoints_in_region.append(waypoint)
        
        return waypoints_in_region
    
    def get_closest_waypoint(self, x: int, y: int, 
                           waypoint_type: Optional[WaypointType] = None,
                           enabled_only: bool = True) -> Optional[BattleWaypoint]:
        """
        Encontra o waypoint mais próximo de uma posição.
        
        Args:
            x, y: Posição de referência
            waypoint_type: Filtrar por tipo (opcional)
            enabled_only: Considerar apenas waypoints habilitados
        
        Returns:
            Waypoint mais próximo ou None
        """
        candidates = self.waypoints.values()
        
        # Aplicar filtros
        if enabled_only:
            candidates = [wp for wp in candidates if wp.enabled]
        
        if waypoint_type:
            candidates = [wp for wp in candidates if wp.waypoint_type == waypoint_type]
        
        if not candidates:
            return None
        
        # Encontrar o mais próximo
        closest_waypoint = None
        min_distance = float('inf')
        
        for waypoint in candidates:
            distance = ((waypoint.x - x) ** 2 + (waypoint.y - y) ** 2) ** 0.5
            if distance < min_distance:
                min_distance = distance
                closest_waypoint = waypoint
        
        return closest_waypoint
    
    def get_sorted_waypoints(self, sort_by: str = "priority") -> List[BattleWaypoint]:
        """
        Retorna waypoints ordenados.
        
        Args:
            sort_by: Campo para ordenação (priority, usage_count, success_rate, etc.)
        
        Returns:
            Lista ordenada de waypoints
        """
        if not self._cache_dirty and self._sorted_cache:
            return self._sorted_cache
        
        waypoints = list(self.waypoints.values())
        
        # Ordenar por critério especificado
        if sort_by == "priority":
            waypoints.sort(key=lambda wp: wp.priority.value, reverse=True)
        elif sort_by == "usage_count":
            waypoints.sort(key=lambda wp: wp.usage_count, reverse=True)
        elif sort_by == "success_rate":
            waypoints.sort(key=lambda wp: wp.success_rate, reverse=True)
        elif sort_by == "created_at":
            waypoints.sort(key=lambda wp: wp.created_at, reverse=True)
        elif sort_by == "name":
            waypoints.sort(key=lambda wp: wp.name.lower())
        
        # Cache resultado
        self._sorted_cache = waypoints
        self._cache_dirty = False
        
        return waypoints
    
    def update_waypoint(self, waypoint_id: str, **updates) -> bool:
        """
        Atualiza propriedades de um waypoint.
        
        Args:
            waypoint_id: ID do waypoint
            **updates: Campos a atualizar
        
        Returns:
            True se atualizado com sucesso
        """
        try:
            waypoint = self.waypoints.get(waypoint_id)
            if not waypoint:
                self.logger.warning(f"Waypoint não encontrado: {waypoint_id}")
                return False
            
            # Atualizar campos válidos
            valid_fields = [
                'name', 'x', 'y', 'waypoint_type', 'priority', 'battle_config',
                'enabled', 'auto_detect', 'region_width', 'region_height',
                'cooldown_time', 'max_attempts', 'timeout_seconds',
                'prerequisites', 'skip_conditions'
            ]
            
            for field, value in updates.items():
                if field in valid_fields and hasattr(waypoint, field):
                    setattr(waypoint, field, value)
            
            self._invalidate_cache()
            self._save_waypoints()
            
            self.logger.info(f"Waypoint atualizado: {waypoint_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao atualizar waypoint: {e}")
            return False
    
    def delete_waypoint(self, waypoint_id: str) -> bool:
        """
        Remove um waypoint.
        
        Args:
            waypoint_id: ID do waypoint
        
        Returns:
            True se removido com sucesso
        """
        try:
            if waypoint_id not in self.waypoints:
                self.logger.warning(f"Waypoint não encontrado: {waypoint_id}")
                return False
            
            waypoint = self.waypoints.pop(waypoint_id)
            self._invalidate_cache()
            self._save_waypoints()
            
            self.logger.info(f"Waypoint removido: {waypoint.name} ({waypoint_id})")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao remover waypoint: {e}")
            return False
    
    def record_waypoint_execution(self, waypoint_id: str, success: bool):
        """
        Registra execução de um waypoint.
        
        Args:
            waypoint_id: ID do waypoint
            success: Se execução foi bem-sucedida
        """
        try:
            waypoint = self.waypoints.get(waypoint_id)
            if not waypoint:
                return
            
            waypoint.record_usage(success)
            self.total_executions += 1
            if success:
                self.total_successes += 1
            
            self._invalidate_cache()
            
            # Salvar estatísticas periodicamente
            if self.total_executions % 10 == 0:
                self._save_waypoints()
            
        except Exception as e:
            self.logger.error(f"Erro ao registrar execução: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas gerais do sistema."""
        enabled_waypoints = sum(1 for wp in self.waypoints.values() if wp.enabled)
        
        # Estatísticas por tipo
        type_stats = {}
        for waypoint_type in WaypointType:
            waypoints_of_type = self.get_waypoints_by_type(waypoint_type)
            type_stats[waypoint_type.value] = {
                'count': len(waypoints_of_type),
                'enabled': sum(1 for wp in waypoints_of_type if wp.enabled),
                'avg_success_rate': sum(wp.success_rate for wp in waypoints_of_type) / len(waypoints_of_type) if waypoints_of_type else 0.0
            }
        
        return {
            'total_waypoints': len(self.waypoints),
            'enabled_waypoints': enabled_waypoints,
            'total_executions': self.total_executions,
            'total_successes': self.total_successes,
            'overall_success_rate': self.total_successes / self.total_executions if self.total_executions > 0 else 0.0,
            'by_type': type_stats,
            'most_used': self._get_most_used_waypoint(),
            'best_performing': self._get_best_performing_waypoint()
        }
    
    def _get_most_used_waypoint(self) -> Optional[Dict[str, Any]]:
        """Retorna waypoint mais usado."""
        if not self.waypoints:
            return None
        
        most_used = max(self.waypoints.values(), key=lambda wp: wp.usage_count)
        if most_used.usage_count == 0:
            return None
        
        return {
            'id': most_used.id,
            'name': most_used.name,
            'usage_count': most_used.usage_count
        }
    
    def _get_best_performing_waypoint(self) -> Optional[Dict[str, Any]]:
        """Retorna waypoint com melhor performance."""
        if not self.waypoints:
            return None
        
        valid_waypoints = [wp for wp in self.waypoints.values() if wp.usage_count >= 5]
        if not valid_waypoints:
            return None
        
        best_performing = max(valid_waypoints, key=lambda wp: wp.success_rate)
        
        return {
            'id': best_performing.id,
            'name': best_performing.name,
            'success_rate': best_performing.success_rate
        }
    
    def _invalidate_cache(self):
        """Invalida cache de waypoints ordenados."""
        self._cache_dirty = True
        self._sorted_cache = None
    
    def _load_waypoints(self):
        """Carrega waypoints do arquivo."""
        try:
            if not self.waypoints_file.exists():
                self.logger.info("Arquivo de waypoints não encontrado, criando novo")
                self.waypoints_file.parent.mkdir(parents=True, exist_ok=True)
                return
            
            with open(self.waypoints_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            waypoints_data = data.get('waypoints', {})
            for waypoint_id, waypoint_dict in waypoints_data.items():
                try:
                    waypoint = BattleWaypoint.from_dict(waypoint_dict)
                    self.waypoints[waypoint_id] = waypoint
                except Exception as e:
                    self.logger.error(f"Erro ao carregar waypoint {waypoint_id}: {e}")
            
            # Carregar estatísticas
            stats = data.get('statistics', {})
            self.total_waypoints_created = stats.get('total_waypoints_created', 0)
            self.total_executions = stats.get('total_executions', 0)
            self.total_successes = stats.get('total_successes', 0)
            
            self.logger.info(f"Carregados {len(self.waypoints)} waypoints")
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar waypoints: {e}")
    
    def _save_waypoints(self):
        """Salva waypoints no arquivo."""
        try:
            # Preparar dados para salvar
            waypoints_data = {}
            for waypoint_id, waypoint in self.waypoints.items():
                waypoints_data[waypoint_id] = waypoint.to_dict()
            
            data = {
                'waypoints': waypoints_data,
                'statistics': {
                    'total_waypoints_created': self.total_waypoints_created,
                    'total_executions': self.total_executions,
                    'total_successes': self.total_successes,
                    'last_saved': time.time()
                },
                'metadata': {
                    'version': '1.0',
                    'created_by': 'WaypointManager'
                }
            }
            
            # Garantir que diretório existe
            self.waypoints_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Salvar arquivo
            with open(self.waypoints_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.debug("Waypoints salvos com sucesso")
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar waypoints: {e}")
    
    def export_waypoints(self, export_path: str) -> bool:
        """
        Exporta waypoints para arquivo externo.
        
        Args:
            export_path: Caminho do arquivo de exportação
        
        Returns:
            True se exportado com sucesso
        """
        try:
            export_data = {
                'waypoints': [wp.to_dict() for wp in self.waypoints.values()],
                'statistics': self.get_statistics(),
                'export_timestamp': time.time(),
                'export_version': '1.0'
            }
            
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Waypoints exportados para: {export_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao exportar waypoints: {e}")
            return False
    
    def import_waypoints(self, import_path: str, merge: bool = True) -> bool:
        """
        Importa waypoints de arquivo externo.
        
        Args:
            import_path: Caminho do arquivo de importação
            merge: Se True, mescla com waypoints existentes
        
        Returns:
            True se importado com sucesso
        """
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            waypoints_data = data.get('waypoints', [])
            
            if not merge:
                self.waypoints.clear()
            
            imported_count = 0
            for waypoint_dict in waypoints_data:
                try:
                    waypoint = BattleWaypoint.from_dict(waypoint_dict)
                    
                    # Gerar novo ID se já existe
                    if waypoint.id in self.waypoints and merge:
                        waypoint.id = str(uuid.uuid4())
                    
                    self.waypoints[waypoint.id] = waypoint
                    imported_count += 1
                    
                except Exception as e:
                    self.logger.error(f"Erro ao importar waypoint: {e}")
            
            self._invalidate_cache()
            self._save_waypoints()
            
            self.logger.info(f"Importados {imported_count} waypoints")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao importar waypoints: {e}")
            return False