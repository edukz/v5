"""
Visualizador bonito com cores e emojis para os caminhos
"""
import os
import sys
import time
from typing import Dict, List, Tuple, Optional
import platform
from utils.ui_logger import info, success, error, warning, header, separator

# Códigos de cores ANSI
class Colors:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    
    # Cores de texto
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


class BeautifulVisualizer:
    """Visualizador bonito com cores e símbolos especiais"""
    
    def __init__(self, width: int = 50, height: int = 25):
        self.width = width
        self.height = height
        self.is_windows = platform.system() == 'Windows'
        
        # Configurar símbolos baseado no sistema
        if self.is_windows:
            # Símbolos que funcionam melhor no Windows
            self.symbols = {
                'player': '☺',
                'start': 'S',
                'end': 'E',
                'path': '•',
                'visited': '○',
                'empty': ' ',
                'wall': '█',
                'tree': '♠',
                'water': '~',
                'house': '⌂',
                'npc': '☻',
                'portal': '◊',
                'chest': '□'
            }
        else:
            # Emojis e símbolos Unicode para Linux/Mac
            self.symbols = {
                'player': '🧙',
                'start': '🟢',
                'end': '🏁',
                'path': '🟨',
                'visited': '👣',
                'empty': '🟫',
                'wall': '🧱',
                'tree': '🌲',
                'water': '💧',
                'house': '🏠',
                'npc': '👤',
                'portal': '🌀',
                'chest': '📦'
            }
    
    def create_beautiful_grid(self, coordinates: List[Dict[str, int]], 
                            current_pos: Optional[Dict[str, int]] = None,
                            visited: List[Dict[str, int]] = None,
                            obstacles: List[Tuple[int, int]] = None) -> List[str]:
        """Cria um grid bonito e colorido"""
        
        # Analisar bounds
        min_x = min(c['x'] for c in coordinates)
        max_x = max(c['x'] for c in coordinates)
        min_y = min(c['y'] for c in coordinates)
        max_y = max(c['y'] for c in coordinates)
        
        # Adicionar margem
        margin = 3
        min_x -= margin
        max_x += margin
        min_y -= margin
        max_y += margin
        
        # Calcular escala
        x_range = max_x - min_x + 1
        y_range = max_y - min_y + 1
        
        x_scale = max(1, x_range // self.width)
        y_scale = max(1, y_range // self.height)
        scale = max(x_scale, y_scale)
        
        # Dimensões do grid
        grid_width = min(self.width, x_range // scale)
        grid_height = min(self.height, y_range // scale)
        
        # Criar grid com decorações
        grid = []
        for y in range(grid_height):
            row = []
            for x in range(grid_width):
                # Adicionar algumas decorações aleatórias
                if (x + y) % 15 == 0 and x % 3 == 0:
                    row.append(('tree', Colors.GREEN))
                elif (x * y) % 23 == 0:
                    row.append(('house', Colors.YELLOW))
                else:
                    row.append(('empty', Colors.RESET))
            grid.append(row)
        
        # Adicionar obstáculos se fornecidos
        if obstacles:
            for ox, oy in obstacles:
                x = (ox - min_x) // scale
                y = (oy - min_y) // scale
                if 0 <= x < grid_width and 0 <= y < grid_height:
                    grid[y][x] = ('wall', Colors.RED)
        
        # Marcar posições visitadas
        if visited:
            for pos in visited:
                x = (pos['x'] - min_x) // scale
                y = (pos['y'] - min_y) // scale
                if 0 <= x < grid_width and 0 <= y < grid_height:
                    grid[y][x] = ('visited', Colors.BG_BLUE + Colors.WHITE)
        
        # Marcar o caminho
        for i, coord in enumerate(coordinates):
            x = (coord['x'] - min_x) // scale
            y = (coord['y'] - min_y) // scale
            
            if 0 <= x < grid_width and 0 <= y < grid_height:
                if i == 0:
                    grid[y][x] = ('start', Colors.BG_GREEN + Colors.BLACK)
                elif i == len(coordinates) - 1:
                    grid[y][x] = ('end', Colors.BG_RED + Colors.WHITE)
                else:
                    grid[y][x] = ('path', Colors.BG_YELLOW + Colors.BLACK)
        
        # Marcar posição atual
        if current_pos:
            x = (current_pos['x'] - min_x) // scale
            y = (current_pos['y'] - min_y) // scale
            if 0 <= x < grid_width and 0 <= y < grid_height:
                grid[y][x] = ('player', Colors.BG_MAGENTA + Colors.WHITE + Colors.BOLD)
        
        # Converter para strings com cores
        lines = []
        
        # Cabeçalho
        lines.append(f"{Colors.CYAN}╔{'═' * (grid_width + 2)}╗{Colors.RESET}")
        
        # Conteúdo
        for row in grid:
            line = f"{Colors.CYAN}║ {Colors.RESET}"
            for cell_type, color in row:
                symbol = self.symbols.get(cell_type, '?')
                line += f"{color}{symbol}{Colors.RESET}"
            line += f" {Colors.CYAN}║{Colors.RESET}"
            lines.append(line)
        
        # Rodapé
        lines.append(f"{Colors.CYAN}╚{'═' * (grid_width + 2)}╝{Colors.RESET}")
        
        return lines
    
    def create_status_panel(self, current_pos: Dict[str, int], 
                          step: int, total_steps: int,
                          distance_traveled: int,
                          speed: float = 1.0) -> List[str]:
        """Cria um painel de status bonito"""
        lines = []
        
        # Barra de progresso
        progress = step / total_steps if total_steps > 0 else 0
        bar_width = 30
        filled = int(bar_width * progress)
        bar = '█' * filled + '░' * (bar_width - filled)
        
        lines.append(f"{Colors.GREEN}╔{'═' * 50}╗{Colors.RESET}")
        lines.append(f"{Colors.GREEN}║{Colors.RESET} 🎮 {Colors.BOLD}POKÉMON BOT VISUALIZER{Colors.RESET}                    {Colors.GREEN}║{Colors.RESET}")
        lines.append(f"{Colors.GREEN}╠{'═' * 50}╣{Colors.RESET}")
        
        # Posição
        lines.append(f"{Colors.GREEN}║{Colors.RESET} 📍 Posição: {Colors.YELLOW}({current_pos['x']:4}, {current_pos['y']:4}){Colors.RESET}                    {Colors.GREEN}║{Colors.RESET}")
        
        # Progresso
        lines.append(f"{Colors.GREEN}║{Colors.RESET} 📊 Progresso: [{bar}] {progress*100:3.0f}% {Colors.GREEN}║{Colors.RESET}")
        lines.append(f"{Colors.GREEN}║{Colors.RESET}    Passo {Colors.CYAN}{step}/{total_steps}{Colors.RESET}                            {Colors.GREEN}║{Colors.RESET}")
        
        # Estatísticas
        lines.append(f"{Colors.GREEN}║{Colors.RESET} 🏃 Distância: {Colors.MAGENTA}{distance_traveled}{Colors.RESET} SQMs                      {Colors.GREEN}║{Colors.RESET}")
        lines.append(f"{Colors.GREEN}║{Colors.RESET} ⚡ Velocidade: {Colors.RED}{speed:.1f}x{Colors.RESET}                             {Colors.GREEN}║{Colors.RESET}")
        
        lines.append(f"{Colors.GREEN}╚{'═' * 50}╝{Colors.RESET}")
        
        return lines
    
    def create_legend(self) -> List[str]:
        """Cria uma legenda bonita"""
        lines = []
        
        lines.append(f"{Colors.BLUE}╔{'═' * 30}╗{Colors.RESET}")
        lines.append(f"{Colors.BLUE}║{Colors.RESET} {Colors.BOLD}LEGENDA{Colors.RESET}                     {Colors.BLUE}║{Colors.RESET}")
        lines.append(f"{Colors.BLUE}╠{'═' * 30}╣{Colors.RESET}")
        
        legend_items = [
            ('player', 'Você está aqui', Colors.MAGENTA),
            ('start', 'Início', Colors.GREEN),
            ('end', 'Fim', Colors.RED),
            ('path', 'Caminho', Colors.YELLOW),
            ('visited', 'Já visitado', Colors.BLUE),
            ('wall', 'Obstáculo', Colors.RED),
            ('tree', 'Árvore', Colors.GREEN),
            ('house', 'Casa', Colors.YELLOW)
        ]
        
        for symbol_key, description, color in legend_items:
            symbol = self.symbols[symbol_key]
            lines.append(f"{Colors.BLUE}║{Colors.RESET} {color}{symbol}{Colors.RESET} = {description:<20} {Colors.BLUE}║{Colors.RESET}")
        
        lines.append(f"{Colors.BLUE}╚{'═' * 30}╝{Colors.RESET}")
        
        return lines


def animate_path(coordinates: List[Dict[str, int]], speed: float = 1.0):
    """Anima um caminho com visualização bonita"""
    viz = BeautifulVisualizer()
    visited = []
    
    info(f"{Colors.YELLOW}Preparando visualização bonita...{Colors.RESET}")
    time.sleep(1)
    
    for i, pos in enumerate(coordinates):
        # Limpar tela
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Adicionar à lista de visitados
        visited.append(pos)
        
        # Criar visualização
        grid_lines = viz.create_beautiful_grid(
            coordinates, 
            current_pos=pos,
            visited=visited[:-1]  # Não marcar a posição atual como visitada
        )
        
        # Criar painel de status
        status_lines = viz.create_status_panel(
            pos, i + 1, len(coordinates),
            distance_traveled=i,
            speed=speed
        )
        
        # Criar legenda
        legend_lines = viz.create_legend()
        
        # Mostrar tudo
        for line in status_lines:
            info(line)
        info("")
        
        # Grid e legenda lado a lado se couber
        max_grid_width = max(len(line) for line in grid_lines)
        
        for j in range(max(len(grid_lines), len(legend_lines))):
            line_output = ""
            if j < len(grid_lines):
                line_output += grid_lines[j]
                # Add spaces for alignment
                spaces_needed = 75 - len(grid_lines[j])
                line_output += ' ' * max(0, spaces_needed)
            else:
                line_output += ' ' * 75
            
            if j < len(legend_lines):
                line_output += legend_lines[j]
            
            info(line_output)
        
        # Controles
        info(f"\n{Colors.CYAN}[Ctrl+C para parar] [Visualizando em {speed}x velocidade]{Colors.RESET}")
        
        # Aguardar
        time.sleep(0.5 / speed)
    
    success(f"\n{Colors.GREEN}✅ Visualização concluída!{Colors.RESET}")


if __name__ == "__main__":
    # Demo
    demo_path = [
        {'x': 0, 'y': 0},
        {'x': 1, 'y': 0},
        {'x': 2, 'y': 0},
        {'x': 3, 'y': 0},
        {'x': 3, 'y': 1},
        {'x': 3, 'y': 2},
        {'x': 3, 'y': 3},
        {'x': 2, 'y': 3},
        {'x': 1, 'y': 3},
        {'x': 0, 'y': 3},
        {'x': 0, 'y': 2},
        {'x': 0, 'y': 1},
        {'x': 0, 'y': 0},
    ]
    
    animate_path(demo_path, speed=1.0)