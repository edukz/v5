"""
Sistema de logs amigável para interface do usuário.
Filtra logs técnicos e exibe apenas informações relevantes.
"""
import logging
import sys
import os
from datetime import datetime
from typing import List, Dict, Optional
import threading
from contextlib import contextmanager
import io


class UserFriendlyLogger:
    """Logger que exibe apenas informações relevantes para o usuário."""
    
    def __init__(self):
        self.suppress_patterns = [
            "Template carregado:",
            "Total de templates carregados:",
            "inicializado com sucesso",
            "Hotkeys de ataque configuradas:",
            "Hotkeys de suporte configuradas:",
            "Timings configurados",
            "Recursos liberados",
            "Limpeza concluída",
            "INFO - Executando opção:",
            "DEBUG -",
            "Inicializando",
            "Carregando",
            "Configurando",
            # Capture system logs
            "Found trained model:",
            "Model loaded:",
            "Classes:",
            "Metadata carregado:",
            "Carregadas",
            "Processando template:",
            "Templates carregados com cache:",
            "Sessão de análise iniciada:",
            "Validando cache",
            "Cache válido",
            "Using cache for",
            "Cache hit for",
            "Processando imagem",
            "Templates disponíveis:",
            "Diretório de templates:",
            "Detector pronto",
            "Controller inicializado",
            "Templates loaded:",
            "Template loaded:",
            "Cache loaded:",
            "Loaded from cache:",
            "Analytics session started"
        ]
        
        self.user_messages = []
        self.lock = threading.Lock()
        self._setup_handler()
    
    def _setup_handler(self):
        """Configura handler personalizado para filtrar logs."""
        # Remover handlers existentes que possam estar poluindo
        root_logger = logging.getLogger()
        
        # Criar handler personalizado
        self.handler = UserFriendlyHandler(self)
        self.handler.setLevel(logging.INFO)
        
        # Adicionar a loggers específicos que queremos filtrar
        battle_loggers = [
            'PokemonDetector',
            'battle.hotkey_system', 
            'battle.battle_system',
            'bot_core.menu',
            'bot_core.controllers',
            # Capture system loggers
            'capture.capture_system',
            'capture.dead_pokemon_detector',
            'capture.yolo_detector',
            'capture.template_cache',
            'capture.priority_manager',
            'capture.capture_analytics',
            'capture.batch_capture_system',
            'capture.advanced_detector',
            'capture.visual_debugger',
            'capture.retry_system',
            'capture.offset_optimizer',
            'capture.enhanced_logger',
            'YOLOPokemonDetector'
        ]
        
        for logger_name in battle_loggers:
            logger = logging.getLogger(logger_name)
            logger.addHandler(self.handler)
            logger.propagate = False  # Evitar duplicação
    
    def should_suppress(self, message: str) -> bool:
        """Verifica se a mensagem deve ser suprimida."""
        return any(pattern in message for pattern in self.suppress_patterns)
    
    def add_user_message(self, level: str, message: str):
        """Adiciona mensagem relevante para o usuário."""
        with self.lock:
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            # Converter logs técnicos em mensagens amigáveis
            friendly_message = self._make_friendly(message)
            
            if friendly_message:
                self.user_messages.append({
                    'timestamp': timestamp,
                    'level': level,
                    'message': friendly_message
                })
                
                # Manter apenas últimas 10 mensagens
                if len(self.user_messages) > 10:
                    self.user_messages.pop(0)
    
    def _make_friendly(self, message: str) -> Optional[str]:
        """Converte mensagens técnicas em mensagens amigáveis."""
        # Mapeamento de mensagens técnicas para amigáveis
        friendly_mappings = {
            "Sistema não pode capturar": "⚠️ Sistema de captura indisponível",
            "Processo não encontrado": "❌ Jogo não detectado",
            "Erro ao carregar": "❌ Erro ao carregar arquivo",
            "Coordenadas não configuradas": "⚙️ Configure as coordenadas primeiro",
            "Path executado com sucesso": "✅ Caminho executado",
            "Erro na execução": "❌ Erro na execução",
            "Gravação iniciada": "🔴 Gravação iniciada",
            "Gravação parada": "⏹️ Gravação finalizada",
            "Reprodução iniciada": "▶️ Reprodução iniciada",
            "Reprodução parada": "⏸️ Reprodução pausada",
            "Sistema ativado": "✅ Sistema ativado",
            "Sistema desativado": "❌ Sistema desativado",
            # Capture system messages
            "Detectando pokémons mortos": "🔍 Procurando pokémons...",
            "pokémons detectados": "🎯 Pokémons encontrados",
            "Nenhum pokémon detectado": "❌ Nenhum pokémon encontrado",
            "Capturando pokémon": "🎯 Capturando...",
            "Captura bem-sucedida": "✅ Pokémon capturado!",
            "Captura falhou": "❌ Captura falhou",
            "Templates recarregados": "🔄 Templates atualizados",
            "Sistema de captura pronto": "✅ Sistema de captura pronto",
            "Inicializando captura": "⏳ Preparando captura..."
        }
        
        # Verificar mapeamentos diretos
        for tech_msg, friendly_msg in friendly_mappings.items():
            if tech_msg in message:
                return friendly_msg
        
        # Filtrar mensagens que começam com padrões técnicos
        technical_prefixes = [
            "Executando opção:",
            "Controller inicializado",
            "Método chamado:",
            "Validação de",
            "Carregando configuração",
            "Salvando configuração"
        ]
        
        for prefix in technical_prefixes:
            if message.startswith(prefix):
                return None
        
        # Se chegou até aqui, pode ser uma mensagem importante
        # Limpar um pouco a formatação
        clean_message = message.replace("bot_core.controllers.", "")
        clean_message = clean_message.replace("analytics.", "")
        clean_message = clean_message.replace("capture.", "")
        
        return clean_message
    
    def get_recent_messages(self, count: int = 5) -> List[Dict]:
        """Retorna mensagens recentes."""
        with self.lock:
            return self.user_messages[-count:]
    
    def clear_messages(self):
        """Limpa todas as mensagens."""
        with self.lock:
            self.user_messages.clear()
    
    def display_recent_messages(self):
        """Exibe mensagens recentes de forma organizada."""
        messages = self.get_recent_messages()
        
        if messages:
            print("\n" + "─" * 50)
            print("📋 Atividade Recente:")
            for msg in messages:
                icon = self._get_level_icon(msg['level'])
                print(f"  {icon} [{msg['timestamp']}] {msg['message']}")
            print("─" * 50)
    
    def _get_level_icon(self, level: str) -> str:
        """Retorna ícone baseado no nível do log."""
        icons = {
            'INFO': 'ℹ️',
            'WARNING': '⚠️',
            'ERROR': '❌',
            'SUCCESS': '✅',
            'DEBUG': '🔧'
        }
        return icons.get(level, 'ℹ️')


