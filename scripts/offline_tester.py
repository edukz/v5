"""
Sistema de teste offline para scripts JSON
Permite simular e visualizar caminhos sem estar no jogo
"""
import json
import time
import os
import sys
from typing import Dict, List, Tuple, Optional
from collections import deque

# Adicionar diretórios ao path
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'movement'))

from movement.movement_utils_simple import break_into_single_steps, get_direction
from utils.ui_logger import info, success, error, warning, header, separator

try:
    from beautiful_visualizer import BeautifulVisualizer, Colors, animate_path
    HAS_BEAUTIFUL_VIZ = True
except ImportError:
    HAS_BEAUTIFUL_VIZ = False
    warning("Visualizador bonito não disponível, usando ASCII simples")


class MockMemoryManager:
    """Mock do memory manager para testes offline"""
    def __init__(self, initial_position: Dict[str, int]):
        self.current_position = initial_position.copy()
        self.movement_history = [initial_position.copy()]
    
    def read_memory(self, address: int, data_type):
        """Simula leitura de memória retornando posição atual"""
        # Simular endereços de X, Y, Z
        if address == 0x1000:  # Mock X
            return self.current_position['x']
        elif address == 0x1004:  # Mock Y
            return self.current_position['y']
        elif address == 0x1008:  # Mock Z
            return self.current_position.get('z', 0)
        return 0
    
    def update_position(self, new_position: Dict[str, int]):
        """Atualiza posição simulada"""
        self.current_position = new_position.copy()
        self.movement_history.append(new_position.copy())


