"""
Gravador direto de caminhos.
Grava os movimentos do personagem em tempo real.
"""
import os
import sys
import json
import time
import keyboard
import threading
import ctypes
import pyautogui
from datetime import datetime
from typing import List, Dict, Any, Optional

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from memory.memory_manager import MemoryManager
from config.config_utils import get_config
from utils.unified_logging import get_logger

# Tipos de ação
ACTION_MOVE = "move"
ACTION_CLICK = "click"
ACTION_WAIT = "wait"
ACTION_MARK = "mark"
ACTION_STAIRS = "stairs"


class PathRecorder:
    """Gravador de caminhos que captura movimentos do personagem."""
    
    def __init__(self, config_path: str = "config/config.json", path_name: Optional[str] = None):
        """
        Inicializa o gravador.
        
        Args:
            config_path: Caminho para o arquivo de configuração
            path_name: Nome opcional para o arquivo de caminho
        """
        self.config = get_config(config_path)
        self.logger = get_logger(__name__)
        self.path_name = path_name
        
        # Lista de ações gravadas
        self.path_data: List[Dict[str, Any]] = []
        self.recording = False
        self.start_time = None
        
        # Posição anterior para detectar movimento
        self.last_position = None
        self.recording_result = False  # Track if recording was successful
        
        # Configurações de mouse
        self.record_mouse = self.config.get("record_mouse", False)
        self.mouse_click_delay = self.config.get("mouse_click_delay", 0.2)
        self.min_mouse_interval = self.config.get("min_mouse_interval", 0.3)
        self.last_mouse_time = 0
        
        # Inicializar gerenciador de memória
        module_name = self.config.get("module_name", "PokeAlliance_dx.exe")
        self.mem = MemoryManager(module_name)
        self.logger.info(f"Conectado ao processo: {module_name}")
        
        # Configurações
        self.record_interval = self.config.get("record_interval", 0.1)
        self.min_movement_distance = self.config.get("min_movement_distance", 1)
        
        print(f"📋 Configurações de gravação:")
        print(f"   • Intervalo: {self.record_interval}s")
        print(f"   • Distância mínima: {self.min_movement_distance}")
        print(f"   • Gravação de mouse: {self.record_mouse}")
        
    def start_recording(self):
        """Inicia a gravação do caminho."""
        self.logger.info("Iniciando gravação de caminho...")
        
        # Configurar hotkeys
        self._setup_hotkeys()
        
        # Iniciar variáveis
        self.recording = True
        self.start_time = time.time()
        self.path_data = []
        
        # Obter posição inicial
        try:
            pos = self._get_current_position()
            if pos:
                self.last_position = pos
                self._add_move_action(pos)
                self.logger.info(f"Posição inicial: ({pos['x']}, {pos['y']})")
        except Exception as e:
            self.logger.error(f"Erro ao obter posição inicial: {e}")
        
        print("\n🔴 GRAVAÇÃO INICIADA!")
        print("=" * 50)
        print("\n💡 CONTROLES DE GRAVAÇÃO:")
        print("  • Use WASD ou SETAS para mover o personagem")
        print("  • Pressione 'M' para marcar pontos importantes")
        print("  • Pressione 'Q' para finalizar e salvar")
        print("  • Pressione 'ESC' para cancelar sem salvar")
        print("\n🪜 MARCAÇÃO DE ESCADAS:")
        print("  • Ctrl+6 = Escada ao NORTE (cima)")
        print("  • Ctrl+7 = Escada ao SUL (baixo)")
        print("  • Ctrl+8 = Escada ao LESTE (direita)")
        print("  • Ctrl+9 = Escada ao OESTE (esquerda)")
        if self.record_mouse:
            print("\n🖱️ CONTROLES DO MOUSE:")
            print("  • Ctrl+Alt+1 para gravar LEFT CLICK")
            print("  • Ctrl+Alt+2 para gravar RIGHT CLICK")
        print("\n" + "=" * 50 + "\n")
        
        # Thread de gravação
        self.recording_thread = threading.Thread(target=self._recording_loop, daemon=True)
        self.recording_thread.start()
        
        # Aguardar finalização
        try:
            while self.recording:
                time.sleep(0.1)
        except KeyboardInterrupt:
            self.stop_recording(save=False)
        
        # Retornar status baseado no resultado
        return self.recording_result
            
    def _recording_loop(self):
        """Loop principal de gravação."""
        while self.recording:
            try:
                # Obter posição atual
                pos = self._get_current_position()
                
                if pos and self._has_moved(pos):
                    self._add_move_action(pos)
                    self.last_position = pos
                    
                time.sleep(self.record_interval)
                
            except Exception as e:
                # Só logar erros importantes, não WinError 299
                if "Error 299" not in str(e) and "ReadProcessMemory" not in str(e):
                    self.logger.error(f"Erro no loop de gravação: {e}")
                time.sleep(1)
                
    def _get_current_position(self) -> Optional[Dict[str, int]]:
        """Obtém a posição atual do personagem."""
        try:
            # Usar pointer_chains do config
            pointer_chains = self.config.get("pointer_chains", {})
            
            if not pointer_chains:
                print(f"❌ pointer_chains não encontrado no config")
                return None
            
            x_offset = pointer_chains.get("x", {}).get("base_offset")
            y_offset = pointer_chains.get("y", {}).get("base_offset")
            z_offset = pointer_chains.get("z", {}).get("base_offset")
            
            if not all([x_offset, y_offset, z_offset]):
                print(f"❌ Offsets inválidos: x={x_offset}, y={y_offset}, z={z_offset}")
                return None
            
            x = self.mem.read_memory(x_offset, ctypes.c_int32)
            y = self.mem.read_memory(y_offset, ctypes.c_int32)
            z = self.mem.read_memory(z_offset, ctypes.c_int32)
            
            # Debug: mostrar valores lidos ocasionalmente
            if hasattr(self, '_debug_counter'):
                self._debug_counter += 1
            else:
                self._debug_counter = 0
            
            if self._debug_counter % 50 == 0:  # A cada 5 segundos (0.1s * 50)
                print(f"📍 Debug: Posição lida - X:{x}, Y:{y}, Z:{z}")
            
            return {"x": x, "y": y, "z": z}
        except Exception as e:
            # Só logar erros importantes, não WinError 299
            if "Error 299" not in str(e) and "ReadProcessMemory" not in str(e):
                self.logger.error(f"Erro ao ler posição: {e}")
            return None
            
    def _has_moved(self, current_pos: Dict[str, int]) -> bool:
        """Verifica se houve movimento significativo."""
        if not self.last_position:
            return True
            
        dx = abs(current_pos['x'] - self.last_position['x'])
        dy = abs(current_pos['y'] - self.last_position['y'])
        dz = abs(current_pos['z'] - self.last_position['z'])
        
        return (dx + dy + dz) >= self.min_movement_distance
        
    def _add_move_action(self, pos: Dict[str, int]):
        """Adiciona uma ação de movimento."""
        action = {
            "type": ACTION_MOVE,
            "x": pos['x'],
            "y": pos['y'],
            "z": pos['z']
        }
        self.path_data.append(action)
        print(f"📍 Posição gravada: ({pos['x']}, {pos['y']}, {pos['z']}) - Total: {len(self.path_data)} pontos")
        
    def _add_mark_action(self):
        """Adiciona um marcador no ponto atual."""
        pos = self._get_current_position()
        if pos:
            action = {
                "type": ACTION_MARK,
                "x": pos['x'],
                "y": pos['y'],
                "z": pos['z'],
                "description": "Ponto marcado"
            }
            self.path_data.append(action)
            print(f"⭐ Ponto marcado em ({pos['x']}, {pos['y']}, {pos['z']})")
            
    def _add_stairs_action(self, direction: str):
        """Adiciona marcação de escada e waypoint adicional na direção especificada."""
        pos = self._get_current_position()
        if not pos:
            return
            
        # Offsets para cada direção
        direction_offsets = {
            "north": (0, -1, 0),  # Norte = Y-1 no PokeTibia
            "south": (0, 1, 0),   # Sul = Y+1
            "east": (1, 0, 0),    # Leste = X+1
            "west": (-1, 0, 0)    # Oeste = X-1
        }
        
        offset = direction_offsets.get(direction, (0, 0, 0))
        
        # Criar waypoint da escada (posição onde deve pisar)
        stairs_waypoint = {
            "type": ACTION_MOVE,
            "x": pos['x'] + offset[0],
            "y": pos['y'] + offset[1],
            "z": pos['z'],
            "stairs_direction": direction,
            "auto_generated": True,
            "stairs_cooldown_required": True,  # Indica que precisa de cooldown
            "expected_floor_change": True,  # Indica que espera mudança de andar
            "description": f"Escada ao {direction.upper()}"
        }
        
        # Adicionar marcação de escada
        stairs_marker = {
            "type": ACTION_STAIRS,
            "x": pos['x'],
            "y": pos['y'],
            "z": pos['z'],
            "direction": direction,
            "target_x": stairs_waypoint['x'],
            "target_y": stairs_waypoint['y'],
            "expected_floor_change": True,  # Novo: indica que espera mudança de andar
            "description": f"Marcação de escada ao {direction.upper()}"
        }
        
        # Adicionar ambos ao path
        self.path_data.append(stairs_marker)
        self.path_data.append(stairs_waypoint)
        
        # Feedback visual melhorado
        arrows = {"north": "⬆️", "south": "⬇️", "east": "➡️", "west": "⬅️"}
        print(f"\n{arrows[direction]} ESCADA MARCADA AO {direction.upper()}!")
        print(f"   Posição atual: ({pos['x']}, {pos['y']}, {pos['z']})")
        print(f"   Posição da escada: ({stairs_waypoint['x']}, {stairs_waypoint['y']}, {stairs_waypoint['z']})")
        print(f"   ⚠️ Sistema anti-loop ativo - cooldown de 3s será aplicado")
        print(f"   Total de pontos: {len(self.path_data)}\n")
        
        self.logger.info(f"Escada marcada: {direction} em ({pos['x']}, {pos['y']}, {pos['z']}) com proteção anti-loop")
            
    def _add_mouse_click(self, button: str):
        """Adiciona um clique do mouse."""
        if not self.record_mouse:
            print(f"⚠️ Gravação de mouse desabilitada")
            return
            
        # Verificar intervalo mínimo entre cliques
        current_time = time.time()
        if current_time - self.last_mouse_time < self.min_mouse_interval:
            print(f"⚠️ Aguarde {self.min_mouse_interval}s entre cliques")
            return
            
        # Obter posição atual do mouse
        mouse_x, mouse_y = pyautogui.position()
        
        # Obter posição do personagem para referência
        pos = self._get_current_position()
        if not pos:
            print(f"⚠️ Não foi possível obter posição do personagem")
            return
            
        action = {
            "type": ACTION_CLICK,
            "screen_x": mouse_x,  # Padronizar com versão estável
            "screen_y": mouse_y,
            "button": button,
            "player_x": pos['x'],
            "player_y": pos['y'],
            "player_z": pos['z']
        }
        
        self.path_data.append(action)
        self.last_mouse_time = current_time
        
        emoji = "👆" if button == "left" else "👉"
        print(f"{emoji} {button.upper()} click gravado em ({mouse_x}, {mouse_y}) - Player: ({pos['x']}, {pos['y']}, {pos['z']})")
    
    def _setup_hotkeys(self):
        """Configura as hotkeys de controle."""
        keyboard.on_press_key('q', lambda _: self.stop_recording(save=True))
        keyboard.on_press_key('esc', lambda _: self.stop_recording(save=False))
        keyboard.on_press_key('m', lambda _: self._add_mark_action())
        
        # Hotkeys para marcar escadas
        keyboard.add_hotkey('ctrl+6', lambda: self._add_stairs_action('north'))
        keyboard.add_hotkey('ctrl+7', lambda: self._add_stairs_action('south'))
        keyboard.add_hotkey('ctrl+8', lambda: self._add_stairs_action('east'))
        keyboard.add_hotkey('ctrl+9', lambda: self._add_stairs_action('west'))
        
        # Hotkeys para cliques do mouse (se habilitado)
        if self.record_mouse:
            keyboard.add_hotkey('ctrl+alt+1', lambda: self._add_mouse_click('left'))
            keyboard.add_hotkey('ctrl+alt+2', lambda: self._add_mouse_click('right'))
        
    def stop_recording(self, save: bool = True):
        """Para a gravação."""
        if not self.recording:
            return
            
        self.recording = False
        keyboard.unhook_all()
        
        print("\n🔴 Gravação finalizada!")
        print(f"Total de pontos: {len(self.path_data)}")
        
        if save and len(self.path_data) > 1:
            self._save_path()
            self.recording_result = True  # Success
        elif not save:
            print("❌ Gravação cancelada - dados descartados")
            self.recording_result = False  # Cancelled
        else:
            print("⚠️ Nenhum movimento gravado")
            self.recording_result = False  # No data
            
    def _save_path(self):
        """Salva o caminho gravado."""
        # Criar diretório se não existir
        paths_dir = "paths"
        os.makedirs(paths_dir, exist_ok=True)
        
        # Determinar nome do arquivo
        if self.path_name:
            filename = f"{self.path_name}.json"
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"path_{timestamp}.json"
            
        filepath = os.path.join(paths_dir, filename)
        
        # Dados já estão no formato correto, sem timestamp
        save_data = self.path_data
        
        # Salvar arquivo
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2)
            print(f"\n✅ Caminho salvo em: {filepath}")
            self.logger.info(f"Caminho salvo com {len(save_data)} pontos em {filepath}")
        except Exception as e:
            print(f"\n❌ Erro ao salvar: {e}")
            self.logger.error(f"Erro ao salvar caminho: {e}")


def main():
    """Função principal."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Gravador de caminhos")
    parser.add_argument('-c', '--config', default='config/config.json',
                        help='Arquivo de configuração')
    parser.add_argument('-n', '--name', help='Nome do arquivo de caminho')
    parser.add_argument('-d', '--debug', action='store_true',
                        help='Ativar modo debug')
    
    args = parser.parse_args()
    
    # Ativar modo debug se solicitado
    if args.debug:
        from config.config_utils import get_config
        config = get_config(args.config)
        config.set("debug", True)
        config.save_config()
    
    try:
        # Criar gravador
        recorder = PathRecorder(args.config, args.name)
        
        # Iniciar gravação
        result = recorder.start_recording()
        
        # Retornar código baseado no resultado
        return 0 if result else 1
        
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())