class UserFriendlyHandler(logging.Handler):
    """Handler customizado que filtra logs para o usuário."""
    
    def __init__(self, ui_logger: UserFriendlyLogger):
        super().__init__()
        self.ui_logger = ui_logger
    
    def emit(self, record):
        """Processa o log record."""
        try:
            message = self.format(record)
            
            # Verificar se deve suprimir
            if not self.ui_logger.should_suppress(message):
                level = 'ERROR' if record.levelno >= logging.ERROR else \
                       'WARNING' if record.levelno >= logging.WARNING else 'INFO'
                
                self.ui_logger.add_user_message(level, message)
                
        except Exception:
            self.handleError(record)


# Instância global
ui_logger = UserFriendlyLogger()


def setup_clean_logging():
    """Configura logging limpo para a interface."""
    # Reduzir nível de logging para módulos específicos
    noisy_loggers = [
        'PokemonDetector',
        'battle.hotkey_system', 
        'battle.battle_system',
        'capture.dead_pokemon_detector',
        'capture.capture_system',
        'capture.yolo_detector',
        'capture.template_cache',
        'capture.priority_manager',
        'capture.capture_analytics',
        'capture.batch_capture_system',
        'capture.advanced_detector',
        'capture.visual_debugger',
        'capture.retry_system',
        'capture.offset_optimizer',
        'capture.enhanced_logger',
        'YOLOPokemonDetector',
        'movement',
        'pathfinding'
    ]
    
    for logger_name in noisy_loggers:
        logger = logging.getLogger(logger_name)
        logger.setLevel(logging.WARNING)  # Só mostra warnings e erros
    
    return ui_logger


