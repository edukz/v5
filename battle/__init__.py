"""
Sistema de Batalha Automático - PokeTibia Bot v3.0
==================================================

Sistema modular de batalha com detecção visual de Pokémon, execução automática
de hotkeys e integração completa com o sistema de movimento.

Componentes principais:
- battle_detector.py: Detecção visual via OpenCV
- template_capture.py: Sistema drag-and-slide para capturar templates
- hotkey_system.py: Execução de sequências de ataques
- battle_system.py: Coordenador central com máquina de estados
- battle_controller.py: Controller MVC
- battle_menu.py: Interface do usuário
"""

from battle.battle_system import BattleSystem
from battle.battle_detector import VisualBattleDetector
from battle.hotkey_system import HotkeySystem

__all__ = [
    'BattleSystem',
    'VisualBattleDetector', 
    'HotkeySystem'
]

__version__ = "3.0.0"