"""
Terminal Area Selector
=====================
Seletor de áreas que funciona no terminal quando GUI não está disponível.
"""

import logging
from typing import Dict, List, Optional, Tuple
from gm_detection_v2.core.entities.detection_area import DetectionRegion, AreaType, Bounds
from gm_detection_v2.utils.input_validator import safe_int_input, safe_name_input, validator
from utils.safe_input import safe_input
from utils.ui_logger import ui_info, ui_success, ui_warning, ui_error
from utils.display_utils import clear_screen


class TerminalAreaSelector:
    """Seletor de áreas para terminal."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.TerminalAreaSelector")
        self.areas: Dict[str, DetectionRegion] = {}
        
        # Templates de áreas comuns para diferentes resoluções
        self.area_templates = {
            "1920x1080": {
                AreaType.CHAT: {"x": 10, "y": 400, "width": 400, "height": 200},
                AreaType.PLAYER_LIST: {"x": 1500, "y": 100, "width": 400, "height": 800},
                AreaType.GAME_AREA: {"x": 200, "y": 50, "width": 1200, "height": 800},
                AreaType.INVENTORY: {"x": 1600, "y": 900, "width": 300, "height": 150},
                AreaType.MINIMAP: {"x": 1750, "y": 50, "width": 150, "height": 150},
                AreaType.STATUS_BAR: {"x": 200, "y": 900, "width": 800, "height": 100}
            },
            "1366x768": {
                AreaType.CHAT: {"x": 10, "y": 300, "width": 350, "height": 150},
                AreaType.PLAYER_LIST: {"x": 1000, "y": 80, "width": 350, "height": 600},
                AreaType.GAME_AREA: {"x": 150, "y": 40, "width": 800, "height": 600},
                AreaType.INVENTORY: {"x": 1100, "y": 650, "width": 250, "height": 100},
                AreaType.MINIMAP: {"x": 1200, "y": 40, "width": 120, "height": 120},
                AreaType.STATUS_BAR: {"x": 150, "y": 680, "width": 600, "height": 80}
            },
            "1280x720": {
                AreaType.CHAT: {"x": 10, "y": 250, "width": 300, "height": 120},
                AreaType.PLAYER_LIST: {"x": 900, "y": 70, "width": 300, "height": 500},
                AreaType.GAME_AREA: {"x": 120, "y": 30, "width": 700, "height": 500},
                AreaType.INVENTORY: {"x": 950, "y": 580, "width": 200, "height": 80},
                AreaType.MINIMAP: {"x": 1050, "y": 30, "width": 100, "height": 100},
                AreaType.STATUS_BAR: {"x": 120, "y": 580, "width": 500, "height": 60}
            }
        }
    
    def run(self) -> Dict[str, DetectionRegion]:
        """Executa seletor no terminal."""
        try:
            clear_screen()
            print("=" * 60)
            print("  🎯 CONFIGURAÇÃO DE ÁREAS DE DETECÇÃO")
            print("=" * 60)
            
            ui_info("📍 Configurando áreas para detecção de GM")
            print("\nEste assistente irá ajudá-lo a configurar as áreas onde")
            print("o sistema deve procurar por atividades de GM.")
            
            # Detectar resolução
            resolution = self._detect_screen_resolution()
            ui_success(f"📺 Resolução detectada: {resolution}")
            
            # Oferecer templates
            if resolution in self.area_templates:
                ui_info("✨ Temos templates prontos para sua resolução!")
                use_template = safe_input("Usar template automático? (s/n): ")
                
                if use_template.lower() == 's':
                    return self._apply_template(resolution)
            
            # Configuração manual
            return self._manual_configuration()
            
        except Exception as e:
            self.logger.error(f"Erro no seletor terminal: {e}")
            ui_error(f"Erro: {e}")
            return {}
    
    def _detect_screen_resolution(self) -> str:
        """Detecta resolução da tela."""
        try:
            # Tentar diferentes métodos
            resolution = "1920x1080"  # Padrão
            
            # Método 1: tkinter
            try:
                import tkinter as tk
                root = tk.Tk()
                width = root.winfo_screenwidth()
                height = root.winfo_screenheight()
                root.destroy()
                resolution = f"{width}x{height}"
                self.logger.info(f"Resolução detectada via tkinter: {resolution}")
            except:
                pass
            
            # Método 2: pyautogui
            if resolution == "1920x1080":
                try:
                    import pyautogui
                    size = pyautogui.size()
                    resolution = f"{size.width}x{size.height}"
                    self.logger.info(f"Resolução detectada via pyautogui: {resolution}")
                except:
                    pass
            
            # Método 3: manual
            if resolution == "1920x1080":
                ui_warning("Não foi possível detectar a resolução automaticamente")
                
                print("\n📺 Resoluções comuns:")
                print("1. 1920x1080 (Full HD)")
                print("2. 1366x768 (HD)")
                print("3. 1280x720 (HD Ready)")
                print("4. Personalizada")
                
                choice = safe_input("Escolha sua resolução (1-4): ")
                
                if choice == "1":
                    resolution = "1920x1080"
                elif choice == "2":
                    resolution = "1366x768"
                elif choice == "3":
                    resolution = "1280x720"
                elif choice == "4":
                    ui_info("📐 Resolução personalizada")
                    width = safe_int_input("Largura da tela (640-7680): ", 640, 7680, "largura")
                    if width is None:
                        ui_error("Largura inválida. Usando resolução padrão.")
                        resolution = "1920x1080"
                    else:
                        height = safe_int_input("Altura da tela (480-4320): ", 480, 4320, "altura")
                        if height is None:
                            ui_error("Altura inválida. Usando resolução padrão.")
                            resolution = "1920x1080"
                        else:
                            resolution = f"{width}x{height}"
                            # Validar resolução final
                            if not validator.validate_resolution(resolution):
                                ui_error("Resolução inválida. Usando padrão.")
                                resolution = "1920x1080"
            
            return resolution
            
        except Exception as e:
            self.logger.error(f"Erro ao detectar resolução: {e}")
            return "1920x1080"
    
    def _apply_template(self, resolution: str) -> Dict[str, DetectionRegion]:
        """Aplica template de áreas."""
        try:
            clear_screen()
            print("=" * 60)
            print("  ✨ APLICANDO TEMPLATE DE ÁREAS")
            print("=" * 60)
            
            template = self.area_templates.get(resolution, self.area_templates["1920x1080"])
            
            ui_info(f"Configurando áreas para resolução {resolution}...")
            
            created_areas = {}
            
            for area_type, coords in template.items():
                area_name = self._get_area_name(area_type)
                
                region = DetectionRegion(
                    id=f"template_{area_type.value}",
                    name=area_name,
                    area_type=area_type,
                    bounds=Bounds(**coords),
                    enabled=True,
                    priority=1
                )
                
                created_areas[area_name] = region
                
                print(f"   ✅ {area_name}: {coords['width']}x{coords['height']} em ({coords['x']}, {coords['y']})")
            
            ui_success(f"🎉 {len(created_areas)} áreas configuradas automaticamente!")
            
            # Permitir ajustes
            adjust = safe_input("\nDeseja ajustar alguma área? (s/n): ")
            if adjust.lower() == 's':
                created_areas = self._adjust_areas(created_areas)
            
            # Salvar áreas no sistema
            self._save_areas_to_system(created_areas)
            
            return created_areas
            
        except Exception as e:
            self.logger.error(f"Erro ao aplicar template: {e}")
            ui_error(f"Erro: {e}")
            return {}
    
    def _manual_configuration(self) -> Dict[str, DetectionRegion]:
        """Configuração manual de áreas."""
        try:
            clear_screen()
            print("=" * 60)
            print("  🔧 CONFIGURAÇÃO MANUAL DE ÁREAS")
            print("=" * 60)
            
            ui_info("Vamos configurar cada área individualmente")
            
            created_areas = {}
            area_types = [
                (AreaType.CHAT, "Chat Principal"),
                (AreaType.PLAYER_LIST, "Lista de Jogadores"),
                (AreaType.GAME_AREA, "Área do Jogo"),
                (AreaType.INVENTORY, "Inventário"),
                (AreaType.MINIMAP, "Minimapa"),
                (AreaType.STATUS_BAR, "Barra de Status"),
                (AreaType.VISUAL, "Área Visual Personalizada")
            ]
            
            for area_type, suggested_name in area_types:
                print(f"\n📍 Configurando: {suggested_name}")
                print(f"   Tipo: {area_type.value}")
                
                configure = safe_input("Configurar esta área? (s/n): ")
                if configure.lower() != 's':
                    continue
                
                area = self._configure_single_area(area_type, suggested_name)
                if area:
                    created_areas[area.name] = area
            
            # Permitir áreas adicionais
            while True:
                add_more = safe_input("\nAdicionar área personalizada? (s/n): ")
                if add_more.lower() != 's':
                    break
                
                area = self._configure_custom_area()
                if area:
                    created_areas[area.name] = area
            
            # Salvar áreas no sistema
            self._save_areas_to_system(created_areas)
            
            return created_areas
            
        except Exception as e:
            self.logger.error(f"Erro na configuração manual: {e}")
            ui_error(f"Erro: {e}")
            return {}
    
    def _configure_single_area(self, area_type: AreaType, suggested_name: str) -> Optional[DetectionRegion]:
        """Configura uma área individual."""
        try:
            # Nome com validação
            user_name = safe_input(f"Nome da área [{suggested_name}]: ").strip()
            if not user_name:
                name = suggested_name
            else:
                validated_name = validator.validate_name(user_name, "nome da área")
                if validated_name is None:
                    ui_error("Nome inválido. Usando nome sugerido.")
                    name = suggested_name
                else:
                    name = validated_name
            
            # Coordenadas com validação segura
            print(f"\n📐 Coordenadas para '{name}':")
            print("   (Use as coordenadas da região onde o jogo exibe este elemento)")
            
            x = safe_int_input("X (posição horizontal, 0-99999): ", 0, 99999, "coordenada X")
            if x is None:
                ui_error("Coordenada X inválida!")
                return None
                
            y = safe_int_input("Y (posição vertical, 0-99999): ", 0, 99999, "coordenada Y") 
            if y is None:
                ui_error("Coordenada Y inválida!")
                return None
                
            width = safe_int_input("Largura (1-10000): ", 1, 10000, "largura")
            if width is None:
                ui_error("Largura inválida!")
                return None
                
            height = safe_int_input("Altura (1-10000): ", 1, 10000, "altura")
            if height is None:
                ui_error("Altura inválida!")
                return None
            
            region = DetectionRegion(
                id=f"manual_{area_type.value}_{name.lower().replace(' ', '_')}",
                name=name,
                area_type=area_type,
                bounds=Bounds(x=x, y=y, width=width, height=height),
                enabled=True,
                priority=1
            )
            
            ui_success(f"✅ Área '{name}' configurada: {width}x{height} em ({x}, {y})")
            return region
            
        except Exception as e:
            ui_error(f"Erro ao configurar área: {e}")
            return None
    
    def _configure_custom_area(self) -> Optional[DetectionRegion]:
        """Configura área customizada."""
        try:
            print("\n🎨 Área Personalizada")
            
            name = safe_name_input("Nome da área: ", "nome da área personalizada")
            if not name:
                ui_error("Nome é obrigatório!")
                return None
            
            # Escolher tipo
            print("\nTipos disponíveis:")
            area_types = list(AreaType)
            for i, area_type in enumerate(area_types, 1):
                print(f"   {i}. {area_type.value}")
            
            try:
                type_choice = int(safe_input("Escolha o tipo (número): "))
                if 1 <= type_choice <= len(area_types):
                    area_type = area_types[type_choice - 1]
                else:
                    ui_error("Tipo inválido!")
                    return None
            except ValueError:
                ui_error("Digite um número válido!")
                return None
            
            return self._configure_single_area(area_type, name)
            
        except Exception as e:
            ui_error(f"Erro ao configurar área customizada: {e}")
            return None
    
    def _adjust_areas(self, areas: Dict[str, DetectionRegion]) -> Dict[str, DetectionRegion]:
        """Permite ajustar áreas existentes."""
        try:
            while True:
                clear_screen()
                print("=" * 60)
                print("  🔧 AJUSTAR ÁREAS")
                print("=" * 60)
                
                print("\nÁreas configuradas:")
                area_list = list(areas.items())
                for i, (name, area) in enumerate(area_list, 1):
                    bounds = area.bounds
                    print(f"   {i}. {name}: {bounds.width}x{bounds.height} em ({bounds.x}, {bounds.y})")
                
                print("   0. Finalizar ajustes")
                
                choice = safe_input("\nEscolha área para ajustar (número): ")
                
                if choice == "0":
                    break
                
                try:
                    index = int(choice) - 1
                    if 0 <= index < len(area_list):
                        name, area = area_list[index]
                        adjusted_area = self._adjust_single_area(area)
                        if adjusted_area:
                            areas[name] = adjusted_area
                    else:
                        ui_error("Número inválido!")
                except ValueError:
                    ui_error("Digite um número válido!")
                
            return areas
            
        except Exception as e:
            ui_error(f"Erro ao ajustar áreas: {e}")
            return areas
    
    def _adjust_single_area(self, area: DetectionRegion) -> Optional[DetectionRegion]:
        """Ajusta uma área específica."""
        try:
            print(f"\n🔧 Ajustando: {area.name}")
            print(f"   Atual: {area.bounds.width}x{area.bounds.height} em ({area.bounds.x}, {area.bounds.y})")
            
            print("\nNovos valores (deixe vazio para manter atual):")
            
            # X
            x_str = safe_input(f"X [{area.bounds.x}]: ").strip()
            x = int(x_str) if x_str else area.bounds.x
            
            # Y
            y_str = safe_input(f"Y [{area.bounds.y}]: ").strip()
            y = int(y_str) if y_str else area.bounds.y
            
            # Width
            width_str = safe_input(f"Largura [{area.bounds.width}]: ").strip()
            width = int(width_str) if width_str else area.bounds.width
            
            # Height
            height_str = safe_input(f"Altura [{area.bounds.height}]: ").strip()
            height = int(height_str) if height_str else area.bounds.height
            
            # Criar nova área
            new_area = DetectionRegion(
                id=area.id,
                name=area.name,
                area_type=area.area_type,
                bounds=Bounds(x=x, y=y, width=width, height=height),
                enabled=area.enabled,
                priority=area.priority
            )
            
            ui_success(f"✅ Área ajustada: {width}x{height} em ({x}, {y})")
            return new_area
            
        except ValueError:
            ui_error("Erro: Digite apenas números!")
            return None
        except Exception as e:
            ui_error(f"Erro ao ajustar área: {e}")
            return None
    
    def _get_area_name(self, area_type: AreaType) -> str:
        """Retorna nome padrão para tipo de área."""
        names = {
            AreaType.CHAT: "Chat Principal",
            AreaType.VISUAL: "Área Visual",
            AreaType.PLAYER_LIST: "Lista de Jogadores",
            AreaType.INVENTORY: "Inventário",
            AreaType.GAME_AREA: "Área do Jogo",
            AreaType.MINIMAP: "Minimapa",
            AreaType.STATUS_BAR: "Barra de Status"
        }
        return names.get(area_type, area_type.value.title())
    
    def _save_areas_to_system(self, areas: Dict[str, DetectionRegion]) -> None:
        """Salva áreas configuradas no sistema."""
        try:
            from gm_detection_v2.ui.simple_area_selector import SimpleAreaSelector
            
            simple_selector = SimpleAreaSelector()
            saved_count = 0
            
            for name, region in areas.items():
                try:
                    if simple_selector.save_custom_area(region):
                        saved_count += 1
                        self.logger.info(f"Área '{name}' salva no sistema")
                    else:
                        self.logger.error(f"Falha ao salvar área '{name}'")
                        
                except Exception as e:
                    self.logger.error(f"Erro ao salvar área '{name}': {e}")
            
            if saved_count > 0:
                ui_success(f"💾 {saved_count} áreas salvas no sistema de configuração")
            else:
                ui_warning("⚠️ Nenhuma área foi salva no sistema")
                
        except Exception as e:
            self.logger.error(f"Erro ao salvar áreas no sistema: {e}")
            ui_error(f"Erro ao salvar: {e}")


def test_terminal_selector():
    """Teste do seletor terminal."""
    print("🎯 Testando Terminal Area Selector...")
    
    selector = TerminalAreaSelector()
    areas = selector.run()
    
    print(f"\n✅ Teste concluído: {len(areas)} áreas configuradas")
    for name, area in areas.items():
        bounds = area.bounds
        print(f"   • {name}: {bounds.width}x{bounds.height} em ({bounds.x}, {bounds.y})")
    
    return areas


if __name__ == "__main__":
    test_terminal_selector()