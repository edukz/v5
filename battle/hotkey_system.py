"""
Sistema de Hotkeys para Batalha Automática
==========================================

Sistema responsável por executar sequências automáticas de hotkeys
durante batalhas. Suporta combos complexos, timings personalizáveis
e estratégias adaptativas baseadas na situação atual.

Características:
- Sequências configuráveis de ataques
- Timings precisos entre teclas
- Combos e rotações complexas
- Fail-safe mechanisms
- Integração com input background
"""

import time
import threading
import keyboard
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import random
from utils.logging_utils import get_logger
from utils.ui_logger import info, success, warning, error, header


class HotkeyAction(Enum):
    """Tipos de ações de hotkey."""
    ATTACK = "attack"
    SUPPORT = "support"
    UTILITY = "utility"
    WAIT = "wait"
    COMBO = "combo"


@dataclass
class HotkeyStep:
    """Representa um passo individual na sequência de hotkeys."""
    action: HotkeyAction
    key: str
    duration: float = 0.1  # Duração do pressionamento
    delay_after: float = 0.5  # Delay após executar
    repeat_count: int = 1
    description: str = ""
    conditions: Dict[str, Any] = field(default_factory=dict)


@dataclass
class HotkeySequence:
    """Sequência completa de hotkeys."""
    name: str
    steps: List[HotkeyStep]
    loop: bool = True
    priority: int = 1
    conditions: Dict[str, Any] = field(default_factory=dict)
    description: str = ""


class BackgroundInput:
    """Sistema de input em background que funciona mesmo sem foco."""
    
    def __init__(self):
        self.logger = get_logger('BackgroundInput')
        self.enabled = False
        self.window_title = "PokeAlliance"
        
        # Tentar importar módulos de input específicos do Windows
        try:
            import win32gui
            import win32con
            import win32api
            self.win32_available = True
            self.win32gui = win32gui
            self.win32con = win32con
            self.win32api = win32api
            self.logger.debug("Módulos win32 disponíveis para input em background")
        except ImportError:
            self.win32_available = False
            self.logger.warning("Módulos win32 não disponíveis, usando input padrão")
    
    def enable_background_input(self, window_title: str = None):
        """Ativa input em background."""
        if window_title:
            self.window_title = window_title
        self.enabled = True
        self.logger.debug(f"Input em background ativado para janela: {self.window_title}")
    
    def disable_background_input(self):
        """Desativa input em background."""
        self.enabled = False
        self.logger.debug("Input em background desativado")
    
    def find_game_window(self) -> Optional[int]:
        """Encontra o handle da janela do jogo."""
        if not self.win32_available:
            return None
        
        try:
            def enum_windows_callback(hwnd, windows):
                if self.win32gui.IsWindowVisible(hwnd):
                    window_text = self.win32gui.GetWindowText(hwnd)
                    if self.window_title.lower() in window_text.lower():
                        windows.append(hwnd)
                return True
            
            windows = []
            self.win32gui.EnumWindows(enum_windows_callback, windows)
            
            return windows[0] if windows else None
            
        except Exception as e:
            self.logger.error(f"Erro ao encontrar janela do jogo: {e}")
            return None
    
    def send_key(self, key: str, duration: float = 0.1):
        """
        Envia tecla para o jogo.
        
        Args:
            key: Tecla a ser enviada
            duration: Duração do pressionamento
        """
        try:
            if self.enabled and self.win32_available:
                # Enviar para janela específica
                hwnd = self.find_game_window()
                if hwnd:
                    self._send_key_to_window(hwnd, key, duration)
                else:
                    self.logger.warning(f"Janela {self.window_title} não encontrada, usando input padrão")
                    self._send_key_standard(key, duration)
            else:
                # Input padrão
                self._send_key_standard(key, duration)
                
        except Exception as e:
            self.logger.error(f"Erro ao enviar tecla {key}: {e}")
    
    def _send_key_to_window(self, hwnd: int, key: str, duration: float):
        """Envia tecla para janela específica usando win32."""
        try:
            # Mapear tecla para código virtual
            vk_code = self._get_virtual_key_code(key)
            if vk_code is None:
                self.logger.warning(f"Código virtual não encontrado para tecla: {key}")
                return
            
            # Enviar key down
            self.win32api.PostMessage(hwnd, self.win32con.WM_KEYDOWN, vk_code, 0)
            
            # Aguardar duração
            time.sleep(duration)
            
            # Enviar key up
            self.win32api.PostMessage(hwnd, self.win32con.WM_KEYUP, vk_code, 0)
            
        except Exception as e:
            self.logger.error(f"Erro ao enviar tecla para janela: {e}")
    
    def _send_key_standard(self, key: str, duration: float):
        """Envia tecla usando método padrão."""
        try:
            keyboard.press(key)
            time.sleep(duration)
            keyboard.release(key)
        except Exception as e:
            self.logger.error(f"Erro no input padrão: {e}")
    
    def _get_virtual_key_code(self, key: str) -> Optional[int]:
        """Converte string da tecla para código virtual."""
        key_map = {
            'F1': 0x70, 'F2': 0x71, 'F3': 0x72, 'F4': 0x73, 'F5': 0x74,
            'F6': 0x75, 'F7': 0x76, 'F8': 0x77, 'F9': 0x78, 'F10': 0x79,
            'F11': 0x7A, 'F12': 0x7B,
            'space': 0x20, ' ': 0x20,
            'enter': 0x0D, 'return': 0x0D,
            'ctrl': 0x11, 'alt': 0x12, 'shift': 0x10,
            'tab': 0x09, 'esc': 0x1B, 'escape': 0x1B,
            '1': 0x31, '2': 0x32, '3': 0x33, '4': 0x34, '5': 0x35,
            '6': 0x36, '7': 0x37, '8': 0x38, '9': 0x39, '0': 0x30,
            'a': 0x41, 'b': 0x42, 'c': 0x43, 'd': 0x44, 'e': 0x45,
            'f': 0x46, 'g': 0x47, 'h': 0x48, 'i': 0x49, 'j': 0x4A,
            'k': 0x4B, 'l': 0x4C, 'm': 0x4D, 'n': 0x4E, 'o': 0x4F,
            'p': 0x50, 'q': 0x51, 'r': 0x52, 's': 0x53, 't': 0x54,
            'u': 0x55, 'v': 0x56, 'w': 0x57, 'x': 0x58, 'y': 0x59,
            'z': 0x5A
        }
        
        return key_map.get(key.lower())


