"""
Simple Area Selector
====================

Seletor de áreas simplificado para uso no menu.
"""

import logging
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from gm_detection_v2.core.entities.detection_area import DetectionRegion, AreaType, Bounds, MonitorType


class SimpleAreaSelector:
    """Seletor de áreas simplificado para configuração via menu."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.SimpleAreaSelector")
        self._predefined_areas = self._create_predefined_areas()
        self._custom_areas = {}
        
        # Arquivo de persistência
        self._persistence_file = Path("config/custom_areas.json")
        
        # Carregar áreas customizadas salvas
        self._load_custom_areas()
    
    def _create_predefined_areas(self) -> Dict[str, DetectionRegion]:
        """Cria áreas predefinidas comuns."""
        areas = {}
        
        # Área de chat principal
        areas["chat_main"] = DetectionRegion(
            id="chat_main",
            name="Chat Principal",
            area_type=AreaType.CHAT,
            bounds=Bounds(x=20, y=500, width=500, height=150),
            enabled=True,
            priority=1,
            config={"description": "Área principal do chat do jogo"}
        )
        
        # Área de chat secundária (mensagens do sistema)
        areas["chat_system"] = DetectionRegion(
            id="chat_system", 
            name="Chat do Sistema",
            area_type=AreaType.CHAT,
            bounds=Bounds(x=20, y=300, width=400, height=100),
            enabled=False,
            priority=2,
            config={"description": "Mensagens do sistema e avisos"}
        )
        
        # Lista de jogadores
        areas["player_list"] = DetectionRegion(
            id="player_list",
            name="Lista de Jogadores",
            area_type=AreaType.PLAYER_LIST,
            bounds=Bounds(x=1200, y=100, width=300, height=400),
            enabled=True,
            priority=1,
            config={"description": "Lista de jogadores online"}
        )
        
        # Área visual principal (onde aparecem os players)
        areas["game_visual"] = DetectionRegion(
            id="game_visual",
            name="Área Visual do Jogo",
            area_type=AreaType.VISUAL,
            bounds=Bounds(x=200, y=150, width=800, height=600),
            enabled=True,
            priority=1,
            config={"description": "Área principal do jogo para detecção visual"}
        )
        
        # Inventário
        areas["inventory"] = DetectionRegion(
            id="inventory",
            name="Inventário",
            area_type=AreaType.INVENTORY,
            bounds=Bounds(x=800, y=400, width=300, height=300),
            enabled=False,
            priority=2,
            config={"description": "Área do inventário do jogador"}
        )
        
        # Mini mapa
        areas["minimap"] = DetectionRegion(
            id="minimap",
            name="Mini Mapa",
            area_type=AreaType.MINIMAP,
            bounds=Bounds(x=1400, y=50, width=200, height=200),
            enabled=False,
            priority=3,
            config={"description": "Mini mapa para detecção de movimento"}
        )
        
        return areas
    
    def _load_custom_areas(self):
        """Carrega áreas customizadas do arquivo de persistência."""
        try:
            if not self._persistence_file.exists():
                self.logger.debug("Arquivo de áreas customizadas não existe ainda")
                return
            
            with open(self._persistence_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            loaded_count = 0
            for area_id, area_data in data.get('custom_areas', {}).items():
                try:
                    # Reconstituir bounds
                    bounds = None
                    if area_data.get('bounds'):
                        bounds_data = area_data['bounds']
                        bounds = Bounds(
                            x=bounds_data['x'],
                            y=bounds_data['y'],
                            width=bounds_data['width'],
                            height=bounds_data['height']
                        )
                    
                    # Reconstituir área
                    area = DetectionRegion(
                        id=area_data['id'],
                        name=area_data['name'],
                        area_type=AreaType(area_data['area_type']),
                        bounds=bounds,
                        monitor=MonitorType(area_data.get('monitor', 'primary')),
                        enabled=area_data.get('enabled', True),
                        priority=area_data.get('priority', 1),
                        config=area_data.get('config', {})
                    )
                    
                    self._custom_areas[area_id] = area
                    loaded_count += 1
                    
                except Exception as e:
                    self.logger.error(f"Erro ao carregar área {area_id}: {e}")
            
            if loaded_count > 0:
                self.logger.info(f"Carregadas {loaded_count} áreas customizadas do arquivo")
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar áreas customizadas: {e}")
    
    def _save_custom_areas(self):
        """Salva áreas customizadas no arquivo de persistência."""
        try:
            # Criar diretório se necessário
            self._persistence_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Preparar dados para serialização
            data = {
                'custom_areas': {}
            }
            
            for area_id, area in self._custom_areas.items():
                # Serializar bounds
                bounds_data = None
                if area.bounds:
                    bounds_data = {
                        'x': area.bounds.x,
                        'y': area.bounds.y,
                        'width': area.bounds.width,
                        'height': area.bounds.height
                    }
                
                # Serializar área
                data['custom_areas'][area_id] = {
                    'id': area.id,
                    'name': area.name,
                    'area_type': area.area_type.value,
                    'bounds': bounds_data,
                    'monitor': area.monitor.value,
                    'enabled': area.enabled,
                    'priority': area.priority,
                    'config': area.config
                }
            
            # Salvar arquivo
            with open(self._persistence_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Salvas {len(self._custom_areas)} áreas customizadas no arquivo")
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar áreas customizadas: {e}")
    
    def get_all_areas(self) -> Dict[str, DetectionRegion]:
        """Retorna todas as áreas (predefinidas + customizadas)."""
        all_areas = self._predefined_areas.copy()
        all_areas.update(self._custom_areas)
        return all_areas
    
    def get_enabled_areas(self) -> Dict[str, DetectionRegion]:
        """Retorna apenas áreas habilitadas."""
        all_areas = self.get_all_areas()
        return {k: v for k, v in all_areas.items() if v.enabled}
    
    def get_areas_by_type(self, area_type: AreaType) -> Dict[str, DetectionRegion]:
        """Retorna áreas de um tipo específico."""
        all_areas = self.get_all_areas()
        return {k: v for k, v in all_areas.items() if v.area_type == area_type}
    
    def toggle_area(self, area_id: str) -> bool:
        """Liga/desliga uma área."""
        all_areas = self.get_all_areas()
        
        if area_id not in all_areas:
            return False
        
        area = all_areas[area_id]
        
        # Como DetectionRegion é frozen, preciso criar uma nova instância
        new_area = DetectionRegion(
            id=area.id,
            name=area.name,
            area_type=area.area_type,
            bounds=area.bounds,
            monitor=area.monitor,
            enabled=not area.enabled,  # Toggle
            priority=area.priority,
            config=area.config,
            created_at=area.created_at
        )
        
        # Atualizar na lista apropriada
        if area_id in self._predefined_areas:
            self._predefined_areas[area_id] = new_area
        else:
            self._custom_areas[area_id] = new_area
        
        self.logger.info(f"Area {area_id} {'enabled' if new_area.enabled else 'disabled'}")
        return True
    
    def create_custom_area(self, name: str, area_type: AreaType, x: int, y: int, width: int, height: int) -> Optional[DetectionRegion]:
        """Cria uma área customizada."""
        try:
            # Validar coordenadas
            if width <= 0 or height <= 0:
                self.logger.error("Width and height must be positive")
                return None
            
            if x < 0 or y < 0:
                self.logger.error("Coordinates must be non-negative")
                return None
            
            # Criar área
            area_id = f"custom_{name.lower().replace(' ', '_')}"
            bounds = Bounds(x=x, y=y, width=width, height=height)
            
            custom_area = DetectionRegion(
                id=area_id,
                name=name,
                area_type=area_type,
                bounds=bounds,
                enabled=True,
                priority=1,
                config={"description": f"Área customizada: {name}", "custom": True}
            )
            
            self._custom_areas[area_id] = custom_area
            self.logger.info(f"Custom area created: {name}")
            
            # Salvar no arquivo
            self._save_custom_areas()
            
            return custom_area
            
        except Exception as e:
            self.logger.error(f"Error creating custom area: {e}")
            return None
    
    def delete_custom_area(self, area_id: str) -> bool:
        """Remove uma área customizada."""
        if area_id in self._custom_areas:
            del self._custom_areas[area_id]
            self.logger.info(f"Custom area deleted: {area_id}")
            
            # Salvar no arquivo
            self._save_custom_areas()
            
            return True
        return False
    
    def save_custom_area(self, region: DetectionRegion) -> bool:
        """Salva uma área customizada no sistema."""
        try:
            # Verificar se já existe uma área com o mesmo ID
            if region.id in self._custom_areas:
                # Atualizar área existente
                self._custom_areas[region.id] = region
                self.logger.info(f"Updated existing custom area: {region.id}")
            else:
                # Adicionar nova área
                self._custom_areas[region.id] = region
                self.logger.info(f"Added new custom area: {region.id}")
            
            # Salvar no arquivo para persistir entre instâncias
            self._save_custom_areas()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving custom area {region.id}: {e}")
            return False
    
    def get_area_info(self, area_id: str) -> Optional[Dict[str, Any]]:
        """Retorna informações detalhadas de uma área."""
        all_areas = self.get_all_areas()
        
        if area_id not in all_areas:
            return None
        
        area = all_areas[area_id]
        
        return {
            "id": area.id,
            "name": area.name,
            "type": area.area_type.value,
            "enabled": area.enabled,
            "priority": area.priority,
            "bounds": {
                "x": area.bounds.x if area.bounds else 0,
                "y": area.bounds.y if area.bounds else 0,
                "width": area.bounds.width if area.bounds else 0,
                "height": area.bounds.height if area.bounds else 0,
            },
            "area_pixels": area.bounds.area if area.bounds else 0,
            "monitor": area.monitor.value,
            "is_custom": area_id in self._custom_areas,
            "description": area.config.get("description", ""),
            "created_at": area.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas das áreas."""
        all_areas = self.get_all_areas()
        enabled_areas = self.get_enabled_areas()
        
        # Estatísticas por tipo
        by_type = {}
        for area_type in AreaType:
            type_areas = self.get_areas_by_type(area_type)
            enabled_count = sum(1 for area in type_areas.values() if area.enabled)
            
            by_type[area_type.value] = {
                "total": len(type_areas),
                "enabled": enabled_count,
                "disabled": len(type_areas) - enabled_count
            }
        
        # Cobertura total
        total_coverage = 0
        for area in enabled_areas.values():
            if area.bounds:
                total_coverage += area.bounds.area
        
        return {
            "total_areas": len(all_areas),
            "enabled_areas": len(enabled_areas),
            "disabled_areas": len(all_areas) - len(enabled_areas),
            "predefined_areas": len(self._predefined_areas),
            "custom_areas": len(self._custom_areas),
            "by_type": by_type,
            "total_coverage_pixels": total_coverage
        }
    
    def export_configuration(self) -> Dict[str, Any]:
        """Exporta configuração atual das áreas."""
        all_areas = self.get_all_areas()
        
        export_data = {
            "areas": {},
            "metadata": {
                "total_areas": len(all_areas),
                "export_timestamp": "now"
            }
        }
        
        for area_id, area in all_areas.items():
            export_data["areas"][area_id] = {
                "name": area.name,
                "type": area.area_type.value,
                "enabled": area.enabled,
                "priority": area.priority,
                "bounds": area.bounds.to_dict() if area.bounds else None,
                "monitor": area.monitor.value,
                "config": area.config
            }
        
        return export_data
    
    def load_configuration(self, config_data: Dict[str, Any]) -> bool:
        """Carrega configuração de áreas."""
        try:
            areas_data = config_data.get("areas", {})
            
            for area_id, area_config in areas_data.items():
                # Criar bounds se existir
                bounds = None
                if area_config.get("bounds"):
                    bounds = Bounds.from_dict(area_config["bounds"])
                
                # Criar área
                area = DetectionRegion(
                    id=area_id,
                    name=area_config["name"],
                    area_type=AreaType(area_config["type"]),
                    bounds=bounds,
                    monitor=MonitorType(area_config.get("monitor", "primary")),
                    enabled=area_config["enabled"],
                    priority=area_config.get("priority", 1),
                    config=area_config.get("config", {})
                )
                
                # Decidir se é customizada ou predefinida
                if area_id in self._predefined_areas:
                    self._predefined_areas[area_id] = area
                else:
                    self._custom_areas[area_id] = area
            
            self.logger.info(f"Loaded configuration with {len(areas_data)} areas")
            return True
            
        except Exception as e:
            self.logger.error(f"Error loading configuration: {e}")
            return False
    
    def reset_to_defaults(self) -> None:
        """Restaura áreas para configuração padrão."""
        self._custom_areas.clear()
        self._predefined_areas = self._create_predefined_areas()
        
        # Salvar arquivo vazio (remove áreas customizadas)
        self._save_custom_areas()
        
        self.logger.info("Areas reset to defaults")
    
    def validate_area_bounds(self, bounds: Bounds) -> List[str]:
        """Valida se bounds de uma área são válidos."""
        issues = []
        
        if bounds.width <= 0 or bounds.height <= 0:
            issues.append("Width and height must be positive")
        
        if bounds.x < 0 or bounds.y < 0:
            issues.append("Coordinates must be non-negative")
        
        # Verificar se está dentro de limites razoáveis de tela
        if bounds.x > 3840 or bounds.y > 2160:  # 4K
            issues.append("Coordinates seem too large (beyond 4K screen)")
        
        if bounds.area < 100:
            issues.append("Area too small (minimum 100 pixels)")
        
        if bounds.area > 2000000:  # ~1400x1400
            issues.append("Area too large (maximum ~2M pixels)")
        
        return issues