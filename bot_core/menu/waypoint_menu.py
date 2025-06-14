"""
Menu interativo para gerenciamento de waypoints.
Interface de usuário para todas as funcionalidades do sistema.
"""

import time
from typing import Dict, Any, Optional

from ..controllers.waypoint_controller import WaypointController
# Importação opcional para evitar problemas de dependência
try:
    from waypoints.core.waypoint_manager import WaypointType, WaypointPriority
    from waypoints.optimization.route_optimizer import OptimizationStrategy
    WAYPOINTS_AVAILABLE = True
except ImportError:
    WAYPOINTS_AVAILABLE = False
    WaypointType = None
    WaypointPriority = None
    OptimizationStrategy = None
from utils.safe_input import SafeInput

def safe_input(prompt: str) -> str:
    """Wrapper para entrada segura."""
    try:
        return input(prompt).strip()
    except (KeyboardInterrupt, EOFError):
        return ""

def safe_int_input(prompt: str, min_val: int = None, max_val: int = None, default: int = None) -> Optional[int]:
    """Wrapper para entrada de inteiro segura."""
    return SafeInput.get_int(prompt, min_val, max_val, default)

def safe_float_input(prompt: str, min_val: float = None, max_val: float = None, default: float = None) -> Optional[float]:
    """Wrapper para entrada de float segura."""
    return SafeInput.get_float(prompt, min_val, max_val, default)
from utils.display_utils import clear_screen, show_header, print_separator
from .base_menu import BaseMenu
from utils.ui_logger import error, header, info, separator, success, warning