class HotkeySystem:
    """Sistema principal de execução de hotkeys."""
    
    def __init__(self):
        self.logger = get_logger('HotkeySystem')
        self.background_input = BackgroundInput()
        
        # Estado do sistema
        self.is_running = False
        self.is_paused = False
        self.execution_thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()
        
        # Sequências configuradas
        self.sequences: List[HotkeySequence] = []
        self.current_sequence: Optional[HotkeySequence] = None
        self.current_step_index = 0
        
        # Configurações
        self.default_attack_keys = ["F1", "F2", "F3", "F4", "F5"]
        self.default_support_keys = ["space"]
        self.default_attack_interval = 0.8
        self.default_cycle_delay = 1.0
        
        # Estatísticas
        self.total_keys_sent = 0
        self.sequences_completed = 0
        self.start_time: Optional[float] = None
        
        # Callbacks
        self.on_sequence_start: List[Callable] = []
        self.on_sequence_complete: List[Callable] = []
        self.on_error: List[Callable] = []
        
        # Carregar sequências padrão
        self._load_default_sequences()
        
        self.logger.debug("Sistema de hotkeys inicializado")
    
    def _load_default_sequences(self):
        """Carrega sequências padrão de hotkeys."""
        # Sequência básica de ataques
        basic_attack_steps = []
        for i, key in enumerate(self.default_attack_keys):
            step = HotkeyStep(
                action=HotkeyAction.ATTACK,
                key=key,
                duration=0.1,
                delay_after=self.default_attack_interval,
                description=f"Ataque {i+1}"
            )
            basic_attack_steps.append(step)
        
        # Adicionar suporte no final
        for key in self.default_support_keys:
            step = HotkeyStep(
                action=HotkeyAction.SUPPORT,
                key=key,
                duration=0.1,
                delay_after=0.5,
                description="Suporte"
            )
            basic_attack_steps.append(step)
        
        # Delay entre ciclos
        cycle_delay_step = HotkeyStep(
            action=HotkeyAction.WAIT,
            key="",
            duration=0,
            delay_after=self.default_cycle_delay,
            description="Aguardar próximo ciclo"
        )
        basic_attack_steps.append(cycle_delay_step)
        
        basic_sequence = HotkeySequence(
            name="Ataque Básico",
            steps=basic_attack_steps,
            loop=True,
            priority=1,
            description="Sequência básica: F1-F5 + Space, loop contínuo"
        )
        
        self.sequences.append(basic_sequence)
        self.current_sequence = basic_sequence
    
    def add_sequence(self, sequence: HotkeySequence):
        """Adiciona uma nova sequência de hotkeys."""
        self.sequences.append(sequence)
        self.logger.info(f"Sequência adicionada: {sequence.name}")
    
    def set_current_sequence(self, sequence_name: str) -> bool:
        """Define a sequência atual por nome."""
        for sequence in self.sequences:
            if sequence.name == sequence_name:
                self.current_sequence = sequence
                self.current_step_index = 0
                self.logger.info(f"Sequência atual definida: {sequence_name}")
                return True
        
        self.logger.warning(f"Sequência não encontrada: {sequence_name}")
        return False
    
    def configure_attack_keys(self, keys: List[str]):
        """Configura teclas de ataque."""
        self.default_attack_keys = keys
        self._load_default_sequences()  # Recarregar com novas teclas
        self.logger.debug(f"Teclas de ataque configuradas: {keys}")
    
    def configure_support_keys(self, keys: List[str]):
        """Configura teclas de suporte."""
        self.default_support_keys = keys
        self._load_default_sequences()  # Recarregar com novas teclas
        self.logger.debug(f"Teclas de suporte configuradas: {keys}")
    
    def configure_timings(self, attack_interval: float, cycle_delay: float):
        """Configura timings entre ataques e ciclos."""
        self.default_attack_interval = attack_interval
        self.default_cycle_delay = cycle_delay
        self._load_default_sequences()  # Recarregar com novos timings
        self.logger.debug(f"Timings configurados: ataque={attack_interval}s, ciclo={cycle_delay}s")
    
    def enable_background_mode(self, window_title: str = "PokeAlliance"):
        """Ativa modo background."""
        self.background_input.enable_background_input(window_title)
        self.logger.debug("Modo background ativado")
    
    def disable_background_mode(self):
        """Desativa modo background."""
        self.background_input.disable_background_input()
        self.logger.debug("Modo background desativado")
    
    def start_execution(self):
        """Inicia execução das sequências."""
        if self.is_running:
            self.logger.warning("Sistema de hotkeys já está executando")
            return
        
        if not self.current_sequence:
            self.logger.error("Nenhuma sequência definida para execução")
            return
        
        self.is_running = True
        self.is_paused = False
        self.stop_event.clear()
        self.start_time = time.time()
        self.current_step_index = 0
        
        # Iniciar thread de execução
        self.execution_thread = threading.Thread(target=self._execution_loop, daemon=True)
        self.execution_thread.start()
        
        # Notificar callbacks
        for callback in self.on_sequence_start:
            try:
                callback(self.current_sequence)
            except Exception as e:
                self.logger.error(f"Erro em callback de início: {e}")
        
        self.logger.info(f"Execução iniciada: {self.current_sequence.name}")
    
    def stop_execution(self):
        """Para execução das sequências."""
        if not self.is_running:
            return
        
        self.is_running = False
        self.stop_event.set()
        
        # Aguardar thread finalizar
        if self.execution_thread and self.execution_thread.is_alive():
            self.execution_thread.join(timeout=2.0)
        
        self.logger.info("Execução de hotkeys parada")
    
    def pause_execution(self):
        """Pausa execução temporariamente."""
        self.is_paused = True
        self.logger.info("Execução pausada")
    
    def resume_execution(self):
        """Retoma execução pausada."""
        self.is_paused = False
        self.logger.info("Execução retomada")
    
    def _execution_loop(self):
        """Loop principal de execução."""
        try:
            while self.is_running and not self.stop_event.is_set():
                if self.is_paused:
                    time.sleep(0.1)
                    continue
                
                if not self.current_sequence:
                    break
                
                # Executar passo atual
                self._execute_current_step()
                
                # Avançar para próximo passo
                self._advance_to_next_step()
                
                # Verificar se deve parar
                if self.stop_event.wait(0.01):
                    break
                    
        except Exception as e:
            self.logger.error(f"Erro no loop de execução: {e}")
            for callback in self.on_error:
                try:
                    callback(e)
                except Exception:
                    pass
        finally:
            self.is_running = False
    
    def _execute_current_step(self):
        """Executa o passo atual da sequência."""
        if not self.current_sequence or self.current_step_index >= len(self.current_sequence.steps):
            return
        
        step = self.current_sequence.steps[self.current_step_index]
        
        try:
            if step.action == HotkeyAction.WAIT:
                # Apenas aguardar
                time.sleep(step.delay_after)
            else:
                # Executar tecla(s)
                for _ in range(step.repeat_count):
                    if step.key and not self.stop_event.is_set():
                        self.background_input.send_key(step.key, step.duration)
                        self.total_keys_sent += 1
                        
                        # Pequeno delay entre repetições
                        if step.repeat_count > 1:
                            time.sleep(0.1)
                
                # Delay após execução
                if step.delay_after > 0:
                    time.sleep(step.delay_after)
            
        except Exception as e:
            self.logger.error(f"Erro ao executar passo {step.description}: {e}")
    
    def _advance_to_next_step(self):
        """Avança para o próximo passo da sequência."""
        if not self.current_sequence:
            return
        
        self.current_step_index += 1
        
        # Verificar se completou a sequência
        if self.current_step_index >= len(self.current_sequence.steps):
            self.sequences_completed += 1
            
            # Notificar completion
            for callback in self.on_sequence_complete:
                try:
                    callback(self.current_sequence)
                except Exception as e:
                    self.logger.error(f"Erro em callback de completion: {e}")
            
            # Verificar se deve fazer loop
            if self.current_sequence.loop:
                self.current_step_index = 0
            else:
                self.stop_execution()
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de execução."""
        runtime = time.time() - self.start_time if self.start_time else 0
        
        return {
            "is_running": self.is_running,
            "is_paused": self.is_paused,
            "current_sequence": self.current_sequence.name if self.current_sequence else None,
            "current_step": self.current_step_index,
            "total_steps": len(self.current_sequence.steps) if self.current_sequence else 0,
            "total_keys_sent": self.total_keys_sent,
            "sequences_completed": self.sequences_completed,
            "runtime": runtime,
            "keys_per_second": self.total_keys_sent / runtime if runtime > 0 else 0
        }
    
    def create_custom_sequence(self, name: str, attack_keys: List[str], 
                             support_keys: List[str], attack_interval: float = 0.8,
                             cycle_delay: float = 1.0) -> HotkeySequence:
        """
        Cria uma sequência customizada de hotkeys.
        
        Args:
            name: Nome da sequência
            attack_keys: Lista de teclas de ataque
            support_keys: Lista de teclas de suporte
            attack_interval: Intervalo entre ataques
            cycle_delay: Delay entre ciclos
            
        Returns:
            Nova sequência criada
        """
        steps = []
        
        # Adicionar ataques
        for i, key in enumerate(attack_keys):
            step = HotkeyStep(
                action=HotkeyAction.ATTACK,
                key=key,
                duration=0.1,
                delay_after=attack_interval,
                description=f"Ataque {i+1} ({key})"
            )
            steps.append(step)
        
        # Adicionar suporte
        for i, key in enumerate(support_keys):
            step = HotkeyStep(
                action=HotkeyAction.SUPPORT,
                key=key,
                duration=0.1,
                delay_after=0.5,
                description=f"Suporte {i+1} ({key})"
            )
            steps.append(step)
        
        # Delay de ciclo
        if cycle_delay > 0:
            steps.append(HotkeyStep(
                action=HotkeyAction.WAIT,
                key="",
                duration=0,
                delay_after=cycle_delay,
                description="Delay de ciclo"
            ))
        
        sequence = HotkeySequence(
            name=name,
            steps=steps,
            loop=True,
            description=f"Sequência customizada: {len(attack_keys)} ataques + {len(support_keys)} suporte"
        )
        
        return sequence


def main():
    """Função de teste do sistema de hotkeys."""
    hotkey_system = HotkeySystem()
    
    header("TESTE DO SISTEMA DE HOTKEYS", "🎮")
    
    # Configurar
    hotkey_system.configure_attack_keys(["F1", "F2", "F3"])
    hotkey_system.configure_support_keys(["space"])
    hotkey_system.configure_timings(1.0, 2.0)
    
    success("Sistema configurado")
    info("   Teclas de ataque: F1, F2, F3")
    info("   Teclas de suporte: Space")
    info("   Timings: 1.0s entre ataques, 2.0s entre ciclos")
    
    # Testar por alguns segundos
    info("\n🚀 Iniciando execução por 10 segundos...")
    hotkey_system.start_execution()
    
    try:
        time.sleep(10)
    except KeyboardInterrupt:
        warning("\n⏹️ Interrompido pelo usuário")
    
    hotkey_system.stop_execution()
    
    # Mostrar estatísticas
    stats = hotkey_system.get_execution_stats()
    header("ESTATÍSTICAS", "📊")
    info(f"   Teclas enviadas: {stats['total_keys_sent']}")
    info(f"   Sequências completadas: {stats['sequences_completed']}")
    info(f"   Tempo de execução: {stats['runtime']:.1f}s")


if __name__ == "__main__":
    main()