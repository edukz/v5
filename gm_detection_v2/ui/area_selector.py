"""
Area Selector UI
================

Interface para seleção e definição de áreas de detecção.
"""

import logging
from typing import Dict, List, Optional, Any, Callable
import asyncio

from gm_detection_v2.core.entities.detection_area import DetectionRegion


class AreaSelectorUI:
    """Interface básica para seleção de áreas de detecção."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.logger = logging.getLogger(f"{__name__}.AreaSelectorUI")
        
        # Áreas definidas
        self._defined_areas: Dict[str, DetectionRegion] = {}
        
        # Callbacks
        self._on_area_selected: Optional[Callable] = None
        self._on_area_created: Optional[Callable] = None
        self._on_area_deleted: Optional[Callable] = None
        
        # Estado
        self._active = False
        
        # Configurações padrão
        self._default_config = {
            "allow_overlap": False,
            "min_area_size": 50,
            "max_areas": 10,
            "default_area_type": "chat"
        }
        
        self._apply_config()
    
    def _apply_config(self) -> None:
        """Aplica configuração mesclando com padrões."""
        self._current_config = {**self._default_config, **self.config}
    
    def set_callbacks(self, 
                     on_area_selected: Optional[Callable] = None,
                     on_area_created: Optional[Callable] = None,
                     on_area_deleted: Optional[Callable] = None) -> None:
        """Define callbacks para eventos de área."""
        self._on_area_selected = on_area_selected
        self._on_area_created = on_area_created
        self._on_area_deleted = on_area_deleted
    
    async def create_area_interactive(self, area_name: str, area_type: str = None) -> Optional[DetectionRegion]:
        """Cria uma área de forma interativa."""
        try:
            if area_type is None:
                area_type = self._current_config["default_area_type"]
            
            self.logger.info(f"Starting interactive area creation for: {area_name}")
            
            # Simular seleção interativa (em implementação real seria com GUI)
            print(f"\n🎯 Criando área: {area_name}")
            print("📍 Instruções:")
            print("1. Posicione o mouse no canto superior esquerdo da área")
            print("2. Pressione ENTER para confirmar o primeiro ponto")
            print("3. Posicione o mouse no canto inferior direito")
            print("4. Pressione ENTER para confirmar o segundo ponto")
            
            # Aguardar entrada do usuário (simulado)
            input("Pressione ENTER para definir o primeiro ponto...")
            
            # Simular captura de coordenadas (em implementação real pegaria posição do mouse)
            x1, y1 = await self._get_mouse_position()
            print(f"Primeiro ponto: ({x1}, {y1})")
            
            input("Pressione ENTER para definir o segundo ponto...")
            x2, y2 = await self._get_mouse_position()
            print(f"Segundo ponto: ({x2}, {y2})")
            
            # Validar área
            if not self._validate_area_coordinates(x1, y1, x2, y2):
                print("❌ Área inválida! Coordenadas incorretas.")
                return None
            
            # Criar região
            area = DetectionRegion(
                name=area_name,
                x=min(x1, x2),
                y=min(y1, y2),
                width=abs(x2 - x1),
                height=abs(y2 - y1),
                type=area_type
            )
            
            # Verificar sobreposição se não permitida
            if not self._current_config["allow_overlap"] and self._check_overlap(area):
                print("❌ Área sobrepõe com área existente!")
                return None
            
            # Adicionar à lista
            self._defined_areas[area_name] = area
            
            print(f"✅ Área '{area_name}' criada com sucesso!")
            print(f"   Coordenadas: ({area.x}, {area.y}) - {area.width}x{area.height}")
            
            # Chamar callback
            if self._on_area_created:
                await self._call_callback(self._on_area_created, area)
            
            return area
            
        except Exception as e:
            self.logger.error(f"Error creating area interactively: {e}")
            print(f"❌ Erro ao criar área: {e}")
            return None
    
    async def _get_mouse_position(self) -> tuple:
        """Simula captura de posição do mouse."""
        # Em implementação real, usaria biblioteca para capturar posição do mouse
        # Para demonstração, usar coordenadas fixas ou input do usuário
        
        try:
            print("Digite as coordenadas (x,y):")
            coords_input = input("Coordenadas (ex: 100,200): ")
            x, y = map(int, coords_input.split(','))
            return x, y
        except:
            # Coordenadas padrão se input inválido
            import random
            return random.randint(100, 800), random.randint(100, 600)
    
    def _validate_area_coordinates(self, x1: int, y1: int, x2: int, y2: int) -> bool:
        """Valida coordenadas da área."""
        width = abs(x2 - x1)
        height = abs(y2 - y1)
        
        # Verificar tamanho mínimo
        if width < self._current_config["min_area_size"] or height < self._current_config["min_area_size"]:
            return False
        
        # Verificar se está dentro da tela (assumindo 1920x1080)
        if x1 < 0 or y1 < 0 or x2 > 1920 or y2 > 1080:
            return False
        
        return True
    
    def _check_overlap(self, new_area: DetectionRegion) -> bool:
        """Verifica se nova área sobrepõe com áreas existentes."""
        for existing_area in self._defined_areas.values():
            if self._areas_overlap(new_area, existing_area):
                return True
        return False
    
    def _areas_overlap(self, area1: DetectionRegion, area2: DetectionRegion) -> bool:
        """Verifica se duas áreas se sobrepõem."""
        x1_min, x1_max = area1.x, area1.x + area1.width
        y1_min, y1_max = area1.y, area1.y + area1.height
        
        x2_min, x2_max = area2.x, area2.x + area2.width
        y2_min, y2_max = area2.y, area2.y + area2.height
        
        # Verificar sobreposição
        return not (x1_max <= x2_min or x2_max <= x1_min or y1_max <= y2_min or y2_max <= y1_min)
    
    def create_predefined_areas(self) -> Dict[str, DetectionRegion]:
        """Cria áreas predefinidas comuns."""
        predefined = {
            "chat_area": DetectionRegion(
                name="chat_area",
                x=50, y=400, width=600, height=200,
                type="chat",
                description="Área principal do chat"
            ),
            "player_list": DetectionRegion(
                name="player_list",
                x=1200, y=100, width=300, height=400,
                type="visual",
                description="Lista de jogadores online"
            ),
            "inventory_area": DetectionRegion(
                name="inventory_area",
                x=800, y=300, width=400, height=300,
                type="item",
                description="Área do inventário"
            ),
            "minimap": DetectionRegion(
                name="minimap",
                x=1400, y=50, width=200, height=200,
                type="behavior",
                description="Mini mapa para detecção de movimento"
            )
        }
        
        # Adicionar apenas se não existirem
        for name, area in predefined.items():
            if name not in self._defined_areas:
                self._defined_areas[name] = area
        
        self.logger.info(f"Created {len(predefined)} predefined areas")
        return predefined
    
    def list_areas(self) -> Dict[str, DetectionRegion]:
        """Lista todas as áreas definidas."""
        return self._defined_areas.copy()
    
    def get_area(self, name: str) -> Optional[DetectionRegion]:
        """Recupera uma área específica."""
        return self._defined_areas.get(name)
    
    def delete_area(self, name: str) -> bool:
        """Remove uma área."""
        if name in self._defined_areas:
            area = self._defined_areas[name]
            del self._defined_areas[name]
            
            # Chamar callback
            if self._on_area_deleted:
                asyncio.create_task(self._call_callback(self._on_area_deleted, area))
            
            self.logger.info(f"Deleted area: {name}")
            return True
        return False
    
    def modify_area(self, name: str, **kwargs) -> bool:
        """Modifica uma área existente."""
        if name not in self._defined_areas:
            return False
        
        area = self._defined_areas[name]
        
        # Atualizar propriedades
        for key, value in kwargs.items():
            if hasattr(area, key):
                setattr(area, key, value)
        
        self.logger.info(f"Modified area: {name}")
        return True
    
    def export_areas(self, filename: str = None) -> str:
        """Exporta áreas para arquivo JSON."""
        import json
        import time
        
        if filename is None:
            filename = f"/mnt/c/Users/edukz/Desktop/v3/gm_detection_v2/data/exported_areas_{int(time.time())}.json"
        
        try:
            data = {
                "areas": [area.to_dict() for area in self._defined_areas.values()],
                "metadata": {
                    "total_areas": len(self._defined_areas),
                    "export_time": time.time(),
                    "config": self._current_config
                }
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Exported {len(self._defined_areas)} areas to {filename}")
            return filename
            
        except Exception as e:
            self.logger.error(f"Error exporting areas: {e}")
            return ""
    
    def import_areas(self, filename: str, replace_existing: bool = False) -> int:
        """Importa áreas de arquivo JSON."""
        import json
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            imported_count = 0
            
            for area_data in data.get("areas", []):
                area = DetectionRegion.from_dict(area_data)
                
                # Verificar se já existe
                if area.name in self._defined_areas and not replace_existing:
                    continue
                
                self._defined_areas[area.name] = area
                imported_count += 1
            
            self.logger.info(f"Imported {imported_count} areas from {filename}")
            return imported_count
            
        except Exception as e:
            self.logger.error(f"Error importing areas: {e}")
            return 0
    
    async def _call_callback(self, callback: Callable, *args) -> None:
        """Chama callback de forma segura."""
        try:
            if asyncio.iscoroutinefunction(callback):
                await callback(*args)
            else:
                callback(*args)
        except Exception as e:
            self.logger.error(f"Error in callback: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas das áreas."""
        if not self._defined_areas:
            return {"total": 0}
        
        by_type = {}
        total_area = 0
        
        for area in self._defined_areas.values():
            area_size = area.width * area.height
            total_area += area_size
            
            if area.type not in by_type:
                by_type[area.type] = {"count": 0, "total_area": 0}
            
            by_type[area.type]["count"] += 1
            by_type[area.type]["total_area"] += area_size
        
        return {
            "total_areas": len(self._defined_areas),
            "by_type": by_type,
            "total_coverage": total_area,
            "average_area_size": total_area / len(self._defined_areas)
        }
    
    def clear_all_areas(self) -> int:
        """Remove todas as áreas."""
        count = len(self._defined_areas)
        self._defined_areas.clear()
        self.logger.info(f"Cleared all {count} areas")
        return count
    
    def display_help(self) -> None:
        """Exibe ajuda sobre uso do seletor."""
        help_text = """
🎯 GM Detection - Area Selector Help

📋 Comandos Disponíveis:
1. create_area_interactive(name, type) - Criar área interativamente
2. create_predefined_areas() - Criar áreas predefinidas
3. list_areas() - Listar todas as áreas
4. delete_area(name) - Remover área
5. export_areas() - Exportar áreas para arquivo
6. import_areas(filename) - Importar áreas de arquivo

📏 Tipos de Área:
- chat: Para detecção de mensagens de chat
- visual: Para detecção visual (nomes, outfits)
- item: Para detecção de itens/inventário
- behavior: Para análise comportamental

⚙️ Configurações:
- allow_overlap: Permitir sobreposição de áreas
- min_area_size: Tamanho mínimo de área (pixels)
- max_areas: Número máximo de áreas

💡 Dicas:
- Use áreas pequenas e específicas para melhor performance
- Evite sobrepor áreas a menos que necessário
- Teste as áreas após criação para verificar eficácia
        """
        print(help_text)


# Função utilitária para demonstração
async def demo_area_selector():
    """Demonstração do seletor de áreas."""
    print("🎯 GM Detection v2 - Area Selector Demo")
    print("=" * 50)
    
    # Criar seletor
    selector = AreaSelectorUI()
    
    # Criar áreas predefinidas
    predefined = selector.create_predefined_areas()
    print(f"✅ Criadas {len(predefined)} áreas predefinidas")
    
    # Listar áreas
    areas = selector.list_areas()
    print(f"\n📋 Áreas disponíveis ({len(areas)}):")
    for name, area in areas.items():
        print(f"  - {name}: {area.width}x{area.height} px ({area.type})")
    
    # Estatísticas
    stats = selector.get_statistics()
    print(f"\n📊 Estatísticas:")
    print(f"  Total de áreas: {stats['total_areas']}")
    print(f"  Cobertura total: {stats['total_coverage']:,.0f} pixels")
    print(f"  Tamanho médio: {stats['average_area_size']:,.0f} pixels")
    
    print("\n✅ Demo concluída!")


if __name__ == "__main__":
    asyncio.run(demo_area_selector())