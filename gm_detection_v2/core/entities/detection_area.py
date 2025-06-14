"""
Detection Area Entities
======================

Entidades para representar áreas e regiões de detecção.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Tuple, Any
import uuid


class AreaType(Enum):
    """Tipos de área de detecção."""
    CHAT = "chat"
    VISUAL = "visual"
    GAME_AREA = "game_area"
    PLAYER_LIST = "player_list"
    INVENTORY = "inventory"
    MINIMAP = "minimap"
    STATUS_BAR = "status_bar"


class MonitorType(Enum):
    """Tipos de monitor."""
    PRIMARY = "primary"
    SECONDARY = "secondary"
    GAME_WINDOW = "game_window"


@dataclass(frozen=True)
class Bounds:
    """Delimitação retangular de uma área."""
    x: int
    y: int
    width: int
    height: int
    
    def __post_init__(self):
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Width and height must be positive")
    
    @property
    def right(self) -> int:
        """Coordenada X direita."""
        return self.x + self.width
    
    @property
    def bottom(self) -> int:
        """Coordenada Y inferior."""
        return self.y + self.height
    
    @property
    def center(self) -> Tuple[int, int]:
        """Centro da área."""
        return (self.x + self.width // 2, self.y + self.height // 2)
    
    @property
    def area(self) -> int:
        """Tamanho da área em pixels."""
        return self.width * self.height
    
    def contains_point(self, x: int, y: int) -> bool:
        """Verifica se um ponto está dentro da área."""
        return self.x <= x < self.right and self.y <= y < self.bottom
    
    def intersects(self, other: 'Bounds') -> bool:
        """Verifica se intercepta com outra área."""
        return not (self.right <= other.x or 
                   self.x >= other.right or 
                   self.bottom <= other.y or 
                   self.y >= other.bottom)
    
    def intersection(self, other: 'Bounds') -> Optional['Bounds']:
        """Retorna interseção com outra área."""
        if not self.intersects(other):
            return None
        
        x = max(self.x, other.x)
        y = max(self.y, other.y)
        right = min(self.right, other.right)
        bottom = min(self.bottom, other.bottom)
        
        return Bounds(x, y, right - x, bottom - y)
    
    def expand(self, margin: int) -> 'Bounds':
        """Expande a área com margem."""
        return Bounds(
            max(0, self.x - margin),
            max(0, self.y - margin),
            self.width + 2 * margin,
            self.height + 2 * margin
        )
    
    def scale(self, factor: float) -> 'Bounds':
        """Escala a área por um fator."""
        center_x, center_y = self.center
        new_width = int(self.width * factor)
        new_height = int(self.height * factor)
        
        return Bounds(
            center_x - new_width // 2,
            center_y - new_height // 2,
            new_width,
            new_height
        )
    
    def to_dict(self) -> Dict[str, int]:
        """Converte para dicionário."""
        return {
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, int]) -> 'Bounds':
        """Cria instância a partir de dicionário."""
        return cls(
            x=data["x"],
            y=data["y"],
            width=data["width"],
            height=data["height"]
        )


@dataclass(frozen=True)
class DetectionRegion:
    """Região específica para detecção de GM."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    area_type: AreaType = AreaType.VISUAL
    bounds: Optional[Bounds] = None
    monitor: MonitorType = MonitorType.PRIMARY
    enabled: bool = True
    priority: int = 1
    config: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        if self.priority < 1:
            raise ValueError("Priority must be positive")
    
    @property
    def cache_key(self) -> str:
        """Chave para cache baseada na região."""
        if self.bounds:
            return f"{self.area_type.value}_{self.bounds.x}_{self.bounds.y}_{self.bounds.width}_{self.bounds.height}"
        return f"{self.area_type.value}_{self.name}_{self.id[:8]}"
    
    @property
    def is_valid(self) -> bool:
        """Verifica se a região é válida."""
        return self.enabled and self.bounds is not None and self.bounds.area > 0
    
    def with_bounds(self, bounds: Bounds) -> 'DetectionRegion':
        """Retorna nova instância com bounds alterados."""
        return DetectionRegion(
            id=self.id,
            name=self.name,
            area_type=self.area_type,
            bounds=bounds,
            monitor=self.monitor,
            enabled=self.enabled,
            priority=self.priority,
            config=self.config.copy(),
            created_at=self.created_at
        )
    
    def with_config(self, config: Dict[str, Any]) -> 'DetectionRegion':
        """Retorna nova instância com configuração alterada."""
        new_config = self.config.copy()
        new_config.update(config)
        
        return DetectionRegion(
            id=self.id,
            name=self.name,
            area_type=self.area_type,
            bounds=self.bounds,
            monitor=self.monitor,
            enabled=self.enabled,
            priority=self.priority,
            config=new_config,
            created_at=self.created_at
        )
    
    def disable(self) -> 'DetectionRegion':
        """Retorna nova instância desabilitada."""
        return DetectionRegion(
            id=self.id,
            name=self.name,
            area_type=self.area_type,
            bounds=self.bounds,
            monitor=self.monitor,
            enabled=False,
            priority=self.priority,
            config=self.config.copy(),
            created_at=self.created_at
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "id": self.id,
            "name": self.name,
            "area_type": self.area_type.value,
            "bounds": self.bounds.to_dict() if self.bounds else None,
            "monitor": self.monitor.value,
            "enabled": self.enabled,
            "priority": self.priority,
            "config": self.config,
            "created_at": self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DetectionRegion':
        """Cria instância a partir de dicionário."""
        bounds = None
        if data.get("bounds"):
            bounds = Bounds.from_dict(data["bounds"])
        
        return cls(
            id=data["id"],
            name=data["name"],
            area_type=AreaType(data["area_type"]),
            bounds=bounds,
            monitor=MonitorType(data["monitor"]),
            enabled=data["enabled"],
            priority=data["priority"],
            config=data["config"],
            created_at=datetime.fromisoformat(data["created_at"])
        )


@dataclass(frozen=True)
class AreaProfile:
    """Perfil de áreas para diferentes contextos de jogo."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    regions: List[DetectionRegion] = field(default_factory=list)
    game_resolution: Optional[Tuple[int, int]] = None
    created_at: datetime = field(default_factory=datetime.now)
    active: bool = True
    
    @property
    def enabled_regions(self) -> List[DetectionRegion]:
        """Retorna apenas regiões habilitadas."""
        return [r for r in self.regions if r.enabled and r.is_valid]
    
    @property
    def regions_by_type(self) -> Dict[AreaType, List[DetectionRegion]]:
        """Agrupa regiões por tipo."""
        grouped = {}
        for region in self.enabled_regions:
            if region.area_type not in grouped:
                grouped[region.area_type] = []
            grouped[region.area_type].append(region)
        
        # Ordenar por prioridade
        for area_type in grouped:
            grouped[area_type].sort(key=lambda r: r.priority, reverse=True)
        
        return grouped
    
    def get_regions_by_type(self, area_type: AreaType) -> List[DetectionRegion]:
        """Obtém regiões de um tipo específico."""
        return self.regions_by_type.get(area_type, [])
    
    def add_region(self, region: DetectionRegion) -> 'AreaProfile':
        """Adiciona região ao perfil."""
        new_regions = list(self.regions) + [region]
        return AreaProfile(
            id=self.id,
            name=self.name,
            description=self.description,
            regions=new_regions,
            game_resolution=self.game_resolution,
            created_at=self.created_at,
            active=self.active
        )
    
    def remove_region(self, region_id: str) -> 'AreaProfile':
        """Remove região do perfil."""
        new_regions = [r for r in self.regions if r.id != region_id]
        return AreaProfile(
            id=self.id,
            name=self.name,
            description=self.description,
            regions=new_regions,
            game_resolution=self.game_resolution,
            created_at=self.created_at,
            active=self.active
        )
    
    def update_region(self, region_id: str, updated_region: DetectionRegion) -> 'AreaProfile':
        """Atualiza região específica."""
        new_regions = [
            updated_region if r.id == region_id else r
            for r in self.regions
        ]
        return AreaProfile(
            id=self.id,
            name=self.name,
            description=self.description,
            regions=new_regions,
            game_resolution=self.game_resolution,
            created_at=self.created_at,
            active=self.active
        )
