"""
Utilitários para exibição e interface do usuário.
"""

import os
import sys
from typing import List, Optional
from datetime import datetime


class Colors:
    """Códigos ANSI para cores no terminal."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    
    # Cores básicas
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    
    # Cores de fundo
    BG_BLACK = '\033[40m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'
    BG_WHITE = '\033[47m'
    
    # Cores brilhantes
    BRIGHT_BLACK = '\033[90m'
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'
    BRIGHT_MAGENTA = '\033[95m'
    BRIGHT_CYAN = '\033[96m'
    BRIGHT_WHITE = '\033[97m'
    
    # Aliases comuns
    GRAY = BRIGHT_BLACK
    GREY = BRIGHT_BLACK


def clear_screen():
    """Limpa a tela do terminal."""
    try:
        # Windows
        if os.name == 'nt':
            os.system('cls')
        # Unix/Linux/Mac
        else:
            os.system('clear')
    except:
        # Fallback: imprimir várias linhas vazias
        print('\n' * 50)


def print_separator(char: str = "-", width: int = 60):
    """
    Imprime uma linha separadora.
    
    Args:
        char: Caractere para a linha
        width: Largura da linha
    """
    print(char * width)


def show_header(title: str, subtitle: str = "", width: int = 60):
    """
    Exibe cabeçalho formatado.
    
    Args:
        title: Título principal
        subtitle: Subtítulo opcional
        width: Largura do cabeçalho
    """
    print("=" * width)
    
    # Centralizar título
    padding = (width - len(title)) // 2
    print(" " * padding + title)
    
    if subtitle:
        # Centralizar subtítulo
        padding = (width - len(subtitle)) // 2
        print(" " * padding + subtitle)
    
    print("=" * width)


def show_menu_header(title: str, status: str = ""):
    """
    Exibe cabeçalho de menu com status.
    
    Args:
        title: Título do menu
        status: Status opcional
    """
    clear_screen()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print("\n" + "=" * 60)
    print(f"             {title}")
    if status:
        print(f"             Status: {status}")
    print(f"                {timestamp}")
    print("=" * 60)


def show_section(title: str, items: List[str] = None, width: int = 50):
    """
    Exibe uma seção com itens.
    
    Args:
        title: Título da seção
        items: Lista de itens
        width: Largura da seção
    """
    print(f"\n{title}")
    print("-" * len(title))
    
    if items:
        for item in items:
            print(f"  {item}")


def show_box(content: str, title: str = "", width: int = 50):
    """
    Exibe conteúdo em uma caixa.
    
    Args:
        content: Conteúdo a ser exibido
        title: Título opcional
        width: Largura da caixa
    """
    # Linha superior
    print("┌" + "─" * (width - 2) + "┐")
    
    # Título se fornecido
    if title:
        title_line = f"│ {title:<{width - 3}}│"
        print(title_line)
        print("├" + "─" * (width - 2) + "┤")
    
    # Conteúdo
    lines = content.split('\n')
    for line in lines:
        # Quebrar linha se muito longa
        while len(line) > width - 4:
            print(f"│ {line[:width-4]:<{width-3}}│")
            line = line[width-4:]
        
        print(f"│ {line:<{width-3}}│")
    
    # Linha inferior
    print("└" + "─" * (width - 2) + "┘")


def show_progress_bar(current: int, total: int, width: int = 40, prefix: str = "Progresso"):
    """
    Exibe barra de progresso.
    
    Args:
        current: Valor atual
        total: Valor total
        width: Largura da barra
        prefix: Texto antes da barra
    """
    if total == 0:
        percent = 0
    else:
        percent = (current / total) * 100
    
    filled = int(width * current // total) if total > 0 else 0
    bar = "█" * filled + "░" * (width - filled)
    
    print(f"\r{prefix}: [{bar}] {percent:.1f}% ({current}/{total})", end="", flush=True)


def show_status_line(message: str, status: str = "INFO", timestamp: bool = True):
    """
    Exibe linha de status formatada.
    
    Args:
        message: Mensagem a ser exibida
        status: Tipo de status (INFO, SUCCESS, WARNING, ERROR)
        timestamp: Se deve incluir timestamp
    """
    icons = {
        'INFO': 'ℹ️',
        'SUCCESS': '✅',
        'WARNING': '⚠️',
        'ERROR': '❌',
        'LOADING': '⏳'
    }
    
    icon = icons.get(status.upper(), 'ℹ️')
    
    if timestamp:
        time_str = datetime.now().strftime("%H:%M:%S")
        print(f"{icon} [{time_str}] {message}")
    else:
        print(f"{icon} {message}")


def show_table(headers: List[str], rows: List[List[str]], title: str = ""):
    """
    Exibe tabela formatada.
    
    Args:
        headers: Cabeçalhos das colunas
        rows: Dados das linhas
        title: Título opcional da tabela
    """
    if not headers or not rows:
        return
    
    # Calcular larguras das colunas
    col_widths = [len(header) for header in headers]
    
    for row in rows:
        for i, cell in enumerate(row):
            if i < len(col_widths):
                col_widths[i] = max(col_widths[i], len(str(cell)))
    
    # Título
    if title:
        print(f"\n{title}")
        print("-" * len(title))
    
    # Linha de separação superior
    separator = "+" + "+".join("-" * (width + 2) for width in col_widths) + "+"
    print(separator)
    
    # Cabeçalhos
    header_line = "|"
    for i, header in enumerate(headers):
        header_line += f" {header:<{col_widths[i]}} |"
    print(header_line)
    
    # Linha de separação
    print(separator)
    
    # Dados
    for row in rows:
        row_line = "|"
        for i, cell in enumerate(row):
            if i < len(col_widths):
                row_line += f" {str(cell):<{col_widths[i]}} |"
        print(row_line)
    
    # Linha de separação inferior
    print(separator)


def show_loading_animation(message: str = "Carregando", duration: int = 3):
    """
    Exibe animação de carregamento.
    
    Args:
        message: Mensagem de carregamento
        duration: Duração em segundos
    """
    import time
    
    animation = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    
    for i in range(duration * 10):  # 10 frames por segundo
        frame = animation[i % len(animation)]
        print(f"\r{frame} {message}...", end="", flush=True)
        time.sleep(0.1)
    
    print(f"\r✅ {message} concluído!    ")


def print_colored(text: str, color: str = "white"):
    """
    Imprime texto colorido (se suportado pelo terminal).
    
    Args:
        text: Texto a ser impresso
        color: Cor do texto
    """
    colors = {
        'black': '\033[30m',
        'red': '\033[31m',
        'green': '\033[32m',
        'yellow': '\033[33m',
        'blue': '\033[34m',
        'magenta': '\033[35m',
        'cyan': '\033[36m',
        'white': '\033[37m',
        'reset': '\033[0m'
    }
    
    if color.lower() in colors:
        print(f"{colors[color.lower()]}{text}{colors['reset']}")
    else:
        print(text)


def format_bytes(bytes_value: int) -> str:
    """
    Formata bytes em unidades legíveis.
    
    Args:
        bytes_value: Valor em bytes
        
    Returns:
        String formatada (ex: "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.1f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.1f} PB"


def format_duration(seconds: float) -> str:
    """
    Formata duração em formato legível.
    
    Args:
        seconds: Duração em segundos
        
    Returns:
        String formatada (ex: "2h 30m 15s")
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    
    minutes = int(seconds // 60)
    seconds = seconds % 60
    
    if minutes < 60:
        return f"{minutes}m {seconds:.0f}s"
    
    hours = minutes // 60
    minutes = minutes % 60
    
    return f"{hours}h {minutes}m"


def wait_for_key(message: str = "Pressione qualquer tecla para continuar..."):
    """
    Aguarda o usuário pressionar uma tecla.
    
    Args:
        message: Mensagem a ser exibida
    """
    print(message)
    try:
        input()
    except KeyboardInterrupt:
        print("\nOperação cancelada.")
    except:
        pass


def confirm_action(message: str) -> bool:
    """
    Solicita confirmação do usuário.
    
    Args:
        message: Mensagem de confirmação
        
    Returns:
        True se confirmado, False caso contrário
    """
    from utils.safe_input import safe_input_yes_no
    return safe_input_yes_no(f"{message} (s/n): ")


# Aliases para compatibilidade
cls = clear_screen
header = show_header
status = show_status_line
table = show_table