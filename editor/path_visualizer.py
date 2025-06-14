"""
Visualizador ASCII para caminhos.
Mostra o caminho de forma visual no terminal.
"""
import math
from typing import List, Dict, Tuple, Optional


class PathVisualizer:
    """Visualiza caminhos em formato ASCII."""
    
    # Símbolos direcionais
    SYMBOLS = {
        'right': '→',
        'left': '←',
        'up': '↑',
        'down': '↓',
        'up_right': '↗',
        'up_left': '↖',
        'down_right': '↘',
        'down_left': '↙',
        'start': 'S',
        'end': 'E',
        'checkpoint': 'C',
        'waypoint': '•',
        'empty': ' ',
        'path': '·'
    }
    
    def __init__(self, path_data: List[Dict]):
        """
        Inicializa o visualizador.
        
        Args:
            path_data: Lista de pontos do caminho
        """
        self.path_data = path_data
        self.min_x = 0
        self.max_x = 0
        self.min_y = 0
        self.max_y = 0
        self._calculate_bounds()
    
    def _calculate_bounds(self):
        """Calcula os limites do caminho."""
        if not self.path_data:
            return
        
        # Filtra pontos que têm coordenadas x e y válidas
        valid_points = [p for p in self.path_data if 'x' in p and 'y' in p and 
                       isinstance(p['x'], (int, float)) and isinstance(p['y'], (int, float))]
        
        if not valid_points:
            self.min_x = self.max_x = self.min_y = self.max_y = 0
            return
        
        self.min_x = min(p['x'] for p in valid_points)
        self.max_x = max(p['x'] for p in valid_points)
        self.min_y = min(p['y'] for p in valid_points)
        self.max_y = max(p['y'] for p in valid_points)
    
    def visualize_full_path(self, max_width: int = 80, max_height: int = 30) -> str:
        """
        Visualiza o caminho completo em ASCII.
        
        Args:
            max_width: Largura máxima da visualização
            max_height: Altura máxima da visualização
            
        Returns:
            String com a visualização ASCII
        """
        if not self.path_data:
            return "Caminho vazio!"
        
        # Calcula escala
        width = self.max_x - self.min_x + 1
        height = self.max_y - self.min_y + 1
        
        scale_x = max(1, width // max_width)
        scale_y = max(1, height // max_height)
        scale = max(scale_x, scale_y)
        
        # Cria grid
        grid_width = min(max_width, width // scale + 1)
        grid_height = min(max_height, height // scale + 1)
        grid = [[self.SYMBOLS['empty'] for _ in range(grid_width)] 
                for _ in range(grid_height)]
        
        # Mapeia pontos para o grid
        point_map = {}
        for i, point in enumerate(self.path_data):
            # Verifica se o ponto tem coordenadas válidas
            if not ('x' in point and 'y' in point):
                continue
                
            grid_x = (point['x'] - self.min_x) // scale
            grid_y = (point['y'] - self.min_y) // scale
            
            if 0 <= grid_x < grid_width and 0 <= grid_y < grid_height:
                if i == 0:
                    grid[grid_y][grid_x] = self.SYMBOLS['start']
                elif i == len(self.path_data) - 1:
                    grid[grid_y][grid_x] = self.SYMBOLS['end']
                elif 'checkpoint' in point:
                    grid[grid_y][grid_x] = self.SYMBOLS['checkpoint']
                else:
                    # Calcula direção
                    if i < len(self.path_data) - 1:
                        next_point = self.path_data[i + 1]
                        direction = self._get_direction(point, next_point)
                        grid[grid_y][grid_x] = self.SYMBOLS.get(direction, self.SYMBOLS['waypoint'])
                    else:
                        grid[grid_y][grid_x] = self.SYMBOLS['waypoint']
                
                point_map[(grid_x, grid_y)] = i
        
        # Conecta pontos com linha pontilhada
        for i in range(len(self.path_data) - 1):
            p1 = self.path_data[i]
            p2 = self.path_data[i + 1]
            # _draw_line já tem validação interna
            self._draw_line(grid, p1, p2, scale)
        
        # Cria visualização
        result = []
        result.append("╔" + "═" * (grid_width + 2) + "╗")
        result.append("║ " + "MAPA DO CAMINHO".center(grid_width) + " ║")
        result.append("╠" + "═" * (grid_width + 2) + "╣")
        
        for row in grid:
            result.append("║ " + "".join(row) + " ║")
        
        result.append("╚" + "═" * (grid_width + 2) + "╝")
        
        # Adiciona legenda
        result.append("\nLegenda:")
        result.append(f"  {self.SYMBOLS['start']} = Início")
        result.append(f"  {self.SYMBOLS['end']} = Fim")
        result.append(f"  {self.SYMBOLS['checkpoint']} = Checkpoint")
        result.append(f"  {self.SYMBOLS['path']} = Caminho")
        result.append(f"\nEscala: 1:{scale}")
        
        return "\n".join(result)
    
    def visualize_segment(self, start_idx: int, end_idx: int, context: int = 5) -> str:
        """
        Visualiza um segmento específico do caminho.
        
        Args:
            start_idx: Índice inicial
            end_idx: Índice final
            context: Pontos extras antes/depois para contexto
            
        Returns:
            String com a visualização
        """
        # Ajusta índices
        start = max(0, start_idx - context)
        end = min(len(self.path_data) - 1, end_idx + context)
        
        result = []
        result.append(f"\n📍 Segmento: pontos {start_idx} a {end_idx}")
        result.append("─" * 50)
        
        for i in range(start, end + 1):
            point = self.path_data[i]
            prefix = "  "
            
            if i == start_idx:
                prefix = "┌→"
            elif i == end_idx:
                prefix = "└→"
            elif start_idx < i < end_idx:
                prefix = "│ "
            
            # Direção
            direction = ""
            if i < len(self.path_data) - 1:
                next_point = self.path_data[i + 1]
                dir_symbol = self._get_direction_symbol(point, next_point)
                direction = f" {dir_symbol}"
            
            # Checkpoint
            checkpoint = ""
            if 'checkpoint' in point:
                checkpoint = f" [{point['checkpoint']}]"
            
            result.append(f"{prefix} {i:3d}. ({point['x']:4d}, {point['y']:4d}){direction}{checkpoint}")
        
        return "\n".join(result)
    
    def visualize_points_list(self, start: int = 0, count: int = 10) -> str:
        """
        Lista pontos em formato tabular.
        
        Args:
            start: Índice inicial
            count: Quantidade de pontos
            
        Returns:
            String com a lista
        """
        end = min(start + count, len(self.path_data))
        
        result = []
        result.append("\n┌─────┬───────────────┬─────┬──────────┐")
        result.append("│ Idx │  Coordenadas  │ Dir │   Info   │")
        result.append("├─────┼───────────────┼─────┼──────────┤")
        
        for i in range(start, end):
            point = self.path_data[i]
            
            # Coordenadas
            if 'x' in point and 'y' in point:
                coords = f"({point['x']}, {point['y']})"
            else:
                coords = "(sem coordenadas)"
            
            # Direção
            direction = " "
            if i < len(self.path_data) - 1:
                next_point = self.path_data[i + 1]
                # _get_direction_symbol já tem validação interna via _get_direction
                direction = self._get_direction_symbol(point, next_point)
            
            # Info adicional
            info = ""
            if i == 0:
                info = "INÍCIO"
            elif i == len(self.path_data) - 1:
                info = "FIM"
            elif 'checkpoint' in point:
                info = point['checkpoint'][:8]  # Limita tamanho
            elif point.get('type') == 'click':
                info = "CLICK"
            elif point.get('type') == 'wait':
                info = f"WAIT {point.get('time', 1)}s"
            
            result.append(f"│{i:4d} │ {coords:13s} │  {direction}  │ {info:8s} │")
        
        result.append("└─────┴───────────────┴─────┴──────────┘")
        
        # Navegação
        if start > 0 or end < len(self.path_data):
            nav = []
            if start > 0:
                nav.append("[P] Anterior")
            if end < len(self.path_data):
                nav.append("[N] Próximo")
            result.append("\n" + "  ".join(nav))
        
        return "\n".join(result)
    
    def find_sharp_turns(self, threshold: float = 90) -> List[Tuple[int, float]]:
        """
        Encontra curvas bruscas no caminho.
        
        Args:
            threshold: Ângulo mínimo para considerar brusco
            
        Returns:
            Lista de (índice, ângulo)
        """
        sharp_turns = []
        
        for i in range(1, len(self.path_data) - 1):
            prev = self.path_data[i - 1]
            curr = self.path_data[i]
            next_p = self.path_data[i + 1]
            
            angle = self._calculate_angle(prev, curr, next_p)
            if angle < threshold:
                sharp_turns.append((i, angle))
        
        return sharp_turns
    
    def _get_direction(self, p1: Dict, p2: Dict) -> str:
        """Calcula direção entre dois pontos."""
        # Verifica se ambos os pontos têm coordenadas válidas
        if not all('x' in p and 'y' in p for p in [p1, p2]):
            return 'waypoint'  # Retorna símbolo padrão se não tiver coordenadas
        
        dx = p2['x'] - p1['x']
        dy = p2['y'] - p1['y']
        
        if dx > 0 and dy == 0:
            return 'right'
        elif dx < 0 and dy == 0:
            return 'left'
        elif dx == 0 and dy > 0:
            return 'down'
        elif dx == 0 and dy < 0:
            return 'up'
        elif dx > 0 and dy < 0:
            return 'up_right'
        elif dx < 0 and dy < 0:
            return 'up_left'
        elif dx > 0 and dy > 0:
            return 'down_right'
        elif dx < 0 and dy > 0:
            return 'down_left'
        else:
            return 'waypoint'
    
    def _get_direction_symbol(self, p1: Dict, p2: Dict) -> str:
        """Retorna símbolo direcional."""
        direction = self._get_direction(p1, p2)
        return self.SYMBOLS.get(direction, self.SYMBOLS['waypoint'])
    
    def _draw_line(self, grid: List[List[str]], p1: Dict, p2: Dict, scale: int):
        """Desenha linha entre dois pontos no grid."""
        # Verifica se ambos os pontos têm coordenadas válidas
        if not all('x' in p and 'y' in p for p in [p1, p2]):
            return
        
        x1 = (p1['x'] - self.min_x) // scale
        y1 = (p1['y'] - self.min_y) // scale
        x2 = (p2['x'] - self.min_x) // scale
        y2 = (p2['y'] - self.min_y) // scale
        
        # Bresenham simplificado
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy
        
        while True:
            if (0 <= x1 < len(grid[0]) and 0 <= y1 < len(grid) and 
                grid[y1][x1] == self.SYMBOLS['empty']):
                grid[y1][x1] = self.SYMBOLS['path']
            
            if x1 == x2 and y1 == y2:
                break
            
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x1 += sx
            if e2 < dx:
                err += dx
                y1 += sy
    
    def _calculate_angle(self, p1: Dict, p2: Dict, p3: Dict) -> float:
        """Calcula ângulo entre três pontos."""
        # Verifica se todos os pontos têm coordenadas válidas
        if not all('x' in p and 'y' in p for p in [p1, p2, p3]):
            return 180  # Retorna ângulo neutro se não tiver coordenadas
        
        v1 = (p2['x'] - p1['x'], p2['y'] - p1['y'])
        v2 = (p3['x'] - p2['x'], p3['y'] - p2['y'])
        
        if v1 == (0, 0) or v2 == (0, 0):
            return 180
        
        dot = v1[0] * v2[0] + v1[1] * v2[1]
        mag1 = math.sqrt(v1[0]**2 + v1[1]**2)
        mag2 = math.sqrt(v2[0]**2 + v2[1]**2)
        
        if mag1 * mag2 == 0:
            return 180
        
        cos_angle = dot / (mag1 * mag2)
        cos_angle = max(-1, min(1, cos_angle))
        
        return math.degrees(math.acos(cos_angle))