def show_status(message: str, level: str = 'INFO'):
    """Mostra status amigável para o usuário."""
    icons = {
        'INFO': 'ℹ️',
        'SUCCESS': '✅', 
        'WARNING': '⚠️',
        'ERROR': '❌',
        'LOADING': '⏳'
    }
    
    icon = icons.get(level, 'ℹ️')
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"{icon} [{timestamp}] {message}")


def clear_screen_area(lines: int = 5):
    """Limpa uma área da tela para reduzir poluição visual."""
    for _ in range(lines):
        print("\r" + " " * 80 + "\r", end="")


def success(message: str):
    """Exibe mensagem de sucesso."""
    show_status(message, 'SUCCESS')


def warning(message: str):
    """Exibe mensagem de aviso.""" 
    show_status(message, 'WARNING')


def error(message: str):
    """Exibe mensagem de erro."""
    show_status(message, 'ERROR')


def info(message: str):
    """Exibe mensagem informativa."""
    show_status(message, 'INFO')


def loading(message: str):
    """Exibe mensagem de carregamento."""
    show_status(message, 'LOADING')


# Aliases para compatibilidade
ui_info = info
ui_success = success
ui_warning = warning
ui_error = error
ui_loading = loading


def header(title: str, width: int = 60):
    """Exibe cabeçalho formatado."""
    print(f"\n{'='*width}")
    print(f"{title:^{width}}")
    print(f"{'='*width}")


def separator(char: str = "-", width: int = 50):
    """Exibe separador."""
    print(char * width)


def menu_title(title: str, emoji: str = "📋"):
    """Exibe título de menu formatado."""
    print(f"\n{emoji} {title}")
    print("-" * (len(title) + 4))


def status_line(label: str, value: str, emoji: str = ""):
    """Exibe linha de status formatada."""
    if emoji:
        print(f"{emoji} {label}: {value}")
    else:
        print(f"• {label}: {value}")


def progress(message: str, current: int = None, total: int = None):
    """Exibe progresso."""
    if current is not None and total is not None:
        percentage = (current / total) * 100
        print(f"📊 {message} ({current}/{total} - {percentage:.1f}%)")
    else:
        print(f"⏳ {message}")


def choice_prompt(message: str, options: list = None):
    """Prompt para escolha do usuário."""
    print(f"\n❓ {message}")
    if options:
        for i, option in enumerate(options, 1):
            print(f"  {i}. {option}")


def table_row(columns: list, widths: list = None):
    """Exibe linha de tabela formatada."""
    if widths:
        row = " | ".join(f"{str(col):<{w}}" for col, w in zip(columns, widths))
    else:
        row = " | ".join(str(col) for col in columns)
    print(row)


def debug_print(message: str, enabled: bool = True):
    """Print condicional para debug."""
    if enabled:
        print(f"🔧 DEBUG: {message}")


# Funções para substituir prints comuns de formatação
def print_separator(char: str = "=", width: int = 60):
    """Substitui print('='*60)."""
    separator(char, width)


def print_header(title: str, width: int = 60):
    """Substitui prints de cabeçalho."""
    header(title, width)


def print_status(message: str):
    """Substitui prints de status genéricos."""
    info(message)


@contextmanager
def suppress_stdout():
    """Context manager to temporarily suppress stdout."""
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
        yield
    finally:
        sys.stdout = old_stdout


@contextmanager 
def quiet_import():
    """Context manager to suppress output during imports."""
    with suppress_stdout():
        # Also suppress stderr for completeness
        old_stderr = sys.stderr
        sys.stderr = io.StringIO()
        try:
            yield
        finally:
            sys.stderr = old_stderr


if __name__ == "__main__":
    # Teste do sistema
    setup_clean_logging()
    
    # Simular alguns logs
    success("Sistema inicializado")
    info("Carregando configurações...")
    warning("Coordenadas não configuradas")
    error("Falha na conexão")
    
    ui_logger.display_recent_messages()