"""
Menu do editor de caminhos.
"""
from bot_core.menu.base_menu import BaseMenu
from utils.display_utils import clear_screen
from editor.path_editor import PathEditor
from editor.path_visualizer import PathVisualizer
import os

def display_header(title):
    """Exibe cabeçalho."""
    clear_screen()
    print(f"\n{title}")
    print("=" * len(title))

def display_info(message):
    """Exibe informação."""
    print(f"ℹ️ {message}")

def display_success(message):
    """Exibe sucesso."""
    print(f"✅ {message}")

def display_error(message):
    """Exibe erro."""
    print(f"❌ {message}")

def display_warning(message):
    """Exibe aviso."""
    print(f"⚠️ {message}")

def get_safe_input(prompt, input_type=str, allow_empty=False):
    """Obter input seguro."""
    try:
        user_input = input(f"{prompt}: ").strip()
        if not user_input and not allow_empty:
            return None
        if input_type == int:
            return int(user_input) if user_input else None
        if input_type == float:
            return float(user_input) if user_input else None
        return user_input if user_input else (None if not allow_empty else "")
    except (ValueError, KeyboardInterrupt, EOFError):
        return None


class EditorMenu(BaseMenu):
    """Menu do editor visual de caminhos."""
    
    def __init__(self, path_controller=None):
        super().__init__("EDITOR DE CAMINHOS")
        self.path_controller = path_controller
        self.editor = None
        self.visualizer = None
        self.current_file = None
        self.path_name = None
        
    def _setup_options(self):
        """Configura as opções do menu."""
        self.add_option('1', '📂 Abrir Caminho', self._open_path)
        self.add_option('2', '👁️ Visualizar Caminho', self._visualize_path)
        self.add_option('3', '➕ Adicionar Ponto', self._add_point)
        self.add_option('4', '➖ Remover Ponto', self._remove_point)
        self.add_option('5', '🔄 Mover Ponto', self._move_point)
        self.add_option('6', '🎨 Suavizar Segmento', self._smooth_segment)
        self.add_option('7', '⚡ Otimizar Caminho', self._optimize_path)
        self.add_option('8', '🏁 Adicionar Checkpoint', self._add_checkpoint)
        self.add_option('9', '📊 Estatísticas', self._show_statistics)
        self.add_option('10', '💾 Salvar Caminho', self._save_path)
        self.add_option('11', '↩️ Desfazer', self._undo)
        self.add_option('12', '↪️ Refazer', self._redo)
        self.add_option('0', '🔙 Voltar', self._exit)
    
    def _exit(self):
        """Sai do editor de caminhos."""
        self._running = False
        return False
    
    def run(self):
        """Loop principal do menu."""
        # Usar o método run padrão do BaseMenu
        super().run()
    
    def _open_path(self):
        """Abre um arquivo de caminho para edição."""
        display_info("\n📂 ABRIR CAMINHO")
        
        # Se já há um caminho carregado, avisar
        if self.editor and self.current_file:
            if not self.confirm_action(f"Já há um caminho carregado ('{self.current_file}'). Carregar outro?"):
                return
        
        # Lista caminhos disponíveis
        paths_dir = "paths"
        if not os.path.exists(paths_dir):
            display_error("Diretório de caminhos não encontrado!")
            return
        
        paths = [f for f in os.listdir(paths_dir) if f.endswith('.json')]
        if not paths:
            display_warning("Nenhum caminho encontrado!")
            return
        
        print("\nCaminhos disponíveis:")
        for i, path in enumerate(paths, 1):
            print(f"  {i}. {path}")
        
        # Seleciona caminho
        choice = get_safe_input(f"Escolha o caminho (1-{len(paths)})", int)
        
        if choice:
            path_file = os.path.join(paths_dir, paths[choice - 1])
            self.editor = PathEditor()
            
            if self.editor.load_path(path_file):
                self.visualizer = PathVisualizer(self.editor.path_data)
                self.current_file = paths[choice - 1]
                display_success(f"Caminho '{self.current_file}' carregado!")
                
                # Mostra estatísticas iniciais
                stats = self.editor.get_statistics()
                print(f"\n📊 Total de pontos: {stats['total_points']}")
                print(f"📏 Distância total: {stats['total_distance']}")
                if stats['checkpoints'] > 0:
                    print(f"🏁 Checkpoints: {stats['checkpoints']}")
            else:
                display_error("Erro ao carregar caminho!")
    
    def _visualize_path(self):
        """Visualiza o caminho carregado."""
        if not self._check_editor():
            return
        
        display_info("\n👁️ VISUALIZAR CAMINHO")
        
        print("\nOpções de visualização:")
        print("  1. Mapa completo")
        print("  2. Lista de pontos")
        print("  3. Segmento específico")
        print("  4. Detectar curvas bruscas")
        
        choice = get_safe_input("Escolha uma opção (1-4)", int)
        
        if choice == 1:
            # Mapa ASCII
            print(self.visualizer.visualize_full_path())
            
        elif choice == 2:
            # Lista de pontos
            start = 0
            page_size = 15
            
            while True:
                print(self.visualizer.visualize_points_list(start, page_size))
                
                # Navegação
                total = len(self.editor.path_data)
                if start + page_size >= total and start == 0:
                    break  # Apenas uma página
                
                nav = input("\n[N]ext [P]revious [Q]uit: ").lower()
                if nav == 'n' and start + page_size < total:
                    start += page_size
                elif nav == 'p' and start > 0:
                    start = max(0, start - page_size)
                elif nav == 'q':
                    break
                    
        elif choice == 3:
            # Segmento específico
            start_idx = get_safe_input("Índice inicial", int)
            end_idx = get_safe_input("Índice final", int)
            
            if start_idx is not None and end_idx is not None:
                print(self.visualizer.visualize_segment(start_idx, end_idx))
                
        elif choice == 4:
            # Curvas bruscas
            sharp_turns = self.visualizer.find_sharp_turns()
            if sharp_turns:
                display_warning(f"\n⚠️ {len(sharp_turns)} curvas bruscas detectadas:")
                for idx, angle in sharp_turns[:10]:  # Mostra até 10
                    point = self.editor.path_data[idx]
                    print(f"  Ponto {idx}: ({point['x']}, {point['y']}) - Ângulo: {angle:.1f}°")
            else:
                display_success("✅ Nenhuma curva brusca detectada!")
    
    def _add_point(self):
        """Adiciona um novo ponto ao caminho."""
        if not self._check_editor():
            return
        
        display_info("\n➕ ADICIONAR PONTO")
        
        # Posição onde inserir
        max_idx = len(self.editor.path_data)
        index = get_safe_input(f"Após qual ponto? (0-{max_idx})", int)
        
        if index is None:
            return
        
        # Coordenadas
        x = get_safe_input("Coordenada X", int)
        y = get_safe_input("Coordenada Y", int)
        z = get_safe_input("Coordenada Z (padrão=7)", int)
        
        if x is None or y is None:
            return
        
        # Tipo de ponto
        print("\nTipo de ponto:")
        print("  1. Movimento normal")
        print("  2. Clique (interação)")
        print("  3. Espera")
        
        point_type = get_safe_input("Tipo (1-3, padrão=1)", int) or 1
        
        # Criar ponto
        point = {
            'type': 'move',
            'x': x,
            'y': y,
            'z': z
        }
        
        if point_type == 2:
            point['type'] = 'click'
            point['button'] = 'left'
        elif point_type == 3:
            point['type'] = 'wait'
            wait_time = get_safe_input("Tempo de espera (s, padrão=1.0)", float) or 1.0
            point['time'] = wait_time
        
        # Adicionar
        if self.editor.add_point(index, point):
            self.visualizer = PathVisualizer(self.editor.path_data)
            display_success(f"✅ Ponto adicionado na posição {index}")
            
            # Mostra contexto
            print(self.visualizer.visualize_segment(max(0, index - 2), min(len(self.editor.path_data) - 1, index + 2)))
    
    def _remove_point(self):
        """Remove um ponto do caminho."""
        if not self._check_editor():
            return
        
        display_info("\n➖ REMOVER PONTO")
        
        # Mostra pontos próximos para referência
        print("Últimos pontos:")
        print(self.visualizer.visualize_points_list(max(0, len(self.editor.path_data) - 10), 10))
        
        # Índice para remover
        max_idx = len(self.editor.path_data) - 1
        index = get_safe_input(f"Índice do ponto para remover (0-{max_idx})", int)
        
        if index is not None:
            # Confirma
            point = self.editor.path_data[index]
            if self.confirm_action(f"Remover ponto {index}: ({point['x']}, {point['y']})?"):
                if self.editor.remove_point(index):
                    self.visualizer = PathVisualizer(self.editor.path_data)
                    display_success(f"✅ Ponto {index} removido!")
    
    def _move_point(self):
        """Move um ponto para nova posição."""
        if not self._check_editor():
            return
        
        display_info("\n🔄 MOVER PONTO")
        
        # Índice do ponto
        max_idx = len(self.editor.path_data) - 1
        index = get_safe_input(f"Índice do ponto para mover (0-{max_idx})", int)
        
        if index is None:
            return
        
        # Mostra ponto atual
        point = self.editor.path_data[index]
        print(f"\nPosição atual: ({point['x']}, {point['y']}, {point.get('z', 7)})")
        
        # Nova posição
        new_x = get_safe_input("Nova coordenada X", int)
        new_y = get_safe_input("Nova coordenada Y", int)
        new_z = get_safe_input("Nova coordenada Z", int)
        
        if new_x is not None and new_y is not None:
            if self.editor.move_point(index, new_x, new_y, new_z):
                self.visualizer = PathVisualizer(self.editor.path_data)
                display_success(f"✅ Ponto {index} movido para ({new_x}, {new_y}, {new_z})")
    
    def _smooth_segment(self):
        """Suaviza um segmento do caminho."""
        if not self._check_editor():
            return
        
        display_info("\n🎨 SUAVIZAR SEGMENTO")
        
        # Detectar curvas bruscas
        sharp_turns = self.visualizer.find_sharp_turns()
        if sharp_turns:
            print(f"\n⚠️ {len(sharp_turns)} curvas bruscas detectadas!")
            print("\nPrimeiras curvas:")
            for i, (idx, angle) in enumerate(sharp_turns[:5]):
                point = self.editor.path_data[idx]
                print(f"  {i+1}. Ponto {idx}: ({point['x']}, {point['y']}) - Ângulo: {angle:.1f}°")
            
            if self.confirm_action("\nSuavizar todas as curvas detectadas?"):
                count = 0
                for idx, _ in sharp_turns:
                    if self.editor.smooth_segment(max(0, idx - 1), min(len(self.editor.path_data) - 1, idx + 1), 0.3):
                        count += 1
                
                self.visualizer = PathVisualizer(self.editor.path_data)
                display_success(f"✅ {count} curvas suavizadas!")
                return
        
        # Suavização manual
        start_idx = get_safe_input("Índice inicial do segmento", int)
        end_idx = get_safe_input("Índice final do segmento", int)
        smoothness = get_safe_input("Fator de suavização (0.1-0.9, padrão=0.5)", float) or 0.5
        
        if start_idx is not None and end_idx is not None and smoothness is not None:
            # Mostra antes
            print("\nANTES da suavização:")
            print(self.visualizer.visualize_segment(start_idx, end_idx))
            
            if self.editor.smooth_segment(start_idx, end_idx, smoothness):
                self.visualizer = PathVisualizer(self.editor.path_data)
                
                # Mostra depois
                print("\nDEPOIS da suavização:")
                print(self.visualizer.visualize_segment(start_idx, end_idx))
                
                display_success("✅ Segmento suavizado!")
    
    def _optimize_path(self):
        """Otimiza o caminho completo."""
        if not self._check_editor():
            return
        
        display_info("\n⚡ OTIMIZAR CAMINHO")
        
        # Estatísticas antes
        stats_before = self.editor.get_statistics()
        print(f"\nAntes da otimização:")
        print(f"  Total de pontos: {stats_before['total_points']}")
        print(f"  Pontos redundantes: {stats_before['redundant_points']}")
        print(f"  Curvas bruscas: {stats_before['sharp_turns']}")
        
        print("\nOpções de otimização:")
        remove_redundant = self.confirm_action("Remover pontos redundantes?", default=True)
        smooth_curves = self.confirm_action("Suavizar curvas bruscas?", default=True)
        
        if remove_redundant or smooth_curves:
            optimized = self.editor.optimize_path(remove_redundant, smooth_curves)
            self.visualizer = PathVisualizer(self.editor.path_data)
            
            # Estatísticas depois
            stats_after = self.editor.get_statistics()
            print(f"\nDepois da otimização:")
            print(f"  Total de pontos: {stats_after['total_points']} ({stats_after['total_points'] - stats_before['total_points']:+d})")
            print(f"  Pontos redundantes: {stats_after['redundant_points']} ({stats_after['redundant_points'] - stats_before['redundant_points']:+d})")
            print(f"  Curvas bruscas: {stats_after['sharp_turns']} ({stats_after['sharp_turns'] - stats_before['sharp_turns']:+d})")
            
            display_success(f"✅ Caminho otimizado! {optimized} pontos modificados.")
    
    def _add_checkpoint(self):
        """Adiciona um checkpoint ao caminho."""
        if not self._check_editor():
            return
        
        display_info("\n🏁 ADICIONAR CHECKPOINT")
        
        # Índice do ponto
        max_idx = len(self.editor.path_data) - 1
        index = get_safe_input(f"Índice do ponto para checkpoint (0-{max_idx})", int)
        
        if index is None:
            return
        
        # Nome do checkpoint
        name = get_safe_input("Nome do checkpoint", str)
        
        if name:
            if self.editor.add_checkpoint(index, name):
                display_success(f"✅ Checkpoint '{name}' adicionado no ponto {index}")
    
    def _show_statistics(self):
        """Mostra estatísticas do caminho."""
        if not self._check_editor():
            return
        
        display_info("\n📊 ESTATÍSTICAS DO CAMINHO")
        
        stats = self.editor.get_statistics()
        
        print(f"\nArquivo: {self.current_file}")
        print(f"Total de pontos: {stats['total_points']}")
        print(f"Distância total: {stats['total_distance']} tiles")
        print(f"Checkpoints: {stats['checkpoints']}")
        print(f"Pontos redundantes: {stats['redundant_points']}")
        print(f"Curvas bruscas: {stats['sharp_turns']}")
        
        # Análise de tipos
        types = {}
        for point in self.editor.path_data:
            point_type = point.get('type', 'move')
            types[point_type] = types.get(point_type, 0) + 1
        
        print("\nTipos de pontos:")
        for ptype, count in types.items():
            percent = (count / stats['total_points']) * 100
            print(f"  {ptype}: {count} ({percent:.1f}%)")
        
        # Modificações
        print(f"\nModificações:")
        print(f"  Undo disponível: {len(self.editor.undo_stack)}")
        print(f"  Redo disponível: {len(self.editor.redo_stack)}")
    
    def _save_path(self):
        """Salva o caminho editado."""
        if not self._check_editor():
            return
        
        display_info("\n💾 SALVAR CAMINHO")
        
        print("\nOpções:")
        print("  1. Sobrescrever arquivo original")
        print("  2. Salvar como novo arquivo")
        
        choice = get_safe_input("Escolha uma opção (1-2)", int)
        
        if choice == 1:
            if self.confirm_action(f"Sobrescrever '{self.current_file}'? (um backup será criado)"):
                if self.editor.save_path():
                    display_success("✅ Caminho salvo com sucesso!")
                else:
                    display_error("❌ Erro ao salvar caminho!")
                    
        elif choice == 2:
            name = get_safe_input("Nome do novo arquivo (sem .json)", str)
            if name:
                output_file = os.path.join("paths", f"{name}.json")
                if os.path.exists(output_file):
                    if not self.confirm_action(f"'{name}.json' já existe. Sobrescrever?"):
                        return
                
                if self.editor.save_path(output_file):
                    display_success(f"✅ Caminho salvo como '{name}.json'!")
                else:
                    display_error("❌ Erro ao salvar caminho!")
    
    def _undo(self):
        """Desfaz última operação."""
        if not self._check_editor():
            return
        
        if self.editor.undo():
            self.visualizer = PathVisualizer(self.editor.path_data)
            display_success("↩️ Operação desfeita!")
        else:
            display_warning("Nenhuma operação para desfazer.")
    
    def _redo(self):
        """Refaz operação desfeita."""
        if not self._check_editor():
            return
        
        if self.editor.redo():
            self.visualizer = PathVisualizer(self.editor.path_data)
            display_success("↪️ Operação refeita!")
        else:
            display_warning("Nenhuma operação para refazer.")
    
    def _check_editor(self) -> bool:
        """Verifica se há um caminho carregado."""
        if not self.editor or not self.editor.path_data:
            display_warning("⚠️ Nenhum caminho carregado! Use a opção 1 primeiro.")
            return False
        return True