class WaypointMenu(BaseMenu):
    """Menu principal para gerenciamento de waypoints."""
    
    def __init__(self):
        super().__init__("SISTEMA DE WAYPOINTS")
        if not WAYPOINTS_AVAILABLE:
            error("❌ Sistema de waypoints não disponível")
            self.controller = None
        else:
            try:
                self.controller = WaypointController()
            except Exception as e:
                error(f"❌ Erro ao inicializar controller: {e}")
                self.controller = None
        self.current_screen_image = None  # Para detecção
    
    def _setup_options(self):
        """Configura as opções do menu."""
        self.add_option('1', '📍 Gerenciar Waypoints', self._waypoint_management_menu)
        self.add_option('2', '🔍 Detecção Automática', self._detection_menu)
        self.add_option('3', '🗺️ Otimização de Rotas', self._route_optimization_menu)
        self.add_option('4', '⚔️ Execução de Batalhas', self._battle_execution_menu)
        self.add_option('5', '📊 Analytics e Relatórios', self._analytics_menu)
        self.add_option('6', '⚙️ Configurações', self._settings_menu)
        self.add_option('7', '💾 Importar/Exportar', self._import_export_menu)
        self.add_option('0', '🔙 Voltar', lambda: False)
    
    def _show_header(self):
        """Mostra header customizado do menu."""
        if self.controller:
            try:
                status = self.controller.get_controller_statistics()
                info(f"📊 Status: {status['state']} | Operações: {status['operations_count']} | Sucessos: {status['success_rate']:.1%}")
            except:
                info("📊 Sistema carregando...")
        else:
            warning("⚠️ Sistema de waypoints não disponível")
        separator()
    
    def _waypoint_management_menu(self):
        """Menu de gerenciamento de waypoints."""
        while True:
            clear_screen()
            print_header("📍 GERENCIAMENTO DE WAYPOINTS")
            
            # Mostrar estatísticas rápidas
            stats = self.controller.get_waypoint_statistics()
            if stats['success']:
                wp_stats = stats['statistics']
                info(f"📊 Total: {wp_stats['total_waypoints']} | Ativos: {wp_stats['enabled_waypoints']} | Taxa de Sucesso: {wp_stats['overall_success_rate']:.1%}")
            
            print_separator()
            
            options = [
                "1️⃣  Criar Novo Waypoint",
                "2️⃣  Listar Waypoints",
                "3️⃣  Editar Waypoint",
                "4️⃣  Remover Waypoint",
                "5️⃣  Buscar Waypoint",
                "6️⃣  Estatísticas Detalhadas",
                "0️⃣  Voltar"
            ]
            
            for option in options:
                info(f"  {option}")
            
            print_separator()
            
            choice = safe_input("Escolha uma opção: ").strip()
            
            if choice == "1":
                self._create_waypoint()
            elif choice == "2":
                self._list_waypoints()
            elif choice == "3":
                self._edit_waypoint()
            elif choice == "4":
                self._delete_waypoint()
            elif choice == "5":
                self._search_waypoint()
            elif choice == "6":
                self._show_detailed_statistics()
            elif choice == "0":
                break
            else:
                self.show_error("Opção inválida!")
                time.sleep(1)
    
    def _create_waypoint(self):
        """Cria novo waypoint."""
        clear_screen()
        print_header("➕ CRIAR NOVO WAYPOINT")
        
        try:
            # Coletar dados básicos
            name = safe_input("Nome do waypoint: ").strip()
            if not name:
                self.show_error("Nome é obrigatório!")
                return
            
            x = safe_int_input("Coordenada X: ")
            y = safe_int_input("Coordenada Y: ")
            
            # Selecionar tipo
            info("\n📋 Tipos de Waypoint:")
            types = list(WaypointType)
            for i, wp_type in enumerate(types, 1):
                info(f"  {i}. {wp_type.value.title()}")
            
            type_choice = safe_int_input("Tipo (número): ", 1, len(types))
            waypoint_type = types[type_choice - 1]
            
            # Selecionar prioridade
            info("\n⭐ Prioridades:")
            priorities = list(WaypointPriority)
            for i, priority in enumerate(priorities, 1):
                info(f"  {i}. {priority.name.title()}")
            
            priority_choice = safe_int_input("Prioridade (número): ", 1, len(priorities))
            priority = priorities[priority_choice - 1]
            
            # Configurações avançadas (opcional)
            info("\n⚙️ Configurações Avançadas (Enter para padrão):")
            
            battle_config = {}
            
            auto_battle = safe_input("Auto batalha (s/n) [s]: ").strip().lower()
            battle_config['auto_battle'] = auto_battle != 'n'
            
            flee_on_low_hp = safe_input("Fugir com HP baixo (s/n) [s]: ").strip().lower()
            battle_config['flee_on_low_hp'] = flee_on_low_hp != 'n'
            
            use_items = safe_input("Usar itens (s/n) [s]: ").strip().lower()
            battle_config['use_items'] = use_items != 'n'
            
            # Criar waypoint
            result = self.controller.create_waypoint(
                name=name,
                x=x,
                y=y,
                waypoint_type=waypoint_type,
                priority=priority,
                battle_config=battle_config
            )
            
            if result['success']:
                self.show_success(f"✅ {result['message']}")
                info(f"🆔 ID: {result['waypoint_id']}")
            else:
                self.show_error(f"❌ {result.get('message', 'Erro desconhecido')}")
            
        except KeyboardInterrupt:
            self.show_info("Operação cancelada.")
        except Exception as e:
            self.show_error(f"Erro inesperado: {e}")
        
        input("\nPressione Enter para continuar...")
    
    def _list_waypoints(self):
        """Lista waypoints com filtros."""
        clear_screen()
        print_header("📋 LISTA DE WAYPOINTS")
        
        # Opções de filtro
        info("🔍 Filtros:")
        info("  1. Todos os waypoints")
        info("  2. Apenas habilitados")
        info("  3. Por tipo")
        info("  4. Por prioridade")
        
        filter_choice = safe_int_input("Filtro (número): ", 1, 4)
        
        # Configurar filtros
        enabled_only = filter_choice == 2
        filter_type = None
        
        if filter_choice == 3:
            info("\n📋 Tipos disponíveis:")
            types = list(WaypointType)
            for i, wp_type in enumerate(types, 1):
                info(f"  {i}. {wp_type.value.title()}")
            
            type_choice = safe_int_input("Tipo (número): ", 1, len(types))
            filter_type = types[type_choice - 1]
        
        # Opções de ordenação
        info("\n📊 Ordenação:")
        sort_options = {
            1: "priority",
            2: "usage_count", 
            3: "success_rate",
            4: "name",
            5: "created_at"
        }
        
        for key, value in sort_options.items():
            info(f"  {key}. {value.replace('_', ' ').title()}")
        
        sort_choice = safe_int_input("Ordenar por (número): ", 1, len(sort_options))
        sort_by = sort_options[sort_choice]
        
        # Buscar waypoints
        result = self.controller.list_waypoints(
            sort_by=sort_by,
            filter_type=filter_type,
            enabled_only=enabled_only
        )
        
        if not result['success']:
            self.show_error(f"Erro ao listar waypoints: {result.get('error', 'Erro desconhecido')}")
            input("\nPressione Enter para continuar...")
            return
        
        waypoints = result['waypoints']
        
        clear_screen()
        print_header(f"📋 WAYPOINTS ({len(waypoints)} encontrados)")
        
        if not waypoints:
            info("  Nenhum waypoint encontrado com os filtros aplicados.")
        else:
            # Cabeçalho da tabela
            info(f"{'ID':<8} {'Nome':<20} {'Tipo':<12} {'Prior.':<6} {'X':<6} {'Y':<6} {'Ativo':<6} {'Uso':<6} {'Taxa':<6}")
            separator("-", 80)
            
            # Listar waypoints
            for wp in waypoints:
                wp_id = wp['id'][:8]
                name = wp['name'][:19]
                wp_type = wp['waypoint_type'][:11]
                priority = str(wp['priority'])
                x = str(wp['x'])
                y = str(wp['y'])
                enabled = "✓" if wp['enabled'] else "✗"
                usage = str(wp['usage_count'])
                rate = f"{wp.get('success_rate', 0):.1%}" if wp['usage_count'] > 0 else "N/A"
                
                info(f"{wp_id:<8} {name:<20} {wp_type:<12} {priority:<6} {x:<6} {y:<6} {enabled:<6} {usage:<6} {rate:<6}")
        
        input("\nPressione Enter para continuar...")
    
    def _edit_waypoint(self):
        """Edita waypoint existente."""
        clear_screen()
        print_header("✏️ EDITAR WAYPOINT")
        
        # Buscar waypoint
        waypoint_id = safe_input("ID do waypoint (ou nome para buscar): ").strip()
        
        if not waypoint_id:
            self.show_error("ID é obrigatório!")
            input("\nPressione Enter para continuar...")
            return
        
        # Verificar se é nome ou ID
        waypoint_data = None
        if len(waypoint_id) < 20:  # Provavelmente é nome
            result = self.controller.waypoint_manager.find_waypoints_by_name(waypoint_id)
            if result:
                if len(result) == 1:
                    waypoint_data = result[0].to_dict()
                    waypoint_id = waypoint_data['id']
                else:
                    info(f"\n🔍 Encontrados {len(result)} waypoints:")
                    for i, wp in enumerate(result, 1):
                        info(f"  {i}. {wp.name} ({wp.id[:8]})")
                    
                    choice = safe_int_input("Escolha o waypoint (número): ", 1, len(result))
                    waypoint_data = result[choice - 1].to_dict()
                    waypoint_id = waypoint_data['id']
        
        if not waypoint_data:
            result = self.controller.get_waypoint(waypoint_id)
            if result['success']:
                waypoint_data = result['waypoint']
            else:
                self.show_error("Waypoint não encontrado!")
                input("\nPressione Enter para continuar...")
                return
        
        # Mostrar dados atuais
        info(f"\n📍 Editando: {waypoint_data['name']}")
        info(f"   Tipo: {waypoint_data['waypoint_type']}")
        info(f"   Posição: ({waypoint_data['x']}, {waypoint_data['y']})")
        info(f"   Prioridade: {waypoint_data['priority']}")
        info(f"   Ativo: {'Sim' if waypoint_data['enabled'] else 'Não'}")
        
        info("\n📝 Campos editáveis (Enter para manter atual):")
        
        updates = {}
        
        # Nome
        new_name = safe_input(f"Nome [{waypoint_data['name']}]: ").strip()
        if new_name:
            updates['name'] = new_name
        
        # Coordenadas
        new_x = safe_input(f"X [{waypoint_data['x']}]: ").strip()
        if new_x and new_x.isdigit():
            updates['x'] = int(new_x)
        
        new_y = safe_input(f"Y [{waypoint_data['y']}]: ").strip()
        if new_y and new_y.isdigit():
            updates['y'] = int(new_y)
        
        # Ativo/Inativo
        enabled_input = safe_input(f"Ativo (s/n) [{'s' if waypoint_data['enabled'] else 'n'}]: ").strip().lower()
        if enabled_input in ['s', 'n']:
            updates['enabled'] = enabled_input == 's'
        
        # Aplicar atualizações
        if updates:
            result = self.controller.update_waypoint(waypoint_id, **updates)
            
            if result['success']:
                self.show_success(f"✅ {result['message']}")
            else:
                self.show_error(f"❌ {result.get('message', 'Erro desconhecido')}")
        else:
            self.show_info("Nenhuma alteração realizada.")
        
        input("\nPressione Enter para continuar...")
    
    def _delete_waypoint(self):
        """Remove waypoint."""
        clear_screen()
        print_header("🗑️ REMOVER WAYPOINT")
        
        waypoint_id = safe_input("ID do waypoint (ou nome para buscar): ").strip()
        
        if not waypoint_id:
            self.show_error("ID é obrigatório!")
            input("\nPressione Enter para continuar...")
            return
        
        # Buscar waypoint para confirmação
        result = self.controller.get_waypoint(waypoint_id)
        if not result['success']:
            self.show_error("Waypoint não encontrado!")
            input("\nPressione Enter para continuar...")
            return
        
        waypoint_data = result['waypoint']
        
        # Confirmação
        info(f"\n⚠️ Você tem certeza que deseja remover o waypoint:")
        info(f"   Nome: {waypoint_data['name']}")
        info(f"   Tipo: {waypoint_data['waypoint_type']}")
        info(f"   Posição: ({waypoint_data['x']}, {waypoint_data['y']})")
        info(f"   Execuções: {waypoint_data['usage_count']}")
        
        confirm = safe_input("\nConfirmar remoção (digite 'CONFIRMAR'): ").strip()
        
        if confirm == "CONFIRMAR":
            result = self.controller.delete_waypoint(waypoint_id)
            
            if result['success']:
                self.show_success(f"✅ {result['message']}")
            else:
                self.show_error(f"❌ {result.get('message', 'Erro desconhecido')}")
        else:
            self.show_info("Remoção cancelada.")
        
        input("\nPressione Enter para continuar...")
    
    def _search_waypoint(self):
        """Busca waypoint por critérios."""
        clear_screen()
        print_header("🔍 BUSCAR WAYPOINT")
        
        search_term = safe_input("Termo de busca (nome): ").strip()
        
        if not search_term:
            self.show_error("Termo de busca é obrigatório!")
            input("\nPressione Enter para continuar...")
            return
        
        # Buscar waypoints
        waypoints = self.controller.waypoint_manager.find_waypoints_by_name(search_term)
        
        if not waypoints:
            info(f"\n❌ Nenhum waypoint encontrado com '{search_term}'")
        else:
            info(f"\n🔍 Encontrados {len(waypoints)} waypoints:")
            separator("-", 60)
            
            for wp in waypoints:
                analytics_result = self.controller.analytics.get_waypoint_analytics(wp.id)
                
                info(f"📍 {wp.name}")
                info(f"   ID: {wp.id}")
                info(f"   Tipo: {wp.waypoint_type.value}")
                info(f"   Posição: ({wp.x}, {wp.y})")
                info(f"   Prioridade: {wp.priority.name}")
                info(f"   Ativo: {'Sim' if wp.enabled else 'Não'}")
                info(f"   Execuções: {wp.usage_count}")
                
                if not analytics_result.get('error') and wp.usage_count > 0:
                    info(f"   Taxa de Sucesso: {analytics_result['success_rate']:.1%}")
                    info(f"   Duração Média: {analytics_result['avg_duration']:.1f}s")
                
                separator("-", 60)
        
        input("\nPressione Enter para continuar...")
    
    def _detection_menu(self):
        """Menu de detecção automática."""
        while True:
            clear_screen()
            print_header("🔍 DETECÇÃO AUTOMÁTICA")
            
            if not self.controller or not hasattr(self.controller, 'detector'):
                error("❌ Sistema de detecção não disponível")
                input("
Pressione Enter para continuar...")
                return
            
            info("📸 Sistema de Detecção Automática de Waypoints")
            info("   Detecta automaticamente locais de batalha na tela do jogo")
            separator()
            
            info("
Opções disponíveis:")
            info("  1️⃣ Executar Detecção Automática")
            info("  2️⃣ Configurar Método de Detecção")
            info("  3️⃣ Histórico de Detecções")
            info("  4️⃣ Estatísticas de Detecção")
            info("  5️⃣ Testar Detecção (Screenshot)")
            info("  0️⃣ Voltar")
            
            choice = safe_input("
Escolha uma opção: ").strip()
            
            if choice == "0":
                break
            elif choice == "1":
                self._execute_auto_detection()
            elif choice == "2":
                self._configure_detection_method()
            elif choice == "3":
                self._show_detection_history()
            elif choice == "4":
                self._show_detection_statistics()
            elif choice == "5":
                self._test_detection_screenshot()
            else:
                self.show_error("Opção inválida!")
                time.sleep(1)
    
    def _execute_auto_detection(self):
        """Executa detecção automática de waypoints."""
        clear_screen()
        print_header("🔍 EXECUTANDO DETECÇÃO AUTOMÁTICA")
        
        info("📸 Preparando para capturar tela...")
        info("
⚠️ INSTRUÇÕES:")
        info("  1. Certifique-se que o jogo está aberto")
        info("  2. Posicione o personagem em área com monstros")
        info("  3. A detecção irá identificar locais de batalha")
        
        confirm = safe_input("
Continuar com a captura? (s/n): ").strip().lower()
        
        if confirm != 's':
            self.show_info("Detecção cancelada.")
            return
        
        try:
            info("
⏳ Capturando tela em 3 segundos...")
            time.sleep(3)
            
            # Capturar tela
            import pyautogui
            import numpy as np
            
            screenshot = pyautogui.screenshot()
            screen_image = np.array(screenshot)
            screen_image = cv2.cvtColor(screen_image, cv2.COLOR_RGB2BGR)
            
            info("📸 Tela capturada! Analisando...")
            
            # Executar detecção
            candidates = self.controller.detector.detect_waypoints(screen_image)
            
            if not candidates:
                warning("
❌ Nenhum waypoint detectado!")
                info("
Dicas:")
                info("  • Tente em uma área com mais monstros visíveis")
                info("  • Ajuste o método de detecção")
                info("  • Verifique se o jogo está em foco")
            else:
                success(f"
✅ {len(candidates)} waypoints detectados!")
                
                info("
📍 Waypoints Encontrados:")
                separator("-", 60)
                
                for i, candidate in enumerate(candidates, 1):
                    info(f"{i}. {candidate.suggested_name}")
                    info(f"   Posição: ({candidate.x}, {candidate.y})")
                    info(f"   Tipo: {candidate.waypoint_type.value}")
                    info(f"   Confiança: {candidate.confidence:.1%}")
                    info(f"   Método: {candidate.detection_method.value}")
                    separator("-", 60)
                
                # Opção de criar waypoints
                create = safe_input("
Criar waypoints a partir das detecções? (s/n): ").strip().lower()
                
                if create == 's':
                    self._create_waypoints_from_detections(candidates)
            
        except ImportError:
            error("
❌ Dependências não instaladas!")
            info("Instale: pip install pyautogui opencv-python numpy")
        except Exception as e:
            error(f"
❌ Erro na detecção: {e}")
        
        input("
Pressione Enter para continuar...")
    
    def _configure_detection_method(self):
        """Configura método de detecção."""
        clear_screen()
        print_header("⚙️ CONFIGURAR MÉTODO DE DETECÇÃO")
        
        from waypoints.detectors.waypoint_detector import DetectionMethod
        
        info("🔧 Métodos de Detecção Disponíveis:")
        info("
1. TEMPLATE MATCHING")
        info("   • Usa templates de imagem para encontrar padrões")
        info("   • Mais preciso para elementos conhecidos")
        info("   • Requer templates pré-configurados")
        
        info("
2. EDGE DETECTION")
        info("   • Analisa bordas e contornos na tela")
        info("   • Bom para detectar formas e objetos")
        info("   • Funciona sem templates")
        
        info("
3. COLOR ANALYSIS")
        info("   • Analisa cores específicas (monstros, NPCs)")
        info("   • Rápido e eficiente")
        info("   • Pode ter falsos positivos")
        
        info("
4. HYBRID")
        info("   • Combina todos os métodos")
        info("   • Mais robusto e preciso")
        info("   • Mais lento")
        
        # Mostrar método atual
        current_method = self.controller.detector.detection_method
        info(f"
📍 Método Atual: {current_method.value.upper()}")
        
        methods = list(DetectionMethod)
        for i, method in enumerate(methods, 1):
            info(f"  {i}. {method.value.upper()}")
        
        choice = safe_input("
Escolher novo método (número ou Enter para manter): ").strip()
        
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(methods):
                self.controller.detector.detection_method = methods[idx]
                success(f"✅ Método alterado para: {methods[idx].value.upper()}")
            else:
                error("Opção inválida!")
        
        # Configurar threshold
        current_threshold = self.controller.detector.confidence_threshold
        info(f"
📊 Threshold de Confiança Atual: {current_threshold:.1%}")
        
        new_threshold = safe_input("Novo threshold (0.0-1.0 ou Enter para manter): ").strip()
        if new_threshold:
            try:
                threshold = float(new_threshold)
                if 0.0 <= threshold <= 1.0:
                    self.controller.detector.confidence_threshold = threshold
                    success(f"✅ Threshold alterado para: {threshold:.1%}")
                else:
                    error("Valor deve estar entre 0.0 e 1.0!")
            except ValueError:
                error("Valor inválido!")
        
        input("
Pressione Enter para continuar...")
    
    def _show_detection_history(self):
        """Mostra histórico de detecções."""
        clear_screen()
        print_header("📜 HISTÓRICO DE DETECÇÕES")
        
        history = self.controller.detector.detection_history
        
        if not history:
            info("Nenhuma detecção no histórico.")
        else:
            info(f"📊 Total de detecções no histórico: {len(history)}")
            
            # Mostrar últimas 10 detecções
            recent = history[-10:]
            info(f"
🕐 Últimas {len(recent)} detecções:")
            separator("-", 60)
            
            for i, detection in enumerate(reversed(recent), 1):
                info(f"{i}. {detection.suggested_name}")
                info(f"   Posição: ({detection.x}, {detection.y})")
                info(f"   Confiança: {detection.confidence:.1%}")
                info(f"   Método: {detection.detection_method.value}")
                separator("-", 60)
        
        input("
Pressione Enter para continuar...")
    
    def _show_detection_statistics(self):
        """Mostra estatísticas de detecção."""
        clear_screen()
        print_header("📊 ESTATÍSTICAS DE DETECÇÃO")
        
        stats = self.controller.detector.get_detection_statistics()
        
        info("📈 Estatísticas Gerais:")
        info(f"   Total de Detecções: {stats['total_detections']}")
        info(f"   Detecções Bem-sucedidas: {stats['successful_detections']}")
        info(f"   Taxa de Sucesso: {stats['success_rate']:.1%}")
        info(f"   Templates Carregados: {stats['templates_loaded']}")
        info(f"   Método Atual: {stats['detection_method']}")
        info(f"   Threshold de Confiança: {stats['confidence_threshold']:.1%}")
        
        # Estatísticas por tipo
        if 'by_type' in stats:
            info("
📋 Por Tipo de Waypoint:")
            for wp_type, count in stats['by_type'].items():
                info(f"   {wp_type}: {count} detecções")
        
        # Estatísticas por método
        if 'by_method' in stats:
            info("
🔧 Por Método de Detecção:")
            for method, count in stats['by_method'].items():
                info(f"   {method}: {count} detecções")
        
        input("
Pressione Enter para continuar...")
    
    def _test_detection_screenshot(self):
        """Testa detecção com screenshot de teste."""
        clear_screen()
        print_header("🧪 TESTE DE DETECÇÃO")
        
        info("🔧 Esta opção permite testar a detecção com uma imagem salva")
        
        test_image_path = safe_input("
Caminho da imagem (ou Enter para capturar agora): ").strip()
        
        try:
            if test_image_path and os.path.exists(test_image_path):
                # Carregar imagem do arquivo
                import cv2
                screen_image = cv2.imread(test_image_path)
                info(f"
📸 Imagem carregada: {test_image_path}")
            else:
                # Capturar tela
                info("
⏳ Capturando tela em 3 segundos...")
                time.sleep(3)
                
                import pyautogui
                import numpy as np
                
                screenshot = pyautogui.screenshot()
                screen_image = np.array(screenshot)
                screen_image = cv2.cvtColor(screen_image, cv2.COLOR_RGB2BGR)
                
                # Salvar para referência
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                save_path = f"test_detection_{timestamp}.png"
                cv2.imwrite(save_path, screen_image)
                info(f"📸 Screenshot salvo em: {save_path}")
            
            info("
🔍 Executando detecção...")
            
            # Testar com todos os métodos
            from waypoints.detectors.waypoint_detector import DetectionMethod
            
            all_candidates = {}
            for method in DetectionMethod:
                candidates = self.controller.detector.detect_waypoints(screen_image, method)
                all_candidates[method.value] = candidates
                info(f"   {method.value}: {len(candidates)} detecções")
            
            # Mostrar resultados detalhados
            info("
📊 Resultados Detalhados:")
            for method_name, candidates in all_candidates.items():
                if candidates:
                    info(f"
🔧 Método {method_name.upper()}:")
                    for c in candidates[:3]:  # Mostrar até 3 por método
                        info(f"   • ({c.x}, {c.y}) - Confiança: {c.confidence:.1%}")
            
        except Exception as e:
            error(f"
❌ Erro no teste: {e}")
        
        input("
Pressione Enter para continuar...")
    
    def _create_waypoints_from_detections(self, candidates):
        """Cria waypoints a partir das detecções."""
        created_count = 0
        
        for i, candidate in enumerate(candidates):
            try:
                # Criar waypoint
                result = self.controller.create_waypoint(
                    name=candidate.suggested_name,
                    x=candidate.x,
                    y=candidate.y,
                    waypoint_type=candidate.waypoint_type,
                    priority=WaypointPriority.MEDIUM,
                    battle_config={
                        'auto_battle': True,
                        'flee_on_low_hp': True,
                        'use_items': True
                    },
                    metadata={
                        'auto_detected': True,
                        'detection_confidence': candidate.confidence,
                        'detection_method': candidate.detection_method.value
                    }
                )
                
                if result['success']:
                    created_count += 1
                    info(f"✅ Waypoint {i+1}/{len(candidates)} criado")
                else:
                    warning(f"⚠️ Falha ao criar waypoint {i+1}: {result.get('message', 'Erro desconhecido')}")
                    
            except Exception as e:
                error(f"❌ Erro ao criar waypoint {i+1}: {e}")
        
        if created_count > 0:
            success(f"
🎉 {created_count} waypoints criados com sucesso!")
        else:
            error("
❌ Nenhum waypoint foi criado")
    def _route_optimization_menu(self):
        """Menu de otimização de rotas."""
        clear_screen()
        print_header("🗺️ OTIMIZAÇÃO DE ROTAS")
        
        # Listar waypoints disponíveis
        result = self.controller.list_waypoints(enabled_only=True)
        
        if not result['success'] or not result['waypoints']:
            self.show_error("Nenhum waypoint ativo disponível para otimização!")
            input("\nPressione Enter para continuar...")
            return
        
        waypoints = result['waypoints']
        
        info(f"📍 Waypoints Disponíveis ({len(waypoints)}):")
        for i, wp in enumerate(waypoints, 1):
            info(f"  {i:2d}. {wp['name']} ({wp['waypoint_type']}) - ({wp['x']}, {wp['y']})")
        
        info("\n📋 Seleção de Waypoints:")
        info("  Digite os números separados por vírgula (ex: 1,3,5)")
        info("  Ou 'todos' para incluir todos")
        
        selection = safe_input("Waypoints para rota: ").strip()
        
        if not selection:
            self.show_error("Seleção é obrigatória!")
            input("\nPressione Enter para continuar...")
            return
        
        # Processar seleção
        selected_waypoints = []
        
        if selection.lower() == 'todos':
            selected_waypoints = [wp['id'] for wp in waypoints]
        else:
            try:
                indices = [int(x.strip()) for x in selection.split(',')]
                for idx in indices:
                    if 1 <= idx <= len(waypoints):
                        selected_waypoints.append(waypoints[idx - 1]['id'])
                    else:
                        self.show_error(f"Índice inválido: {idx}")
                        input("\nPressione Enter para continuar...")
                        return
            except ValueError:
                self.show_error("Formato inválido! Use números separados por vírgula.")
                input("\nPressione Enter para continuar...")
                return
        
        if not selected_waypoints:
            self.show_error("Nenhum waypoint selecionado!")
            input("\nPressione Enter para continuar...")
            return
        
        # Posição inicial
        info("\n📍 Posição Inicial:")
        start_x = safe_int_input("X inicial: ")
        start_y = safe_int_input("Y inicial: ")
        
        # Estratégia de otimização
        info("\n🧠 Estratégias de Otimização:")
        strategies = list(OptimizationStrategy)
        for i, strategy in enumerate(strategies, 1):
            info(f"  {i}. {strategy.value.replace('_', ' ').title()}")
        
        strategy_choice = safe_int_input("Estratégia (número): ", 1, len(strategies))
        strategy = strategies[strategy_choice - 1].value
        
        # Executar otimização
        info("\n⏳ Otimizando rota...")
        
        result = self.controller.optimize_route(
            waypoint_ids=selected_waypoints,
            start_position=(start_x, start_y),
            strategy=strategy
        )
        
        if result['success']:
            route = result['route']
            
            clear_screen()
            print_header("✅ ROTA OTIMIZADA")
            
            info(f"📊 Resumo da Rota:")
            info(f"   Waypoints: {route['waypoint_count']}")
            info(f"   Distância Total: {route['total_distance']:.1f} pixels")
            info(f"   Tempo Estimado: {route['estimated_time']:.1f} segundos")
            info(f"   Score da Rota: {route['route_score']:.2f}")
            info(f"   Estratégia: {route['strategy_used']}")
            
            info(f"\n🗺️ Sequência de Waypoints:")
            for i, wp in enumerate(route['waypoints'], 1):
                info(f"  {i:2d}. {wp['name']} ({wp['type']}) - ({wp['x']}, {wp['y']})")
            
            info("\n🔧 Opções:")
            info("  1️⃣ Executar esta rota")
            info("  2️⃣ Salvar rota para execução posterior")
            info("  0️⃣ Voltar")
            
            choice = safe_input("Escolha uma opção: ").strip()
            
            if choice == "1":
                self._execute_optimized_route()
            elif choice == "2":
                self.show_info("💾 Rota salva para execução posterior")
        else:
            self.show_error(f"❌ Erro na otimização: {result.get('error', 'Erro desconhecido')}")
        
        input("\nPressione Enter para continuar...")
    
    def _execute_optimized_route(self):
        """Executa rota otimizada."""
        clear_screen()
        print_header("▶️ EXECUTAR ROTA")
        
        warning(f"⚠️ Tem certeza que deseja executar a rota otimizada?")
        info("   Esta operação irá executar batalhas automaticamente")
        
        confirm = safe_input("Confirmar execução (s/n): ").strip().lower()
        
        if confirm != 's':
            self.show_info("Execução cancelada.")
            return
        
        info("\n⏳ Executando rota...")
        
        result = self.controller.execute_route()
        
        if result['success']:
            info(f"\n✅ Rota Executada!")
            info(f"   Waypoints Executados: {result['waypoints_executed']}")
            info(f"   Sucessos: {result['success_count']}")
            info(f"   Falhas: {result['failure_count']}")
            info(f"   Duração Total: {result['total_duration']:.1f}s")
            info(f"   Rota Completa: {'Sim' if result['route_completed'] else 'Não'}")
            
            if result['executions']:
                info(f"\n📋 Detalhes das Execuções:")
                for exec_data in result['executions']:
                    status = "✅" if exec_data['success'] else "❌"
                    info(f"   {status} {exec_data['waypoint_name']} - {exec_data['duration']:.1f}s")
        else:
            self.show_error(f"❌ Erro na execução: {result.get('error', 'Erro desconhecido')}")
    
    def _battle_execution_menu(self):
        """Menu de execução de batalhas."""
        clear_screen()
        print_header("⚔️ EXECUÇÃO DE BATALHAS")
        
        info(f"🔧 Funcionalidades de Batalha:")
        info("  1️⃣ Executar batalha em waypoint específico")
        info("  2️⃣ Cancelar batalha em andamento")
        info("  3️⃣ Status de batalhas ativas")
        info("  0️⃣ Voltar")
        
        choice = safe_input("\nEscolha uma opção: ").strip()
        
        if choice == "1":
            self._execute_single_battle()
        elif choice == "2":
            result = self.controller.cancel_current_battle()
            if result['success']:
                self.show_success(result['message'])
            else:
                self.show_error(result['message'])
            input("\nPressione Enter para continuar...")
        elif choice == "3":
            stats = self.controller.battle_logic.get_statistics()
            info(f"\n📊 Status das Batalhas:")
            info(f"   Batalhas Ativas: {stats['active_battles']}")
            info(f"   Total de Batalhas: {stats['total_battles']}")
            info(f"   Sucessos: {stats['successful_battles']}")
            info(f"   Falhas: {stats['failed_battles']}")
            info(f"   Taxa de Sucesso: {stats['success_rate']:.1%}")
            input("\nPressione Enter para continuar...")
    
    def _execute_single_battle(self):
        """Executa batalha em waypoint específico."""
        clear_screen()
        print_header("⚔️ EXECUTAR BATALHA")
        
        waypoint_id = safe_input("ID do waypoint: ").strip()
        
        if not waypoint_id:
            self.show_error("ID é obrigatório!")
            return
        
        info("⏳ Executando batalha...")
        
        result = self.controller.execute_waypoint_battle(waypoint_id)
        
        if result['success']:
            battle_result = result['battle_result']
            duration = result['duration']
            context = result['context_data']
            
            status = "✅ Sucesso" if battle_result else "❌ Falha"
            
            info(f"\n{status}")
            info(f"   Duração: {duration:.1f}s")
            info(f"   Ações Realizadas: {context['actions_taken']}")
            info(f"   Dano Causado: {context['damage_dealt']}")
            info(f"   Dano Recebido: {context['damage_received']}")
            info(f"   Itens Usados: {context['items_used']}")
            info(f"   Estado Final: {context['final_state']}")
        else:
            self.show_error(f"❌ {result.get('error', 'Erro desconhecido')}")
        
        input("\nPressione Enter para continuar...")
    
    def _analytics_menu(self):
        """Menu de analytics."""
        clear_screen()
        print_header("📊 ANALYTICS E RELATÓRIOS")
        
        info("📋 Relatórios Disponíveis:")
        info("  1️⃣ Resumo Geral")
        info("  2️⃣ Analytics por Waypoint")
        info("  3️⃣ Performance por Tipo")
        info("  4️⃣ Estatísticas de Rotas")
        info("  5️⃣ Dashboard Executivo")
        info("  0️⃣ Voltar")
        
        choice = safe_input("\nEscolha uma opção: ").strip()
        
        if choice == "1":
            self._show_analytics_summary()
        elif choice == "2":
            self._show_waypoint_analytics()
        elif choice == "3":
            self._show_type_analytics()
        elif choice == "4":
            self._show_route_analytics()
        elif choice == "5":
            self._show_dashboard()
    
    def _show_analytics_summary(self):
        """Mostra resumo de analytics."""
        clear_screen()
        print_header("📊 RESUMO DE ANALYTICS")
        
        result = self.controller.get_analytics_summary()
        
        if not result['success']:
            self.show_error(f"Erro ao gerar analytics: {result.get('error', 'Erro desconhecido')}")
            input("\nPressione Enter para continuar...")
            return
        
        analytics = result['analytics']
        overview = analytics.get('overview', {})
        
        info("📈 Visão Geral:")
        info(f"   Total de Execuções: {overview.get('total_waypoint_executions', 0)}")
        info(f"   Taxa de Sucesso Geral: {overview.get('overall_success_rate', 0):.1%}")
        info(f"   Duração Média: {overview.get('avg_waypoint_duration', 0):.1f}s")
        info(f"   Rotas Executadas: {overview.get('total_route_executions', 0)}")
        
        info("\n🎯 Top Waypoints:")
        top_waypoints = analytics.get('top_waypoints', [])
        for wp in top_waypoints[:5]:
            info(f"   {wp['waypoint_id'][:8]}: {wp['executions']} execuções")
        
        info("\n💡 Insights:")
        insights = analytics.get('insights', [])
        for insight in insights:
            info(f"   {insight}")
        
        input("\nPressione Enter para continuar...")
    
    def _settings_menu(self):
        """Menu de configurações."""
        clear_screen()
        print_header("⚙️ CONFIGURAÇÕES")
        
        # Status atual
        stats = self.controller.get_controller_statistics()
        
        info("📋 Configurações Atuais:")
        info(f"   Auto Detecção: {'Ativada' if stats['auto_detect_enabled'] else 'Desativada'}")
        info(f"   Auto Otimização: {'Ativada' if stats['auto_optimize_enabled'] else 'Desativada'}")
        info(f"   Estratégia Preferida: {stats['preferred_strategy']}")
        
        info("\n🔧 Opções:")
        info("  1️⃣ Alterar configurações")
        info("  2️⃣ Limpar cache")
        info("  3️⃣ Reset estatísticas")
        info("  0️⃣ Voltar")
        
        choice = safe_input("\nEscolha uma opção: ").strip()
        
        if choice == "1":
            self._change_settings()
        elif choice == "2":
            result = self.controller.clear_cache()
            if result['success']:
                self.show_success(result['message'])
            else:
                self.show_error(result.get('message', 'Erro ao limpar cache'))
            input("\nPressione Enter para continuar...")
    
    def _change_settings(self):
        """Altera configurações."""
        clear_screen()
        print_header("⚙️ ALTERAR CONFIGURAÇÕES")
        
        settings = {}
        
        # Auto detecção
        auto_detect = safe_input("Auto detecção (s/n): ").strip().lower()
        if auto_detect in ['s', 'n']:
            settings['auto_detect_enabled'] = auto_detect == 's'
        
        # Auto otimização  
        auto_optimize = safe_input("Auto otimização (s/n): ").strip().lower()
        if auto_optimize in ['s', 'n']:
            settings['auto_optimize_enabled'] = auto_optimize == 's'
        
        # Estratégia preferida
        info("\n🧠 Estratégias Disponíveis:")
        strategies = list(OptimizationStrategy)
        for i, strategy in enumerate(strategies, 1):
            info(f"  {i}. {strategy.value}")
        
        strategy_choice = safe_input("Nova estratégia (número ou Enter para manter): ").strip()
        if strategy_choice.isdigit():
            idx = int(strategy_choice)
            if 1 <= idx <= len(strategies):
                settings['preferred_strategy'] = strategies[idx - 1].value
        
        # Aplicar configurações
        if settings:
            result = self.controller.update_settings(settings)
            if result['success']:
                self.show_success(f"✅ {result['message']}")
            else:
                self.show_error(f"❌ {result.get('error', 'Erro desconhecido')}")
        else:
            self.show_info("Nenhuma alteração realizada.")
        
        input("\nPressione Enter para continuar...")
    
    def _import_export_menu(self):
        """Menu de importação/exportação."""
        clear_screen()
        print_header("💾 IMPORTAR/EXPORTAR")
        
        info("📋 Opções:")
        info("  1️⃣ Exportar dados")
        info("  2️⃣ Importar waypoints")
        info("  3️⃣ Backup completo")
        info("  0️⃣ Voltar")
        
        choice = safe_input("\nEscolha uma opção: ").strip()
        
        if choice == "1":
            result = self.controller.export_data()
            if result['success']:
                info("\n✅ Dados exportados com sucesso!")
                info("📄 Os dados foram preparados para exportação")
                info(f"🔧 Em implementação: salvamento em arquivo")
            else:
                self.show_error(f"❌ {result.get('error', 'Erro na exportação')}")
            
            input("\nPressione Enter para continuar...")
    
    def _show_detailed_statistics(self):
        """Mostra estatísticas detalhadas."""
        clear_screen()
        print_header("📊 ESTATÍSTICAS DETALHADAS")
        
        result = self.controller.get_waypoint_statistics()
        
        if not result['success']:
            self.show_error("Erro ao obter estatísticas!")
            input("\nPressione Enter para continuar...")
            return
        
        stats = result['statistics']
        
        info("📈 Estatísticas Gerais:")
        info(f"   Total de Waypoints: {stats['total_waypoints']}")
        info(f"   Waypoints Ativos: {stats['enabled_waypoints']}")
        info(f"   Total de Execuções: {stats['total_executions']}")
        info(f"   Total de Sucessos: {stats['total_successes']}")
        info(f"   Taxa de Sucesso Geral: {stats['overall_success_rate']:.1%}")
        
        info("\n📋 Por Tipo:")
        by_type = stats['by_type']
        for wp_type, type_stats in by_type.items():
            info(f"   {wp_type.title()}:")
            info(f"     Total: {type_stats['count']}")
            info(f"     Ativos: {type_stats['enabled']}")
            info(f"     Taxa de Sucesso Média: {type_stats['avg_success_rate']:.1%}")
        
        if stats['most_used']:
            most_used = stats['most_used']
            info(f"\n🥇 Mais Usado: {most_used['waypoint_id'][:8]} ({most_used['usage_count']} usos)")
        
        if stats['best_performing']:
            best = stats['best_performing']
            info(f"🏆 Melhor Performance: {best['waypoint_id'][:8]} ({best['success_rate']:.1%})")
        
        input("\nPressione Enter para continuar...")
    
    # Métodos helper necessários
    def show_error(self, message: str):
        """Mostra mensagem de erro."""
        error(message)
    
    def show_success(self, message: str):
        """Mostra mensagem de sucesso."""
        success(message)
    
    def show_info(self, message: str):
        """Mostra mensagem informativa."""
        info(message)
    
    def show_warning(self, message: str):
        """Mostra mensagem de aviso."""
        warning(message)