class PathVisualizer:
    """Visualizador de caminhos em ASCII"""
    
    def __init__(self, width: int = 80, height: int = 30):
        self.width = width
        self.height = height
        self.grid = []
        self.min_x = float('inf')
        self.max_x = float('-inf')
        self.min_y = float('inf')
        self.max_y = float('-inf')
    
    def analyze_path(self, coordinates: List[Dict[str, int]]):
        """Analisa o caminho para determinar bounds"""
        for coord in coordinates:
            self.min_x = min(self.min_x, coord['x'])
            self.max_x = max(self.max_x, coord['x'])
            self.min_y = min(self.min_y, coord['y'])
            self.max_y = max(self.max_y, coord['y'])
        
        # Adicionar margem
        self.min_x -= 2
        self.max_x += 2
        self.min_y -= 2
        self.max_y += 2
    
    def create_grid(self, coordinates: List[Dict[str, int]], 
                    current_pos: Optional[Dict[str, int]] = None) -> List[str]:
        """Cria grid ASCII do caminho"""
        # Calcular escala
        x_range = self.max_x - self.min_x + 1
        y_range = self.max_y - self.min_y + 1
        
        x_scale = max(1, x_range // self.width)
        y_scale = max(1, y_range // self.height)
        scale = max(x_scale, y_scale)
        
        # Criar grid vazio
        grid_width = min(self.width, x_range // scale)
        grid_height = min(self.height, y_range // scale)
        grid = [['.' for _ in range(grid_width)] for _ in range(grid_height)]
        
        # Plotar caminho
        for i, coord in enumerate(coordinates):
            x = (coord['x'] - self.min_x) // scale
            y = (coord['y'] - self.min_y) // scale
            
            if 0 <= x < grid_width and 0 <= y < grid_height:
                if i == 0:
                    grid[y][x] = 'S'  # Start
                elif i == len(coordinates) - 1:
                    grid[y][x] = 'E'  # End
                else:
                    grid[y][x] = '#'  # Path
        
        # Plotar posição atual se fornecida
        if current_pos:
            x = (current_pos['x'] - self.min_x) // scale
            y = (current_pos['y'] - self.min_y) // scale
            if 0 <= x < grid_width and 0 <= y < grid_height:
                grid[y][x] = '@'  # Current position
        
        # Converter para strings
        lines = []
        lines.append(f"Mapa ({self.min_x},{self.min_y}) até ({self.max_x},{self.max_y}) - Escala 1:{scale}")
        lines.append("+" + "-" * grid_width + "+")
        for row in grid:
            lines.append("|" + "".join(row) + "|")
        lines.append("+" + "-" * grid_width + "+")
        lines.append("Legenda: S=Início, E=Fim, #=Caminho, @=Posição Atual, .=Vazio")
        
        return lines


class OfflinePathTester:
    """Testador offline de caminhos"""
    
    def __init__(self):
        self.mock_memory = None
        self.visualizer = PathVisualizer()
        self.path_data = None
        self.current_step = 0
    
    def load_path(self, json_path: str) -> bool:
        """Carrega arquivo JSON de caminho"""
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Suportar formato antigo (array) e novo (objeto com coordinates)
            if isinstance(data, list):
                # Formato antigo - converter para novo formato
                self.path_data = {
                    'name': os.path.basename(json_path).replace('.json', ''),
                    'coordinates': data,
                    'loop': False  # Assumir que não é loop
                }
                info("📄 Formato antigo detectado, convertendo...")
            else:
                # Formato novo
                if 'coordinates' not in data:
                    error("❌ Arquivo JSON inválido: falta campo 'coordinates'")
                    return False
                self.path_data = data
            
            success(f"✅ Carregado: {self.path_data.get('name', 'Sem nome')}")
            info(f"   Coordenadas: {len(self.path_data['coordinates'])} pontos")
            if 'loop' in self.path_data:
                info(f"   Loop: {self.path_data['loop']}")
            
            # Inicializar mock memory com primeira posição
            first_pos = self.path_data['coordinates'][0]
            # Converter para formato consistente se necessário
            if 'type' in first_pos:
                # Remover type para mock memory
                first_pos = {'x': first_pos['x'], 'y': first_pos['y'], 'z': first_pos.get('z', 0)}
            self.mock_memory = MockMemoryManager(first_pos)
            
            return True
            
        except Exception as e:
            error(f"❌ Erro ao carregar {json_path}: {e}")
            return False
    
    def simulate_movement(self, speed: float = 1.0, show_visualization: bool = True, beautiful: bool = False):
        """Simula movimento pelo caminho"""
        if not self.path_data:
            error("❌ Nenhum caminho carregado!")
            return
        
        coordinates = self.path_data['coordinates']
        loop = self.path_data.get('loop', False)
        
        # Se solicitado visualização bonita e está disponível
        if beautiful and HAS_BEAUTIFUL_VIZ and show_visualization:
            try:
                # Converter coordenadas se necessário
                clean_coords = []
                for coord in coordinates:
                    if 'type' in coord:
                        clean_coords.append({'x': coord['x'], 'y': coord['y'], 'z': coord.get('z', 0)})
                    else:
                        clean_coords.append(coord)
                
                animate_path(clean_coords, speed=speed)
                return
            except Exception as e:
                error(f"Erro no visualizador bonito: {e}")
                warning("Voltando para visualização ASCII...")
        
        info("\n🎮 Iniciando simulação de movimento...")
        info(f"   Velocidade: {speed}x")
        info(f"   Visualização: {'Ativada' if show_visualization else 'Desativada'}")
        info("\n[Pressione Ctrl+C para parar]\n")
        
        # Analisar caminho para visualização
        if show_visualization:
            self.visualizer.analyze_path(coordinates)
        
        try:
            iteration = 0
            while True:
                iteration += 1
                if not loop and iteration > 1:
                    break
                
                separator()
                header(f"Iteração {iteration}")
                separator()
                
                for i in range(len(coordinates) - 1):
                    current = coordinates[i]
                    next_coord = coordinates[i + 1]
                    
                    # Quebrar em passos de 1 SQM
                    steps = break_into_single_steps(current, next_coord)
                    
                    for step_num, step in enumerate(steps):
                        # Simular movimento
                        self.mock_memory.update_position(step)
                        
                        # Determinar direção
                        prev_pos = self.mock_memory.movement_history[-2]
                        keys = get_direction(prev_pos, step)
                        
                        # Limpar tela (multiplataforma)
                        os.system('cls' if os.name == 'nt' else 'clear')
                        
                        # Mostrar informações
                        header(f"🎮 SIMULAÇÃO DE MOVIMENTO - Passo {self.current_step}")
                        separator()
                        info(f"Arquivo: {self.path_data.get('name', 'Sem nome')}")
                        info(f"Waypoint: {i+1}/{len(coordinates)-1}")
                        info(f"Sub-passo: {step_num+1}/{len(steps)}")
                        info(f"\nPosição atual: ({step['x']}, {step['y']}, {step.get('z', 0)})")
                        info(f"Teclas pressionadas: {', '.join(keys) if keys else 'Nenhuma'}")
                        
                        # Mostrar visualização
                        if show_visualization:
                            separator()
                            header("MAPA:")
                            separator()
                            grid_lines = self.visualizer.create_grid(coordinates, step)
                            for line in grid_lines:
                                info(line)
                        
                        # Estatísticas
                        separator()
                        header("ESTATÍSTICAS:")
                        separator()
                        info(f"Total de movimentos: {len(self.mock_memory.movement_history)}")
                        info(f"Distância percorrida: {self._calculate_total_distance()}")
                        
                        self.current_step += 1
                        
                        # Aguardar (simulando delay do movimento)
                        time.sleep(0.2 / speed)
                
                if not loop:
                    success("\n✅ Simulação concluída!")
                    break
                    
        except KeyboardInterrupt:
            warning("\n\n⏹️  Simulação interrompida!")
    
    def analyze_path(self):
        """Analisa o caminho e mostra estatísticas"""
        if not self.path_data:
            error("❌ Nenhum caminho carregado!")
            return
        
        coordinates = self.path_data['coordinates']
        
        header("\n📊 ANÁLISE DO CAMINHO")
        separator()
        info(f"Nome: {self.path_data.get('name', 'Sem nome')}")
        info(f"Pontos: {len(coordinates)}")
        info(f"Loop: {'Sim' if self.path_data.get('loop', False) else 'Não'}")
        
        # Calcular distâncias
        total_distance = 0
        max_jump = 0
        
        for i in range(len(coordinates) - 1):
            current = coordinates[i]
            next_coord = coordinates[i + 1]
            
            dx = abs(next_coord['x'] - current['x'])
            dy = abs(next_coord['y'] - current['y'])
            distance = max(dx, dy)  # Distância Chebyshev
            
            total_distance += distance
            max_jump = max(max_jump, distance)
        
        info(f"\nDistância total: {total_distance} SQMs")
        info(f"Distância média por waypoint: {total_distance / (len(coordinates)-1):.2f} SQMs")
        info(f"Maior salto: {max_jump} SQMs")
        
        # Analisar alturas se tiver Z
        if all('z' in coord for coord in coordinates):
            z_values = [coord['z'] for coord in coordinates]
            info(f"\nAlturas (Z):")
            info(f"  Mínima: {min(z_values)}")
            info(f"  Máxima: {max(z_values)}")
            info(f"  Variações de altura: {len(set(z_values))}")
        
        # Tempo estimado
        estimated_time = total_distance * 0.2  # ~200ms por SQM
        info(f"\nTempo estimado: {estimated_time:.1f} segundos ({estimated_time/60:.1f} minutos)")
        
        # Visualização completa
        separator()
        header("VISUALIZAÇÃO COMPLETA DO CAMINHO:")
        separator()
        self.visualizer.analyze_path(coordinates)
        grid_lines = self.visualizer.create_grid(coordinates)
        for line in grid_lines:
            info(line)
    
    def _calculate_total_distance(self) -> int:
        """Calcula distância total percorrida"""
        total = 0
        history = self.mock_memory.movement_history
        
        for i in range(1, len(history)):
            prev = history[i-1]
            curr = history[i]
            dx = abs(curr['x'] - prev['x'])
            dy = abs(curr['y'] - prev['y'])
            total += max(dx, dy)
        
        return total
    
    def interactive_mode(self):
        """Modo interativo para testar passo a passo"""
        if not self.path_data:
            error("❌ Nenhum caminho carregado!")
            return
        
        coordinates = self.path_data['coordinates']
        current_index = 0
        
        header("\n🎮 MODO INTERATIVO")
        info("Comandos: [n]ext, [p]revious, [g]oto, [r]eset, [q]uit")
        
        while True:
            # Mostrar estado atual
            current = coordinates[current_index]
            info(f"\nPosição {current_index+1}/{len(coordinates)}: ({current['x']}, {current['y']}, {current.get('z', 0)})")
            
            # Mostrar próximo movimento se não for o último
            if current_index < len(coordinates) - 1:
                next_coord = coordinates[current_index + 1]
                dx = next_coord['x'] - current['x']
                dy = next_coord['y'] - current['y']
                info(f"Próximo movimento: ({dx:+d}, {dy:+d})")
            
            # Aguardar comando
            cmd = input("\nComando: ").lower().strip()
            
            if cmd == 'n' or cmd == 'next':
                if current_index < len(coordinates) - 1:
                    current_index += 1
                else:
                    warning("Já está no final!")
            
            elif cmd == 'p' or cmd == 'previous':
                if current_index > 0:
                    current_index -= 1
                else:
                    warning("Já está no início!")
            
            elif cmd.startswith('g') or cmd.startswith('goto'):
                try:
                    parts = cmd.split()
                    if len(parts) > 1:
                        goto_index = int(parts[1]) - 1
                        if 0 <= goto_index < len(coordinates):
                            current_index = goto_index
                        else:
                            error(f"Índice inválido! Use 1-{len(coordinates)}")
                    else:
                        error("Use: goto <número>")
                except ValueError:
                    error("Número inválido!")
            
            elif cmd == 'r' or cmd == 'reset':
                current_index = 0
                success("Resetado para o início!")
            
            elif cmd == 'q' or cmd == 'quit':
                break
            
            else:
                error("Comando desconhecido!")


def main():
    """Função principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Testador offline de caminhos JSON')
    parser.add_argument('json_file', help='Arquivo JSON do caminho')
    parser.add_argument('--mode', choices=['simulate', 'analyze', 'interactive'], 
                       default='simulate', help='Modo de operação')
    parser.add_argument('--speed', type=float, default=1.0, 
                       help='Velocidade da simulação (1.0 = normal, 2.0 = 2x mais rápido)')
    parser.add_argument('--no-viz', action='store_true', 
                       help='Desabilitar visualização ASCII')
    
    args = parser.parse_args()
    
    # Criar testador
    tester = OfflinePathTester()
    
    # Carregar caminho
    if not tester.load_path(args.json_file):
        return
    
    # Executar modo selecionado
    if args.mode == 'simulate':
        tester.simulate_movement(speed=args.speed, show_visualization=not args.no_viz)
    elif args.mode == 'analyze':
        tester.analyze_path()
    elif args.mode == 'interactive':
        tester.interactive_mode()


if __name__ == "__main__":
    main()