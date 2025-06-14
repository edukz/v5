"""
Funções auxiliares para exibição de informações.
"""
import os
from typing import List, Dict, Any


def format_file_size(size_bytes: int) -> str:
    """
    Formata tamanho de arquivo em formato legível.
    
    Args:
        size_bytes: Tamanho em bytes
        
    Returns:
        String formatada (ex: "1.5 KB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def format_duration(seconds: float) -> str:
    """
    Formata duração em segundos para formato legível.
    
    Args:
        seconds: Duração em segundos
        
    Returns:
        String formatada (ex: "1h 23m 45s")
    """
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        if secs > 0:
            return f"{hours}h {minutes}m {secs}s"
        return f"{hours}h {minutes}m"


def format_percentage(value: float, total: float) -> str:
    """
    Formata valor como porcentagem.
    
    Args:
        value: Valor atual
        total: Valor total
        
    Returns:
        String formatada (ex: "75.5%")
    """
    if total == 0:
        return "0.0%"
    percentage = (value / total) * 100
    return f"{percentage:.1f}%"


def print_table(headers: List[str], rows: List[List[Any]], 
                widths: List[int] = None):
    """
    Imprime uma tabela formatada.
    
    Args:
        headers: Lista de cabeçalhos
        rows: Lista de linhas (cada linha é uma lista)
        widths: Larguras customizadas para cada coluna
    """
    if not rows:
        print("(Tabela vazia)")
        return
    
    # Calcular larguras se não fornecidas
    if widths is None:
        widths = []
        for i in range(len(headers)):
            max_width = len(str(headers[i]))
            for row in rows:
                if i < len(row):
                    max_width = max(max_width, len(str(row[i])))
            widths.append(max_width + 2)
    
    # Imprimir cabeçalho
    header_line = ""
    for i, header in enumerate(headers):
        header_line += str(header).ljust(widths[i])
    print(header_line)
    print("-" * sum(widths))
    
    # Imprimir linhas
    for row in rows:
        line = ""
        for i, cell in enumerate(row):
            if i < len(widths):
                line += str(cell).ljust(widths[i])
        print(line)


def print_progress_bar(current: int, total: int, width: int = 50, 
                      prefix: str = "Progress", suffix: str = ""):
    """
    Imprime uma barra de progresso.
    
    Args:
        current: Valor atual
        total: Valor total
        width: Largura da barra
        prefix: Texto antes da barra
        suffix: Texto depois da barra
    """
    if total == 0:
        percent = 0
    else:
        percent = int((current / total) * 100)
    
    filled = int(width * current // total) if total > 0 else 0
    bar = "█" * filled + "░" * (width - filled)
    
    print(f"\r{prefix} |{bar}| {percent}% {suffix}", end="", flush=True)
    
    if current >= total:
        print()  # Nova linha ao completar


def format_path_name(path_file: str) -> str:
    """
    Formata nome de arquivo de caminho para exibição.
    
    Args:
        path_file: Nome do arquivo
        
    Returns:
        Nome formatado sem extensão
    """
    name = os.path.splitext(path_file)[0]
    # Substituir underscores por espaços
    name = name.replace('_', ' ')
    # Capitalizar palavras
    return name.title()


def print_colored(text: str, color: str = "default"):
    """
    Imprime texto colorido (se o terminal suportar).
    
    Args:
        text: Texto a imprimir
        color: Nome da cor (red, green, yellow, blue, etc)
    """
    colors = {
        'red': '\033[91m',
        'green': '\033[92m',
        'yellow': '\033[93m',
        'blue': '\033[94m',
        'magenta': '\033[95m',
        'cyan': '\033[96m',
        'white': '\033[97m',
        'default': '\033[0m'
    }
    
    color_code = colors.get(color, colors['default'])
    reset_code = colors['default']
    
    print(f"{color_code}{text}{reset_code}")


def clear_line():
    """Limpa a linha atual do terminal."""
    print('\r' + ' ' * 80 + '\r', end='', flush=True)


def display_info(message: str):
    """
    Exibe uma mensagem informativa.
    
    Args:
        message: Mensagem a exibir
    """
    print_colored(message, 'cyan')


def display_success(message: str):
    """
    Exibe uma mensagem de sucesso.
    
    Args:
        message: Mensagem a exibir
    """
    print_colored(message, 'green')


def display_error(message: str):
    """
    Exibe uma mensagem de erro.
    
    Args:
        message: Mensagem a exibir
    """
    print_colored(message, 'red')


def display_warning(message: str):
    """
    Exibe uma mensagem de aviso.
    
    Args:
        message: Mensagem a exibir
    """
    print_colored(message, 'yellow')