"""
Constantes globais do PokeTibia Bot.
Centraliza todos os valores hardcoded para fácil manutenção.
"""

# Diretórios padrão
PATHS_DIR = "paths"
SAVED_STATES_DIR = "saved_states"
CONFIG_DIR = "config"
LOGS_DIR = "logs"

# Arquivos padrão
DEFAULT_CONFIG_FILE = "config/config.json"
DEFAULT_LOG_FILE = "poketibia_bot.log"

# Processo do jogo
GAME_PROCESS_NAME = "PokeAlliance_dx.exe"

# Teclas de atalho padrão
HOTKEYS = {
    "START_STOP": "F8",
    "PAUSE_RESUME": "F9",
    "TOGGLE_MOUSE": "F10",
    "TURBO_MODE": "F7",
    "STOP": "ESC"
}

# Tipos de ação para gravação/reprodução
ACTION_TYPES = {
    "MOVE": "move",
    "CLICK": "click", 
    "WAIT": "wait"
}

# Botões do mouse
MOUSE_BUTTONS = {
    "LEFT": "left",
    "RIGHT": "right",
    "MIDDLE": "middle"
}

# Valores de fallback
FALLBACK_MOUSE_POS = (100, 100)

# Timeouts e delays padrão (em segundos)
DEFAULT_TIMEOUTS = {
    "PLAYBACK_DELAY": 0.2,
    "PLAYBACK_TIMEOUT": 2.5,
    "RECORD_INTERVAL": 0.1,
    "MOUSE_CLICK_DELAY": 0.2,
    "MIN_MOUSE_INTERVAL": 0.3
}

# Limites do sistema
LIMITS = {
    "MAX_RECURSION_DEPTH": 5,
    "MAX_RETRY_ATTEMPTS": 3,
    "MAX_SEARCH_AREA": 50,
    "STUCK_THRESHOLD": 3,
    "CACHE_MAX_SIZE": 1000,
    "CACHE_TTL": 5.0
}

# Mensagens do sistema
MESSAGES = {
    "PRESS_ESC": "Pressione ESC para cancelar.",
    "PRESS_PAUSE": "Pressione {} para pausar/retomar.",
    "PRESS_TURBO": "Pressione F7 para ativar/desativar MODO TURBO ⚡",
    "PATHFINDING_ACTIVE": "⚡ PATHFINDING DINÂMICO A* ATIVO ⚡",
    "BOT_PAUSED": "Bot pausado. Estado salvo.",
    "BOT_RESUMED": "Bot retomado. Continuando execução...",
    "TURBO_ACTIVATED": "⚡ MODO TURBO ATIVADO - Reação ultra-rápida",
    "TURBO_DEACTIVATED": "Modo turbo desativado - Movimento normal"
}