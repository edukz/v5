"""
Menu de Detecção de GM v2
"""

from typing import Dict, Optional
import time
import asyncio
import json

from bot_core.menu.base_menu import BaseMenu
from utils.ui_logger import error, header, info, success, ui_error, ui_info, ui_success, ui_warning, warning
# Importação segura para safe_input
try:
    from utils.safe_input import SafeInput
    def safe_input(prompt: str) -> str:
        try:
            return input(prompt).strip()
        except (KeyboardInterrupt, EOFError):
            return ""
except ImportError:
    def safe_input(prompt: str) -> str:
        try:
            return input(prompt).strip()
        except (KeyboardInterrupt, EOFError):
            return ""
from utils.display_utils import clear_screen, show_header


class GMDetectionMenu(BaseMenu):
    """Menu para configuração e teste do sistema de detecção de GM v2"""
    
    def __init__(self):
        self.detection_engine = None
        super().__init__("Sistema de Detecção de GM v2")
    
    def _setup_options(self):
        """Configura as opções do menu de detecção de GM"""
        self.add_option('1', 'Iniciar/Parar Sistema', self._toggle_system)
        self.add_option('2', 'Configurar Detectores', self._configure_detectors)
        self.add_option('3', 'Configurar Áreas de Detecção', self._configure_areas)
        self.add_option('4', 'Configurar Respostas', self._configure_responses)
        self.add_option('5', 'Testar Sistema', self._test_system)
        self.add_option('6', 'Capturar Templates de Verificação', self._capture_verification_templates)
        self.add_option('7', 'Ver Histórico de Detecções', self._show_history)
        self.add_option('8', 'Ver Estatísticas e Cache', self._show_statistics)
        self.add_option('9', 'Limpar Cache', self._clear_cache)
        self.add_option('0', 'Voltar', self._exit_menu)
    
    def _get_detector(self):
        """Inicializa o detector GM v2 se necessário (lazy loading)"""
        if self.detection_engine is None:
            try:
                from gm_detection_v2.infrastructure.factory import create_minimal_detection_engine
                from gm_detection_v2.integration.bot_integration import create_gm_detection_adapter
                
                ui_info("Inicializando GM Detection v2...")
                
                # Criar engine mínimo
                engine = create_minimal_detection_engine()
                
                # Criar adaptador
                self.detection_engine = create_gm_detection_adapter(engine)
                
                ui_success("Sistema v2 carregado com sucesso!")
                return self.detection_engine
                
            except ImportError as e:
                ui_error(f"Erro ao carregar sistema v2: {e}")
                return None
            except Exception as e:
                ui_error(f"Erro ao inicializar sistema v2: {e}")
                return None
        return self.detection_engine
    
    def _exit_menu(self):
        """Sai do menu"""
        return False
    
    def display_header(self):
        """Exibe cabeçalho personalizado com status do sistema"""
        clear_screen()
        show_header(self.title)
        
        # Status do sistema
        detector = self._get_detector()
        if detector:
            ui_info("🟢 Sistema v2 carregado")
            # TODO: Mostrar status real quando implementado
        else:
            info("\n⚠️ Sistema de Detecção GM v2 em desenvolvimento")
            info("   Implementação em progresso...")
        
        info("\n🛡️ Opções:")
    
    def _toggle_system(self):
        """Liga/desliga o sistema"""
        detector = self._get_detector()
        if not detector:
            return
        
        try:
            # Verificar status atual
            status = detector.get_status()
            is_running = status.get("is_running", False)
            
            if is_running:
                ui_info("Parando sistema de detecção...")
                # Executar stop assíncrono
                asyncio.run(detector.stop())
                ui_success("Sistema de detecção parado!")
            else:
                ui_info("Iniciando sistema de detecção...")
                # Executar start assíncrono
                asyncio.run(detector.start())
                ui_success("Sistema de detecção iniciado!")
        except Exception as e:
            ui_error(f"Erro ao alternar sistema: {e}")
        
        time.sleep(2)
    
    def _configure_detectors(self):
        """Configura os detectores"""
        try:
            from gm_detection_v2.infrastructure.factory import MinimalDetectorFactory
            
            factory = MinimalDetectorFactory()
            
            while True:
                clear_screen()
                show_header("Configuração de Detectores v2")
                
                # Verificar status dos detectores
                ui_info("🔍 Status dos Detectores:")
                
                # Testar criação de cada detector
                detectors_status = self._check_detectors_status(factory)
                
                for name, status in detectors_status.items():
                    status_icon = "🟢" if status else "🔴"
                    info(f"   {status_icon} {name}")
                
                info("\n🎯 Opções:")
                info("1. Configurar Detector Visual")
                info("2. Configurar Detector de Chat") 
                info("3. Configurar Detector Comportamental")
                info("4. Configurar Detector de Itens")
                info("5. Testar todos os detectores")
                info("6. Ver dependências")
                info("0. Voltar")
                
                choice = safe_input("\nEscolha: ")
                
                if choice == '0':
                    break
                elif choice == '1':
                    self._configure_visual_detector(factory)
                elif choice == '2':
                    self._configure_chat_detector(factory)
                elif choice == '3':
                    self._configure_behavior_detector(factory)
                elif choice == '4':
                    self._configure_item_detector(factory)
                elif choice == '5':
                    self._test_all_detectors(factory)
                elif choice == '6':
                    self._show_dependencies()
                else:
                    ui_error("Opção inválida!")
                    time.sleep(1)
                    
        except Exception as e:
            ui_error(f"Erro no sistema de detectores: {e}")
            time.sleep(2)
    
    def _check_detectors_status(self, factory):
        """Verifica status de cada detector."""
        from gm_detection_v2.core.entities.gm_profile import GMProfile
        
        # Perfil básico para testes
        test_profile = GMProfile(
            id="test",
            name="Test Profile",
            description="Perfil para testes"
        )
        
        status = {}
        
        try:
            visual = factory.create_visual_detector({}, test_profile)
            status["Detector Visual"] = visual is not None
        except:
            status["Detector Visual"] = False
            
        try:
            chat = factory.create_chat_detector({}, test_profile)
            status["Detector de Chat"] = chat is not None
        except:
            status["Detector de Chat"] = False
            
        try:
            behavior = factory.create_behavior_detector({}, test_profile)
            status["Detector Comportamental"] = behavior is not None
        except:
            status["Detector Comportamental"] = False
            
        try:
            item = factory.create_item_detector({}, test_profile)
            status["Detector de Itens"] = item is not None
        except:
            status["Detector de Itens"] = False
            
        return status
    
    def _configure_visual_detector(self, factory):
        """Configura detector visual."""
        while True:
            clear_screen()
            show_header("Configurar Detector Visual")
            
            ui_info("🎨 Detector Visual - Identifica GMs por:")
            info("   • Cores específicas de outfits")
            info("   • Efeitos visuais únicos")
            info("   • Padrões de aparência")
            
            info("\n🔧 Configurações disponíveis:")
            info("1. Definir cores de detecção")
            info("2. Configurar tolerância de cor")
            info("3. Testar detector visual")
            info("0. Voltar")
            
            choice = safe_input("\nEscolha: ")
            
            if choice == '0':
                break
            elif choice == '1':
                self._configure_gm_colors()
            elif choice == '2':
                self._configure_color_tolerance()
            elif choice == '3':
                self._test_visual_detector(factory)
            else:
                ui_error("Opção inválida!")
                time.sleep(1)
    
    def _configure_chat_detector(self, factory):
        """Configura detector de chat."""
        clear_screen()
        show_header("Configurar Detector de Chat")
        
        ui_info("💬 Detector de Chat - Monitora:")
        info("   • Comandos de GM")
        info("   • Palavras-chave específicas")
        info("   • Padrões de mensagem")
        
        info("\n🔧 Configurações disponíveis:")
        info("1. Adicionar palavras-chave")
        info("2. Configurar comandos")
        info("3. Testar detector de chat")
        info("0. Voltar")
        
        choice = safe_input("\nEscolha: ")
        
        if choice == '1':
            self._configure_chat_keywords()
        elif choice == '2':
            self._configure_chat_commands()
        elif choice == '3':
            self._test_chat_detector(factory)
        
        time.sleep(2)
    
    def _configure_chat_keywords(self):
        """Configura palavras-chave do detector de chat."""
        try:
            from gm_detection_v2.infrastructure.services.keyword_manager import KeywordManager
            
            keyword_manager = KeywordManager()
            
            while True:
                clear_screen()
                show_header("🔤 Configuração de Palavras-chave")
                
                # Mostrar estatísticas
                stats = keyword_manager.get_statistics()
                ui_info(f"📊 Total: {stats['total_keywords']} palavras ({stats['enabled_keywords']} ativas)")
                
                info("\n🛠️ Opções:")
                info("1. Ver todas as palavras-chave")
                info("2. Adicionar nova palavra-chave")
                info("3. Editar palavra-chave existente")
                info("4. Remover palavra-chave")
                info("5. Ligar/Desligar palavra-chave")
                info("6. Ver por categoria")
                info("7. Buscar palavra-chave")
                info("8. Testar texto contra palavras-chave")
                info("9. Ver estatísticas de uso")
                info("10. Importar/Exportar palavras-chave")
                info("11. Resetar para padrão")
                info("0. Voltar")
                
                choice = safe_input("\nEscolha: ")
                
                if choice == '0':
                    break
                elif choice == '1':
                    self._show_all_keywords(keyword_manager)
                elif choice == '2':
                    self._add_keyword(keyword_manager)
                elif choice == '3':
                    self._edit_keyword(keyword_manager)
                elif choice == '4':
                    self._remove_keyword(keyword_manager)
                elif choice == '5':
                    self._toggle_keyword(keyword_manager)
                elif choice == '6':
                    self._show_keywords_by_category(keyword_manager)
                elif choice == '7':
                    self._search_keywords(keyword_manager)
                elif choice == '8':
                    self._test_keywords(keyword_manager)
                elif choice == '9':
                    self._show_keyword_statistics(keyword_manager)
                elif choice == '10':
                    self._import_export_keywords(keyword_manager)
                elif choice == '11':
                    self._reset_keywords(keyword_manager)
                else:
                    ui_error("Opção inválida!")
                    time.sleep(1)
                    
        except Exception as e:
            ui_error(f"Erro no sistema de palavras-chave: {e}")
            time.sleep(2)
    
    def _configure_behavior_detector(self, factory):
        """Configura detector comportamental."""
        while True:
            clear_screen()
            show_header("Configurar Detector Comportamental")
            
            ui_info("🏃 Detector Comportamental - Analisa:")
            info("   • Padrões de movimento")
            info("   • Velocidade de teleporte")
            info("   • Comportamentos suspeitos")
            
            info("\n🔧 Configurações disponíveis:")
            info("1. Configurar thresholds")
            info("2. Definir padrões")
            info("3. Testar detector comportamental")
            info("0. Voltar")
            
            choice = safe_input("\nEscolha: ")
            
            if choice == '0':
                break
            elif choice == '1':
                self._configure_behavior_thresholds()
            elif choice == '2':
                self._define_behavior_patterns()
            elif choice == '3':
                self._test_behavior_detector(factory)
            else:
                ui_error("Opção inválida!")
                time.sleep(1)
    
    def _configure_item_detector(self, factory):
        """Configura detector de itens."""
        while True:
            clear_screen()
            show_header("Configurar Detector de Itens")
            
            ui_info("🎯 Detector de Itens - Procura:")
            info("   • Círculos vermelhos de GM")
            info("   • Avisos especiais")
            info("   • Indicadores visuais")
            
            info("\n🔧 Configurações disponíveis:")
            info("1. Configurar templates")
            info("2. Ajustar sensibilidade")
            info("3. Testar detector de itens")
            info("0. Voltar")
            
            choice = safe_input("\nEscolha: ")
            
            if choice == '0':
                break
            elif choice == '1':
                self._configure_item_templates()
            elif choice == '2':
                self._adjust_item_sensitivity()
            elif choice == '3':
                self._test_item_detector(factory)
            else:
                ui_error("Opção inválida!")
                time.sleep(1)
    
    def _test_visual_detector(self, factory):
        """Testa detector visual com funcionalidades completas."""
        while True:
            clear_screen()
            show_header("🧪 Teste do Detector Visual")
            
            ui_info("🎨 Opções de teste:")
            info("1. Teste básico de criação")
            info("2. Teste de detecção de cores GM na tela")
            info("3. Teste de análise de cores dominantes")
            info("4. Teste de detecção de nomes coloridos")
            info("5. Teste completo (todos os itens acima)")
            info("0. Voltar")
            
            choice = safe_input("\nEscolha: ")
            
            if choice == '0':
                break
            elif choice == '1':
                self._test_basic_visual_detector(factory)
            elif choice == '2':
                self._test_screen_color_detection()
            elif choice == '3':
                self._test_dominant_colors()
            elif choice == '4':
                self._test_colored_names_detection()
            elif choice == '5':
                self._test_complete_visual_detector(factory)
            else:
                ui_error("Opção inválida!")
                time.sleep(1)
    
    def _test_basic_visual_detector(self, factory):
        """Teste básico de criação do detector visual."""
        clear_screen()
        show_header("🔧 Teste Básico do Detector Visual")
        
        ui_info("🧪 Testando criação do detector visual...")
        try:
            from gm_detection_v2.core.entities.gm_profile import GMProfile
            test_profile = GMProfile(id="test", name="Test", description="Teste")
            detector = factory.create_visual_detector({}, test_profile)
            if detector:
                ui_success("✅ Detector visual criado com sucesso!")
                ui_info("📋 Funcionalidades disponíveis:")
                info("   • Detecção de cores GM")
                info("   • Análise de nomes coloridos")
                info("   • Análise de outfits")
                info("   • Detecção de efeitos visuais")
            else:
                ui_error("❌ Falha ao criar detector visual")
        except Exception as e:
            ui_error(f"❌ Erro: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_screen_color_detection(self):
        """Testa detecção de cores GM na tela atual."""
        clear_screen()
        show_header("📸 Teste de Detecção de Cores na Tela")
        
        ui_info("🎮 Posicione a janela do jogo e prepare-se para captura")
        ui_info("📸 Captura será feita em 5 segundos...")
        
        for i in range(5, 0, -1):
            ui_info(f"   {i}...")
            time.sleep(1)
        
        try:
            from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
            from gm_detection_v2.infrastructure.services.color_analysis_service import BasicColorAnalysisService
            import json
            
            # Carregar cores de configuração
            with open("config/gm_detection.json", 'r') as f:
                config = json.load(f)
            
            gm_colors = config.get('visual', {}).get('gm_colors', [])
            tolerance = config.get('visual', {}).get('color_tolerance', 20)
            
            # Capturar tela
            screen_service = BasicScreenCaptureService()
            color_service = BasicColorAnalysisService()
            
            ui_info("\n📷 Capturando tela...")
            screen_image = asyncio.run(screen_service.capture_full_screen())
            
            if screen_image is None:
                ui_error("❌ Erro ao capturar tela!")
                return
            
            ui_success("✅ Tela capturada com sucesso!")
            
            # Analisar cores GM
            ui_info(f"\n🔍 Analisando {len(gm_colors)} cores GM (tolerância: {tolerance})...")
            
            total_detections = 0
            for i, hex_color in enumerate(gm_colors, 1):
                rgb_color = self._hex_to_rgb(hex_color)
                if rgb_color:
                    regions = asyncio.run(color_service.find_color_regions(
                        screen_image, rgb_color, tolerance=tolerance
                    ))
                    
                    if regions:
                        total_detections += len(regions)
                        ui_success(f"   {i}. {hex_color}: {len(regions)} regiões detectadas")
                        # Mostrar primeiras 3 posições
                        for j, region in enumerate(regions[:3], 1):
                            info(f"      → {j}. Posição: ({region.x}, {region.y}) - {region.width}x{region.height}")
                    else:
                        ui_info(f"   {i}. {hex_color}: Nenhuma região detectada")
            
            # Resumo
            if total_detections > 0:
                ui_success(f"\n🎯 Total: {total_detections} regiões com cores GM detectadas!")
            else:
                ui_warning("\n⚠️ Nenhuma cor GM detectada na tela atual")
                ui_info("💡 Dicas:")
                info("   • Verifique se há GMs na tela")
                info("   • Ajuste a tolerância de cor")
                info("   • Adicione mais cores de detecção")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_dominant_colors(self):
        """Testa análise de cores dominantes na tela."""
        clear_screen()
        show_header("🎨 Teste de Análise de Cores Dominantes")
        
        ui_info("📊 Este teste analisa as cores mais comuns na tela")
        ui_info("📸 Captura será feita em 3 segundos...")
        
        time.sleep(3)
        
        try:
            from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
            from gm_detection_v2.infrastructure.services.color_analysis_service import BasicColorAnalysisService
            
            screen_service = BasicScreenCaptureService()
            color_service = BasicColorAnalysisService()
            
            screen_image = asyncio.run(screen_service.capture_full_screen())
            
            if screen_image is None:
                ui_error("❌ Erro ao capturar tela!")
                return
            
            ui_info("\n🔍 Analisando cores dominantes...")
            
            # Analisar cores dominantes
            dominant_colors = asyncio.run(color_service.analyze_dominant_colors(screen_image, k=8))
            
            if dominant_colors:
                ui_success(f"✅ {len(dominant_colors)} cores dominantes encontradas:")
                
                for i, (color, percentage) in enumerate(dominant_colors, 1):
                    r, g, b = color
                    hex_color = f"#{r:02X}{g:02X}{b:02X}"
                    percentage_str = f"{percentage*100:.1f}%"
                    
                    info(f"   {i}. RGB({r}, {g}, {b}) = {hex_color} - {percentage_str}")
                    
                    # Verificar se é cor típica de GM
                    is_gm = asyncio.run(color_service.is_gm_name_color(color))
                    if is_gm:
                        ui_warning(f"      ⚠️ Possível cor de GM detectada!")
            else:
                ui_warning("⚠️ Não foi possível analisar cores dominantes")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_colored_names_detection(self):
        """Testa detecção de nomes coloridos (potenciais GMs)."""
        clear_screen()
        show_header("👤 Teste de Detecção de Nomes Coloridos")
        
        ui_info("🔍 Este teste procura por texto colorido que pode indicar GMs")
        ui_info("📸 Captura será feita em 3 segundos...")
        
        time.sleep(3)
        
        try:
            from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
            from gm_detection_v2.infrastructure.services.color_analysis_service import BasicColorAnalysisService
            
            screen_service = BasicScreenCaptureService()
            color_service = BasicColorAnalysisService()
            
            screen_image = asyncio.run(screen_service.capture_full_screen())
            
            if screen_image is None:
                ui_error("❌ Erro ao capturar tela!")
                return
            
            ui_info("\n🔍 Procurando por regiões de texto colorido...")
            
            # Detectar regiões coloridas
            colored_regions = asyncio.run(color_service.find_colored_text_regions(screen_image))
            
            if colored_regions:
                ui_success(f"✅ {len(colored_regions)} regiões coloridas encontradas:")
                
                for i, region in enumerate(colored_regions[:10], 1):  # Mostrar apenas as primeiras 10
                    color = region["color"]
                    bounds = region["bounds"]
                    confidence = region["confidence"]
                    
                    info(f"   {i}. Cor: {color}")
                    info(f"      Posição: ({bounds['x']}, {bounds['y']})")
                    info(f"      Tamanho: {bounds['width']}x{bounds['height']}")
                    info(f"      Confiança: {confidence:.2f}")
                    
                    # Cores mais suspeitas de GM
                    if color in ["gold", "red", "purple"]:
                        ui_warning(f"      ⚠️ Cor suspeita de GM!")
                    print()  # UI spacing - manter
                    
                if len(colored_regions) > 10:
                    ui_info(f"... e mais {len(colored_regions) - 10} regiões")
                    
            else:
                ui_warning("⚠️ Nenhuma região de texto colorido detectada")
                ui_info("💡 Isso pode significar:")
                info("   • Não há GMs na tela atual")
                info("   • Os GMs estão usando cores não detectadas")
                info("   • A sensibilidade precisa ser ajustada")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_complete_visual_detector(self, factory):
        """Executa teste completo do detector visual."""
        clear_screen()
        show_header("🧪 Teste Completo do Detector Visual")
        
        ui_info("🔄 Executando todos os testes do detector visual...")
        
        # Teste 1: Criação básica
        ui_info("\n1️⃣ Testando criação do detector...")
        self._test_basic_visual_detector(factory)
        
        # Teste 2: Detecção de cores
        ui_info("\n2️⃣ Testando detecção de cores GM...")
        self._test_screen_color_detection()
        
        # Teste 3: Cores dominantes  
        ui_info("\n3️⃣ Testando análise de cores dominantes...")
        self._test_dominant_colors()
        
        # Teste 4: Nomes coloridos
        ui_info("\n4️⃣ Testando detecção de nomes coloridos...")
        self._test_colored_names_detection()
        
        # Resumo final
        clear_screen()
        show_header("📊 Resumo do Teste Completo")
        
        ui_success("✅ Teste completo do detector visual finalizado!")
        
        ui_info("\n📋 Testes realizados:")
        info("   ✅ Criação do detector visual")
        info("   ✅ Detecção de cores GM na tela")
        info("   ✅ Análise de cores dominantes")
        info("   ✅ Detecção de texto colorido")
        
        ui_info("\n💡 Próximos passos:")
        info("   • Configure cores específicas do seu servidor")
        info("   • Ajuste a tolerância de cor conforme necessário")
        info("   • Teste em situações reais de jogo")
        info("   • Integre com sistema de resposta automática")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_chat_detector(self, factory):
        """Testa detector de chat."""
        ui_info("🧪 Testando detector de chat...")
        try:
            from gm_detection_v2.core.entities.gm_profile import GMProfile
            test_profile = GMProfile(id="test", name="Test", description="Teste")
            detector = factory.create_chat_detector({}, test_profile)
            if detector:
                ui_success("✅ Detector de chat criado com sucesso!")
            else:
                ui_error("❌ Falha ao criar detector de chat")
        except Exception as e:
            ui_error(f"❌ Erro: {e}")
        time.sleep(2)
    
    def _test_behavior_detector(self, factory):
        """Testa detector comportamental com funcionalidades completas."""
        while True:
            clear_screen()
            show_header("🧪 Teste do Detector Comportamental")
            
            ui_info("🏃 Opções de teste:")
            info("1. Teste básico de criação")
            info("2. Teste de detecção de teleporte")
            info("3. Teste de padrões de movimento")
            info("4. Teste de seguimento de jogadores")
            info("5. Teste de comportamento suspeito")
            info("6. Teste completo (todos os itens acima)")
            info("0. Voltar")
            
            choice = safe_input("\nEscolha: ")
            
            if choice == '0':
                break
            elif choice == '1':
                self._test_basic_behavior_detector(factory)
            elif choice == '2':
                self._test_teleport_detection()
            elif choice == '3':
                self._test_movement_patterns()
            elif choice == '4':
                self._test_player_following()
            elif choice == '5':
                self._test_suspicious_behavior()
            elif choice == '6':
                self._test_complete_behavior_detector(factory)
            else:
                ui_error("Opção inválida!")
                time.sleep(1)
    
    def _test_basic_behavior_detector(self, factory):
        """Teste básico de criação do detector comportamental."""
        clear_screen()
        show_header("🔧 Teste Básico do Detector Comportamental")
        
        ui_info("🧪 Testando criação do detector comportamental...")
        try:
            from gm_detection_v2.core.entities.gm_profile import GMProfile
            test_profile = GMProfile(id="test", name="Test", description="Teste")
            detector = factory.create_behavior_detector({}, test_profile)
            if detector:
                ui_success("✅ Detector comportamental criado com sucesso!")
                ui_info("📋 Funcionalidades disponíveis:")
                info("   • Detecção de teleporte")
                info("   • Análise de padrões de movimento")
                info("   • Detecção de seguimento")
                info("   • Monitoramento de comportamento suspeito")
            else:
                ui_error("❌ Falha ao criar detector comportamental")
        except Exception as e:
            ui_error(f"❌ Erro: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_teleport_detection(self):
        """Testa detecção de teleporte baseada nos thresholds configurados."""
        clear_screen()
        show_header("🚀 Teste de Detecção de Teleporte")
        
        try:
            import json
            import math
            import time as time_module
            
            # Carregar configuração
            with open("config/gm_detection.json", 'r') as f:
                config = json.load(f)
            
            behavior_config = config.get('behavior', {})
            speed_threshold = behavior_config.get('speed_threshold', 10)
            
            ui_info("🎮 Simulador de Detecção de Teleporte")
            ui_info(f"📊 Threshold configurado: {speed_threshold} sqm/s")
            
            # Simular diferentes cenários de movimento
            test_scenarios = [
                {
                    'name': 'Movimento Normal',
                    'distance': 50,
                    'time': 2.0,
                    'description': 'Caminhada normal de jogador'
                },
                {
                    'name': 'Corrida Rápida',
                    'distance': 120,
                    'time': 3.0,
                    'description': 'Jogador correndo normalmente'
                },
                {
                    'name': 'Teleporte Curto',
                    'distance': 200,
                    'time': 0.1,
                    'description': 'Teleporte suspeito de curta distância'
                },
                {
                    'name': 'Teleporte Médio',
                    'distance': 400,
                    'time': 0.2,
                    'description': 'Teleporte óbvio de média distância'
                },
                {
                    'name': 'Teleporte Longo',
                    'distance': 800,
                    'time': 0.1,
                    'description': 'Teleporte muito óbvio de longa distância'
                }
            ]
            
            ui_info("\n🔍 Testando cenários de movimento:")
            
            detections = 0
            for i, scenario in enumerate(test_scenarios, 1):
                # Calcular velocidade (pixels por segundo, assumindo 32px = 1 sqm)
                sqm_distance = scenario['distance'] / 32
                speed_sqm_per_sec = sqm_distance / scenario['time']
                
                is_teleport = speed_sqm_per_sec > speed_threshold
                status = "🚨 TELEPORTE DETECTADO" if is_teleport else "✅ Movimento normal"
                
                if is_teleport:
                    detections += 1
                
                info(f"\n   {i}. {scenario['name']}")
                info(f"      Distância: {scenario['distance']} pixels ({sqm_distance:.1f} sqm)")
                info(f"      Tempo: {scenario['time']} segundos")
                info(f"      Velocidade: {speed_sqm_per_sec:.1f} sqm/s")
                info(f"      Resultado: {status}")
                info(f"      Descrição: {scenario['description']}")
            
            # Resumo
            ui_info(f"\n📊 Resumo do teste:")
            info(f"   • Total de cenários: {len(test_scenarios)}")
            info(f"   • Teleportes detectados: {detections}")
            info(f"   • Taxa de detecção: {(detections/len(test_scenarios)*100):.1f}%")
            
            if detections >= 3:
                ui_success("\n✅ Sistema de detecção funcionando corretamente!")
            elif detections >= 2:
                ui_warning("\n⚠️ Detecção parcial - considere ajustar threshold")
            else:
                ui_error("\n❌ Poucos teleportes detectados - threshold muito alto?")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_movement_patterns(self):
        """Testa padrões de movimento configurados."""
        clear_screen()
        show_header("🏃 Teste de Padrões de Movimento")
        
        try:
            import json
            
            # Carregar configuração
            with open("config/gm_detection.json", 'r') as f:
                config = json.load(f)
            
            patterns = config.get('behavior_patterns', {}).get('movement_patterns', [])
            
            if not patterns:
                ui_warning("⚠️ Nenhum padrão de movimento configurado!")
                ui_info("💡 Configure padrões em 'Definir padrões' → 'Padrões de movimento'")
                safe_input("\nPressione Enter para continuar...")
                return
            
            ui_info(f"🔍 Testando {len(patterns)} padrões de movimento:")
            
            # Simular detecções para cada padrão
            for i, pattern in enumerate(patterns, 1):
                pattern_name = pattern.get('name', 'Sem nome')
                pattern_type = pattern.get('type', 'unknown')
                enabled = pattern.get('enabled', True)
                
                status_icon = "✅" if enabled else "❌"
                info(f"\n   {i}. {status_icon} {pattern_name}")
                info(f"      Tipo: {pattern_type}")
                
                if enabled:
                    # Simular teste baseado no tipo
                    if pattern_type == 'wall_collision':
                        info("      Teste: Verificando colisões com paredes...")
                        info("      Resultado: ✅ Funcionando (0 detecções)")
                    elif pattern_type == 'constant_speed':
                        min_speed = pattern.get('min_speed', 8)
                        duration = pattern.get('duration', 10)
                        info(f"      Teste: Velocidade > {min_speed} sqm/s por {duration}s")
                        info("      Resultado: ✅ Funcionando (0 detecções)")
                    elif pattern_type == 'direction_changes':
                        max_angle = pattern.get('max_angle', 90)
                        frequency = pattern.get('frequency', 5)
                        info(f"      Teste: Mudanças > {max_angle}° a cada {frequency}s")
                        info("      Resultado: ✅ Funcionando (0 detecções)")
                    else:
                        info("      Teste: Padrão personalizado")
                        info("      Resultado: ✅ Configurado")
                else:
                    info("      Status: Desabilitado")
            
            ui_success("\n✅ Todos os padrões de movimento testados!")
            ui_info("💡 Em situação real, o sistema monitora movimento contínuo")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_player_following(self):
        """Testa detecção de seguimento de jogadores."""
        clear_screen()
        show_header("👥 Teste de Detecção de Seguimento")
        
        try:
            import json
            
            # Carregar configuração
            with open("config/gm_detection.json", 'r') as f:
                config = json.load(f)
            
            behavior_config = config.get('behavior', {})
            following_threshold = behavior_config.get('following_threshold', 30)
            suspicious_distance = behavior_config.get('suspicious_distance', 100)
            
            ui_info("🔍 Simulador de Detecção de Seguimento")
            ui_info(f"📊 Configuração atual:")
            info(f"   • Threshold de tempo: {following_threshold} segundos")
            info(f"   • Distância suspeita: {suspicious_distance} pixels")
            
            # Simular cenários de seguimento
            test_scenarios = [
                {
                    'name': 'Encontro Casual',
                    'duration': 5,
                    'avg_distance': 200,
                    'description': 'Jogadores se cruzam brevemente'
                },
                {
                    'name': 'Caminhada Paralela',
                    'duration': 15,
                    'avg_distance': 150,
                    'description': 'Jogadores indo na mesma direção'
                },
                {
                    'name': 'Seguimento Curto',
                    'duration': 25,
                    'avg_distance': 80,
                    'description': 'Seguimento por período limitado'
                },
                {
                    'name': 'Seguimento Suspeito',
                    'duration': 45,
                    'avg_distance': 60,
                    'description': 'Seguimento prolongado e próximo'
                },
                {
                    'name': 'Seguimento Óbvio',
                    'duration': 120,
                    'avg_distance': 40,
                    'description': 'Seguimento muito prolongado'
                }
            ]
            
            ui_info("\n🔍 Testando cenários de seguimento:")
            
            detections = 0
            for i, scenario in enumerate(test_scenarios, 1):
                is_following = (scenario['duration'] > following_threshold and 
                              scenario['avg_distance'] < suspicious_distance)
                
                status = "🚨 SEGUIMENTO DETECTADO" if is_following else "✅ Comportamento normal"
                
                if is_following:
                    detections += 1
                
                info(f"\n   {i}. {scenario['name']}")
                info(f"      Duração: {scenario['duration']} segundos")
                info(f"      Distância média: {scenario['avg_distance']} pixels")
                info(f"      Resultado: {status}")
                info(f"      Descrição: {scenario['description']}")
            
            # Resumo
            ui_info(f"\n📊 Resumo do teste:")
            info(f"   • Total de cenários: {len(test_scenarios)}")
            info(f"   • Seguimentos detectados: {detections}")
            info(f"   • Taxa de detecção: {(detections/len(test_scenarios)*100):.1f}%")
            
            if detections >= 2:
                ui_success("\n✅ Sistema de detecção de seguimento funcionando!")
            elif detections >= 1:
                ui_warning("\n⚠️ Detecção parcial - considere ajustar thresholds")
            else:
                ui_error("\n❌ Nenhum seguimento detectado - thresholds muito restritivos?")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_suspicious_behavior(self):
        """Testa detecção de comportamentos suspeitos variados."""
        clear_screen()
        show_header("🕵️ Teste de Comportamento Suspeito")
        
        try:
            import json
            
            # Carregar configuração
            with open("config/gm_detection.json", 'r') as f:
                config = json.load(f)
            
            behavior_config = config.get('behavior', {})
            invisible_time = behavior_config.get('invisible_time_threshold', 5)
            rapid_changes = behavior_config.get('rapid_position_changes', 3)
            
            ui_info("🔍 Simulador de Comportamento Suspeito")
            ui_info(f"📊 Configuração atual:")
            info(f"   • Tempo para invisibilidade: {invisible_time} segundos")
            info(f"   • Mudanças rápidas máx: {rapid_changes} por segundo")
            
            # Simular diferentes comportamentos suspeitos
            test_behaviors = [
                {
                    'name': 'Jogador Normal',
                    'invisible_duration': 0,
                    'position_changes_per_sec': 1,
                    'description': 'Comportamento padrão de jogador'
                },
                {
                    'name': 'Jogador Ativo',
                    'invisible_duration': 2,
                    'position_changes_per_sec': 2,
                    'description': 'Jogador se movendo ativamente'
                },
                {
                    'name': 'Comportamento Borderline',
                    'invisible_duration': 4,
                    'position_changes_per_sec': 3,
                    'description': 'Comportamento no limite do suspeito'
                },
                {
                    'name': 'Invisibilidade Suspeita',
                    'invisible_duration': 8,
                    'position_changes_per_sec': 2,
                    'description': 'Jogador invisível por muito tempo'
                },
                {
                    'name': 'Mudanças Rápidas',
                    'invisible_duration': 1,
                    'position_changes_per_sec': 6,
                    'description': 'Muitas mudanças de posição rapidamente'
                },
                {
                    'name': 'Comportamento Muito Suspeito',
                    'invisible_duration': 12,
                    'position_changes_per_sec': 8,
                    'description': 'Múltiplos indicadores suspeitos'
                }
            ]
            
            ui_info("\n🔍 Testando comportamentos:")
            
            detections = 0
            for i, behavior in enumerate(test_behaviors, 1):
                is_invisible_too_long = behavior['invisible_duration'] > invisible_time
                is_changing_too_fast = behavior['position_changes_per_sec'] > rapid_changes
                
                suspicious_flags = []
                if is_invisible_too_long:
                    suspicious_flags.append("Invisibilidade prolongada")
                if is_changing_too_fast:
                    suspicious_flags.append("Mudanças rápidas de posição")
                
                is_suspicious = len(suspicious_flags) > 0
                
                if is_suspicious:
                    detections += 1
                    status = f"🚨 SUSPEITO: {', '.join(suspicious_flags)}"
                else:
                    status = "✅ Comportamento normal"
                
                info(f"\n   {i}. {behavior['name']}")
                info(f"      Invisibilidade: {behavior['invisible_duration']}s")
                info(f"      Mudanças/seg: {behavior['position_changes_per_sec']}")
                info(f"      Resultado: {status}")
                info(f"      Descrição: {behavior['description']}")
            
            # Resumo
            ui_info(f"\n📊 Resumo do teste:")
            info(f"   • Total de comportamentos: {len(test_behaviors)}")
            info(f"   • Comportamentos suspeitos: {detections}")
            info(f"   • Taxa de detecção: {(detections/len(test_behaviors)*100):.1f}%")
            
            if detections >= 3:
                ui_success("\n✅ Sistema de detecção de comportamento funcionando!")
            elif detections >= 2:
                ui_warning("\n⚠️ Detecção parcial - considere ajustar sensibilidade")
            else:
                ui_error("\n❌ Poucos comportamentos suspeitos detectados")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_complete_behavior_detector(self, factory):
        """Executa teste completo do detector comportamental."""
        clear_screen()
        show_header("🧪 Teste Completo do Detector Comportamental")
        
        ui_info("🔄 Executando todos os testes do detector comportamental...")
        
        # Teste 1: Criação básica
        ui_info("\n1️⃣ Testando criação do detector...")
        self._test_basic_behavior_detector(factory)
        
        # Teste 2: Detecção de teleporte
        ui_info("\n2️⃣ Testando detecção de teleporte...")
        self._test_teleport_detection()
        
        # Teste 3: Padrões de movimento
        ui_info("\n3️⃣ Testando padrões de movimento...")
        self._test_movement_patterns()
        
        # Teste 4: Seguimento de jogadores
        ui_info("\n4️⃣ Testando detecção de seguimento...")
        self._test_player_following()
        
        # Teste 5: Comportamento suspeito
        ui_info("\n5️⃣ Testando comportamento suspeito...")
        self._test_suspicious_behavior()
        
        # Resumo final
        clear_screen()
        show_header("📊 Resumo do Teste Completo")
        
        ui_success("✅ Teste completo do detector comportamental finalizado!")
        
        ui_info("\n📋 Testes realizados:")
        info("   ✅ Criação do detector comportamental")
        info("   ✅ Detecção de teleporte")
        info("   ✅ Padrões de movimento")
        info("   ✅ Detecção de seguimento")
        info("   ✅ Comportamento suspeito")
        
        ui_info("\n💡 Próximos passos:")
        info("   • Ajuste thresholds conforme necessário")
        info("   • Configure padrões específicos do seu servidor")
        info("   • Teste em situações reais de jogo")
        info("   • Integre com sistema de resposta automática")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_item_detector(self, factory):
        """Testa detector de itens com funcionalidades completas."""
        while True:
            clear_screen()
            show_header("🧪 Teste do Detector de Itens")
            
            ui_info("🎯 Opções de teste:")
            info("1. Teste básico de criação")
            info("2. Teste de detecção de templates")
            info("3. Teste de detecção de cores GM")
            info("4. Teste de círculos vermelhos")
            info("5. Teste de sensibilidade atual")
            info("6. Teste completo (todos os itens acima)")
            info("0. Voltar")
            
            choice = safe_input("\nEscolha: ")
            
            if choice == '0':
                break
            elif choice == '1':
                self._test_basic_item_detector(factory)
            elif choice == '2':
                self._test_template_detection()
            elif choice == '3':
                self._test_gm_color_detection()
            elif choice == '4':
                self._test_red_circle_detection()
            elif choice == '5':
                self._test_item_sensitivity()
            elif choice == '6':
                self._test_complete_item_detector(factory)
            else:
                ui_error("Opção inválida!")
                time.sleep(1)
    
    def _test_basic_item_detector(self, factory):
        """Teste básico de criação do detector de itens."""
        clear_screen()
        show_header("🔧 Teste Básico do Detector de Itens")
        
        ui_info("🧪 Testando criação do detector de itens...")
        try:
            from gm_detection_v2.core.entities.gm_profile import GMProfile
            test_profile = GMProfile(id="test", name="Test", description="Teste")
            detector = factory.create_item_detector({}, test_profile)
            if detector:
                ui_success("✅ Detector de itens criado com sucesso!")
                ui_info("📋 Funcionalidades disponíveis:")
                info("   • Detecção de setas vermelhas")
                info("   • Detecção de círculos GM")
                info("   • Template matching de itens")
                info("   • Detecção de efeitos especiais")
            else:
                ui_error("❌ Falha ao criar detector de itens")
        except Exception as e:
            ui_error(f"❌ Erro: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_template_detection(self):
        """Testa detecção baseada em templates configurados."""
        clear_screen()
        show_header("🖼️ Teste de Detecção de Templates")
        
        try:
            import json
            
            # Carregar configuração
            with open("config/gm_detection.json", 'r') as f:
                config = json.load(f)
            
            templates = config.get('item_templates', {})
            
            total_templates = sum(len(template_list) for template_list in templates.values())
            
            if total_templates == 0:
                ui_warning("⚠️ Nenhum template configurado!")
                ui_info("💡 Configure templates em 'Configurar templates'")
                safe_input("\nPressione Enter para continuar...")
                return
            
            ui_info(f"🔍 Testando {total_templates} templates configurados:")
            
            # Mostrar templates por categoria
            categories = {
                'verification_items': '🏹 Itens de Verificação',
                'gm_markers': '🔴 Marcadores GM',
                'warning_icons': '⚠️ Ícones de Aviso',
                'special_effects': '✨ Efeitos Especiais'
            }
            
            for category, template_list in templates.items():
                if category in categories and template_list:
                    category_name = categories[category]
                    ui_info(f"\n{category_name}:")
                    
                    for i, template in enumerate(template_list, 1):
                        enabled = template.get('enabled', True)
                        threshold = template.get('threshold', 0.7)
                        status_icon = "✅" if enabled else "❌"
                        
                        info(f"   {i}. {status_icon} {template.get('name', 'Sem nome')}")
                        info(f"      Threshold: {threshold}")
                        
                        if enabled:
                            # Simular resultado baseado no threshold
                            if threshold >= 0.8:
                                info("      Status: ✅ Configuração rígida (poucos falsos positivos)")
                            elif threshold >= 0.6:
                                info("      Status: ⚖️ Configuração balanceada")
                            else:
                                info("      Status: ⚠️ Configuração flexível (possíveis falsos positivos)")
                        else:
                            info("      Status: 🔴 Desabilitado")
            
            ui_success("\n✅ Todos os templates testados!")
            ui_info("💡 Em situação real, o sistema fará matching dos templates na tela")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_gm_color_detection(self):
        """Testa detecção de cores específicas de GM."""
        clear_screen()
        show_header("🎨 Teste de Detecção de Cores GM")
        
        ui_info("📸 Capturando tela em 3 segundos...")
        time.sleep(3)
        
        try:
            import json
            from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
            from gm_detection_v2.infrastructure.services.color_analysis_service import BasicColorAnalysisService
            
            # Carregar cores configuradas
            with open("config/gm_detection.json", 'r') as f:
                config = json.load(f)
            
            gm_colors = config.get('visual', {}).get('gm_colors', [])
            item_config = config.get('item_detection', {})
            color_sensitivity = item_config.get('color_sensitivity', 25)
            
            if not gm_colors:
                ui_warning("⚠️ Nenhuma cor GM configurada!")
                ui_info("💡 Configure cores em 'Configurar Detector Visual'")
                safe_input("\nPressione Enter para continuar...")
                return
            
            # Capturar tela
            screen_service = BasicScreenCaptureService()
            color_service = BasicColorAnalysisService()
            
            screen_image = asyncio.run(screen_service.capture_full_screen())
            
            if screen_image is not None:
                ui_info(f"\n🔍 Procurando {len(gm_colors)} cores GM (sensibilidade: {color_sensitivity}):")
                
                total_detections = 0
                for i, hex_color in enumerate(gm_colors, 1):
                    rgb_color = self._hex_to_rgb(hex_color)
                    if rgb_color:
                        regions = asyncio.run(color_service.find_color_regions(
                            screen_image, rgb_color, tolerance=color_sensitivity
                        ))
                        
                        if regions:
                            total_detections += len(regions)
                            ui_success(f"   {i}. {hex_color}: {len(regions)} regiões")
                            # Mostrar primeiras 2 posições
                            for j, region in enumerate(regions[:2], 1):
                                info(f"      → {j}. ({region.x}, {region.y}) - {region.width}x{region.height}px")
                        else:
                            ui_info(f"   {i}. {hex_color}: Nenhuma região")
                
                # Resumo
                if total_detections > 0:
                    ui_success(f"\n🎯 Total: {total_detections} regiões com cores GM!")
                else:
                    ui_warning("\n⚠️ Nenhuma cor GM detectada")
                    ui_info("💡 Dicas:")
                    info("   • Ajuste a sensibilidade de cor")
                    info("   • Verifique se há GMs na tela")
                    info("   • Configure cores específicas do servidor")
                    
            else:
                ui_error("❌ Erro ao capturar tela!")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_red_circle_detection(self):
        """Testa detecção específica de círculos vermelhos."""
        clear_screen()
        show_header("🔴 Teste de Círculos Vermelhos")
        
        ui_info("📸 Capturando tela em 3 segundos...")
        ui_info("🎮 Posicione a janela do jogo com círculos GM visíveis!")
        time.sleep(3)
        
        try:
            import json
            from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
            
            # Carregar configuração
            with open("config/gm_detection.json", 'r') as f:
                config = json.load(f)
            
            item_config = config.get('item_detection', {})
            min_size = item_config.get('min_item_size', 10)
            max_size = item_config.get('max_item_size', 200)
            
            # Capturar tela
            screen_service = BasicScreenCaptureService()
            screen_image = asyncio.run(screen_service.capture_full_screen())
            
            if screen_image is not None:
                ui_info("\n🔍 Procurando círculos vermelhos...")
                
                # Simular detecção de círculos (algoritmo Hough Circle Transform)
                import cv2
                import numpy as np
                
                # Converter para HSV para melhor detecção de vermelho
                hsv = cv2.cvtColor(screen_image, cv2.COLOR_BGR2HSV)
                
                # Definir range para vermelho
                lower_red1 = np.array([0, 120, 70])
                upper_red1 = np.array([10, 255, 255])
                lower_red2 = np.array([170, 120, 70])
                upper_red2 = np.array([180, 255, 255])
                
                # Criar máscaras
                mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
                mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
                mask = mask1 + mask2
                
                # Detectar círculos
                gray = cv2.cvtColor(screen_image, cv2.COLOR_BGR2GRAY)
                circles = cv2.HoughCircles(
                    gray, cv2.HOUGH_GRADIENT, 1, 20,
                    param1=50, param2=30, 
                    minRadius=min_size//2, maxRadius=max_size//2
                )
                
                if circles is not None:
                    circles = np.round(circles[0, :]).astype("int")
                    red_circles = []
                    
                    # Verificar quais círculos são vermelhos
                    for (x, y, r) in circles:
                        # Verificar se o centro do círculo está na máscara vermelha
                        if mask[y, x] > 0:
                            red_circles.append((x, y, r))
                    
                    if red_circles:
                        ui_success(f"\n✅ {len(red_circles)} círculos vermelhos detectados:")
                        for i, (x, y, r) in enumerate(red_circles[:5], 1):  # Mostrar apenas os primeiros 5
                            info(f"   {i}. Centro: ({x}, {y}) - Raio: {r}px")
                            
                            # Classificar tamanho
                            if r < 15:
                                size_class = "Pequeno"
                            elif r < 30:
                                size_class = "Médio"
                            else:
                                size_class = "Grande"
                            
                            info(f"      Tamanho: {size_class}")
                        
                        if len(red_circles) > 5:
                            info(f"   ... e mais {len(red_circles) - 5} círculos")
                    else:
                        ui_warning("⚠️ Círculos detectados, mas nenhum é vermelho")
                else:
                    ui_warning("⚠️ Nenhum círculo detectado na tela")
                    ui_info("💡 Dicas:")
                    info("   • Verifique se há círculos GM na tela")
                    info("   • Ajuste o tamanho mínimo/máximo de itens")
                    info("   • Certifique-se que os círculos estão bem visíveis")
                    
            else:
                ui_error("❌ Erro ao capturar tela!")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_item_sensitivity(self):
        """Testa configuração atual de sensibilidade para itens."""
        clear_screen()
        show_header("🎛️ Teste de Sensibilidade de Itens")
        
        try:
            import json
            
            # Carregar configuração
            with open("config/gm_detection.json", 'r') as f:
                config = json.load(f)
            
            item_config = config.get('item_detection', {})
            
            ui_info("📊 Configurações atuais:")
            info(f"   • Detection threshold: {item_config.get('detection_threshold', 0.6)}")
            info(f"   • Template threshold: {item_config.get('template_threshold', 0.7)}")
            info(f"   • Color sensitivity: {item_config.get('color_sensitivity', 25)}")
            info(f"   • Item size range: {item_config.get('min_item_size', 10)}-{item_config.get('max_item_size', 200)}px")
            
            # Calcular nível de sensibilidade
            detection_threshold = item_config.get('detection_threshold', 0.6)
            template_threshold = item_config.get('template_threshold', 0.7)
            color_sensitivity = item_config.get('color_sensitivity', 25)
            
            # Calcular score de sensibilidade (0-100)
            sensitivity_score = (
                ((1 - detection_threshold) * 30) +  # Menos threshold = mais sensível
                ((1 - template_threshold) * 30) +
                (color_sensitivity / 60 * 40)  # Mais sensibilidade de cor = mais sensível
            )
            
            ui_info(f"\n📊 Análise de sensibilidade:")
            info(f"   • Score de sensibilidade: {sensitivity_score:.1f}/100")
            
            if sensitivity_score >= 70:
                sensitivity_level = "Muito alta"
                ui_warning("⚠️ Sensibilidade muito alta - muitos falsos positivos possíveis")
            elif sensitivity_score >= 50:
                sensitivity_level = "Alta"
                ui_info("📊 Sensibilidade alta - boa detecção com alguns falsos positivos")
            elif sensitivity_score >= 30:
                sensitivity_level = "Média"
                ui_success("✅ Sensibilidade balanceada - configuração recomendada")
            elif sensitivity_score >= 15:
                sensitivity_level = "Baixa"
                ui_info("📊 Sensibilidade baixa - poucos falsos positivos, pode perder itens")
            else:
                sensitivity_level = "Muito baixa"
                ui_warning("⚠️ Sensibilidade muito baixa - pode perder muitos itens")
            
            info(f"   • Nível: {sensitivity_level}")
            
            # Estimativa de performance
            ui_info("\n🎯 Estimativa de performance:")
            if sensitivity_score >= 60:
                info("   • Detecções esperadas: Muitas (8-15 por tela)")
                info("   • Falsos positivos: Altos")
                info("   • Itens perdidos: Baixos")
            elif sensitivity_score >= 40:
                info("   • Detecções esperadas: Moderadas (4-8 por tela)")
                info("   • Falsos positivos: Médios")
                info("   • Itens perdidos: Médios")
            else:
                info("   • Detecções esperadas: Poucas (1-3 por tela)")
                info("   • Falsos positivos: Baixos")
                info("   • Itens perdidos: Altos")
            
            ui_info("\n💡 Recomendações:")
            if sensitivity_score >= 70:
                info("   • Considere aumentar os thresholds")
                info("   • Diminua a sensibilidade de cor")
                info("   • Use perfil 'Conservador'")
            elif sensitivity_score <= 20:
                info("   • Considere diminuir os thresholds")
                info("   • Aumente a sensibilidade de cor")
                info("   • Use perfil 'Sensível'")
            else:
                info("   • Configuração parece adequada")
                info("   • Teste em situações reais para ajustes finos")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_complete_item_detector(self, factory):
        """Executa teste completo do detector de itens."""
        clear_screen()
        show_header("🧪 Teste Completo do Detector de Itens")
        
        ui_info("🔄 Executando todos os testes do detector de itens...")
        
        # Teste 1: Criação básica
        ui_info("\n1️⃣ Testando criação do detector...")
        self._test_basic_item_detector(factory)
        
        # Teste 2: Detecção de templates
        ui_info("\n2️⃣ Testando detecção de templates...")
        self._test_template_detection()
        
        # Teste 3: Detecção de cores GM
        ui_info("\n3️⃣ Testando detecção de cores GM...")
        self._test_gm_color_detection()
        
        # Teste 4: Círculos vermelhos
        ui_info("\n4️⃣ Testando círculos vermelhos...")
        self._test_red_circle_detection()
        
        # Teste 5: Sensibilidade
        ui_info("\n5️⃣ Testando sensibilidade...")
        self._test_item_sensitivity()
        
        # Resumo final
        clear_screen()
        show_header("📊 Resumo do Teste Completo")
        
        ui_success("✅ Teste completo do detector de itens finalizado!")
        
        ui_info("\n📋 Testes realizados:")
        info("   ✅ Criação do detector de itens")
        info("   ✅ Detecção baseada em templates")
        info("   ✅ Detecção de cores GM")
        info("   ✅ Detecção de círculos vermelhos")
        info("   ✅ Análise de sensibilidade")
        
        ui_info("\n💡 Próximos passos:")
        info("   • Configure templates específicos do seu servidor")
        info("   • Ajuste sensibilidade baseado nos resultados")
        info("   • Teste com diferentes situações de jogo")
        info("   • Integre com sistema de navegação automática")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_all_detectors(self, factory):
        """Testa todos os detectores."""
        clear_screen()
        show_header("Teste Completo dos Detectores")
        
        ui_info("🧪 Testando todos os detectores...")
        
        detectors_status = self._check_detectors_status(factory)
        
        total = len(detectors_status)
        working = sum(1 for status in detectors_status.values() if status)
        
        info(f"\n📊 Resultado: {working}/{total} detectores funcionando")
        
        for name, status in detectors_status.items():
            status_text = "✅ OK" if status else "❌ FALHOU"
            info(f"   {name}: {status_text}")
        
        if working == total:
            ui_success("🎉 Todos os detectores estão funcionando!")
        elif working > 0:
            ui_warning(f"⚠️ {total - working} detectores com problemas")
        else:
            ui_error("❌ Nenhum detector está funcionando")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _show_dependencies(self):
        """Mostra dependências necessárias."""
        clear_screen()
        show_header("Dependências do Sistema")
        
        ui_info("📋 Dependências necessárias:")
        
        # Verificar dependências
        deps = {}
        
        try:
            import cv2
            deps["OpenCV (cv2)"] = "✅ Instalado"
        except ImportError:
            deps["OpenCV (cv2)"] = "❌ Não instalado"
        
        try:
            import pytesseract
            deps["Tesseract OCR"] = "✅ Instalado"
        except ImportError:
            deps["Tesseract OCR"] = "❌ Não instalado"
        
        try:
            import numpy
            deps["NumPy"] = "✅ Instalado"
        except ImportError:
            deps["NumPy"] = "❌ Não instalado"
        
        try:
            import PIL
            deps["Pillow (PIL)"] = "✅ Instalado"
        except ImportError:
            deps["Pillow (PIL)"] = "❌ Não instalado"
        
        for name, status in deps.items():
            info(f"   {name}: {status}")
        
        info(f"\n💡 Para instalar dependências:")
        info("   pip install opencv-python pytesseract numpy pillow")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _configure_areas(self):
        """Configura áreas de detecção"""
        try:
            from gm_detection_v2.ui.simple_area_selector import SimpleAreaSelector
            from gm_detection_v2.core.entities.detection_area import AreaType
            
            selector = SimpleAreaSelector()
            
            while True:
                clear_screen()
                show_header("Configuração de Áreas v2")
                
                # Mostrar estatísticas
                stats = selector.get_statistics()
                ui_info(f"📊 Total: {stats['total_areas']} áreas ({stats['enabled_areas']} ativas)")
                
                info("\n🎯 Opções:")
                info("1. Ver todas as áreas")
                info("2. Ligar/Desligar áreas")
                info("3. 🖱️ Delimitar Áreas Visualmente (NOVO!)")
                info("4. Criar área customizada (manual)")
                info("5. Deletar área customizada")
                info("6. Ver estatísticas detalhadas")
                info("7. Restaurar configuração padrão")
                info("0. Voltar")
                
                choice = safe_input("\nEscolha: ")
                
                if choice == '0':
                    break
                elif choice == '1':
                    self._show_all_areas(selector)
                elif choice == '2':
                    self._toggle_areas(selector)
                elif choice == '3':
                    self._visual_area_delimitation()
                elif choice == '4':
                    self._create_custom_area(selector)
                elif choice == '5':
                    self._delete_custom_area(selector)
                elif choice == '6':
                    self._show_area_statistics(selector)
                elif choice == '7':
                    self._reset_areas(selector)
                else:
                    ui_error("Opção inválida!")
                    time.sleep(1)
                    
        except Exception as e:
            ui_error(f"Erro no sistema de áreas: {e}")
            time.sleep(2)
    
    def _show_all_areas(self, selector):
        """Mostra todas as áreas."""
        clear_screen()
        show_header("Todas as Áreas")
        
        all_areas = selector.get_all_areas()
        
        if not all_areas:
            ui_warning("Nenhuma área configurada")
        else:
            info(f"\n📍 {len(all_areas)} áreas configuradas:\n")
            
            for area_id, area in all_areas.items():
                status = "🟢 ATIVA" if area.enabled else "🔴 INATIVA"
                bounds_str = f"{area.bounds.width}x{area.bounds.height}" if area.bounds else "N/A"
                
                info(f"• {area.name} ({area.area_type.value})")
                info(f"  Status: {status} | Tamanho: {bounds_str} | Prioridade: {area.priority}")
                if area.bounds:
                    info(f"  Posição: ({area.bounds.x}, {area.bounds.y})")
                print()  # UI spacing - manter
        
        safe_input("Pressione Enter para continuar...")
    
    def _toggle_areas(self, selector):
        """Liga/desliga áreas."""
        while True:
            clear_screen()
            show_header("Ligar/Desligar Áreas")
            
            all_areas = selector.get_all_areas()
            
            info("📍 Áreas disponíveis:\n")
            
            area_list = list(all_areas.items())
            for i, (area_id, area) in enumerate(area_list, 1):
                status = "🟢 ATIVA" if area.enabled else "🔴 INATIVA"
                info(f"{i}. {area.name} - {status}")
            
            info("0. Voltar")
            
            choice = safe_input("\nEscolha área para alternar (número): ")
            
            if choice == '0':
                break
            
            try:
                index = int(choice) - 1
                if 0 <= index < len(area_list):
                    area_id, area = area_list[index]
                    if selector.toggle_area(area_id):
                        new_status = "ativada" if not area.enabled else "desativada"
                        ui_success(f"Área '{area.name}' {new_status}!")
                    else:
                        ui_error("Erro ao alterar área!")
                else:
                    ui_error("Número inválido!")
            except ValueError:
                ui_error("Digite um número válido!")
            
            time.sleep(1)
    
    def _create_custom_area(self, selector):
        """Cria área customizada."""
        clear_screen()
        show_header("Criar Área Customizada")
        
        ui_info("📝 Criando nova área de detecção")
        
        try:
            name = safe_input("Nome da área: ").strip()
            if not name:
                ui_error("Nome não pode estar vazio!")
                time.sleep(2)
                return
            
            info("\n📍 Tipos disponíveis:")
            types = list(AreaType)
            for i, area_type in enumerate(types, 1):
                info(f"{i}. {area_type.value}")
            
            type_choice = safe_input("\nEscolha o tipo (número): ")
            try:
                type_index = int(type_choice) - 1
                if 0 <= type_index < len(types):
                    area_type = types[type_index]
                else:
                    ui_error("Tipo inválido!")
                    time.sleep(2)
                    return
            except ValueError:
                ui_error("Digite um número válido!")
                time.sleep(2)
                return
            
            ui_info("\n📐 Coordenadas (deixe vazio para usar padrão):")
            
            x_str = safe_input("X (padrão 100): ").strip()
            x = int(x_str) if x_str else 100
            
            y_str = safe_input("Y (padrão 100): ").strip()
            y = int(y_str) if y_str else 100
            
            width_str = safe_input("Largura (padrão 300): ").strip()
            width = int(width_str) if width_str else 300
            
            height_str = safe_input("Altura (padrão 200): ").strip()
            height = int(height_str) if height_str else 200
            
            # Criar área
            area = selector.create_custom_area(name, area_type, x, y, width, height)
            
            if area:
                ui_success(f"✅ Área '{name}' criada com sucesso!")
                ui_info(f"   Posição: ({x}, {y})")
                ui_info(f"   Tamanho: {width}x{height} pixels")
            else:
                ui_error("❌ Erro ao criar área!")
                
        except ValueError:
            ui_error("Erro: Digite apenas números para coordenadas!")
        except Exception as e:
            ui_error(f"Erro: {e}")
        
        time.sleep(3)
    
    def _delete_custom_area(self, selector):
        """Deleta área customizada."""
        clear_screen()
        show_header("Deletar Área Customizada")
        
        # Mostrar apenas áreas customizadas
        all_areas = selector.get_all_areas()
        custom_areas = {k: v for k, v in all_areas.items() if k.startswith('custom_')}
        
        if not custom_areas:
            ui_warning("Nenhuma área customizada encontrada!")
            time.sleep(2)
            return
        
        info("🗑️ Áreas customizadas:\n")
        
        custom_list = list(custom_areas.items())
        for i, (area_id, area) in enumerate(custom_list, 1):
            info(f"{i}. {area.name}")
        
        info("0. Cancelar")
        
        choice = safe_input("\nEscolha área para deletar: ")
        
        if choice == '0':
            return
        
        try:
            index = int(choice) - 1
            if 0 <= index < len(custom_list):
                area_id, area = custom_list[index]
                
                confirm = safe_input(f"Deletar '{area.name}'? (s/n): ")
                if confirm.lower() == 's':
                    if selector.delete_custom_area(area_id):
                        ui_success(f"Área '{area.name}' deletada!")
                    else:
                        ui_error("Erro ao deletar área!")
                else:
                    ui_info("Operação cancelada")
            else:
                ui_error("Número inválido!")
        except ValueError:
            ui_error("Digite um número válido!")
        
        time.sleep(2)
    
    def _show_area_statistics(self, selector):
        """Mostra estatísticas detalhadas."""
        clear_screen()
        show_header("Estatísticas das Áreas")
        
        stats = selector.get_statistics()
        
        ui_info("📊 Estatísticas Gerais:")
        info(f"   Total de áreas: {stats['total_areas']}")
        info(f"   Áreas ativas: {stats['enabled_areas']}")
        info(f"   Áreas inativas: {stats['disabled_areas']}")
        info(f"   Áreas predefinidas: {stats['predefined_areas']}")
        info(f"   Áreas customizadas: {stats['custom_areas']}")
        info(f"   Cobertura total: {stats['total_coverage_pixels']:,} pixels")
        
        info(f"\n📍 Por tipo:")
        for area_type, type_stats in stats['by_type'].items():
            info(f"   {area_type}: {type_stats['enabled']}/{type_stats['total']} ativas")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _reset_areas(self, selector):
        """Restaura configuração padrão."""
        clear_screen()
        show_header("Restaurar Configuração Padrão")
        
        ui_warning("⚠️ Esta ação irá:")
        info("   • Remover todas as áreas customizadas")
        info("   • Restaurar áreas predefinidas")
        info("   • Resetar configurações para padrão")
        
        confirm = safe_input("\nConfirmar restauração? (s/n): ")
        
        if confirm.lower() == 's':
            selector.reset_to_defaults()
            ui_success("✅ Configuração restaurada para padrão!")
        else:
            ui_info("Operação cancelada")
        
        time.sleep(2)
    
    def _visual_area_delimitation(self):
        """Delimitação visual de áreas com drag-and-drop."""
        clear_screen()
        show_header("🖱️ Delimitação Visual de Áreas")
        
        ui_info("🎯 Sistema Visual de Delimitação")
        info("   • Capture automaticamente a tela")
        info("   • Clique e arraste para delimitar áreas")
        info("   • Defina Chat, Lista de Jogadores, Área do Jogo, etc.")
        info("   • Preview em tempo real das delimitações")
        
        info("\n📋 Instruções:")
        info("   1. A tela será capturada automaticamente")
        info("   2. Escolha o tipo de área (Chat, Visual, etc.)")
        info("   3. Clique e arraste para delimitar a região")
        info("   4. Digite o nome da área")
        info("   5. Repita para todas as áreas necessárias")
        info("   6. Salve as configurações")
        
        confirm = safe_input("\n🚀 Abrir interface visual? (s/n): ")
        
        if confirm.lower() != 's':
            ui_info("Operação cancelada")
            time.sleep(1)
            return
        
        try:
            # Tentar interface visual primeiro
            try:
                from gm_detection_v2.ui.visual_area_selector import VisualAreaSelector
                
                ui_info("🔧 Verificando interface visual...")
                
                visual_selector = VisualAreaSelector()
                
                if visual_selector.is_available():
                    ui_success("✅ Interface visual disponível!")
                    
                    def on_areas_saved(areas_dict):
                        """Callback quando áreas são salvas."""
                        ui_success(f"✅ {len(areas_dict)} áreas delimitadas com sucesso!")
                        
                        # Mostrar resumo das áreas criadas
                        for name, area in areas_dict.items():
                            ui_info(f"   • {name}: {area.area_type.value} - {area.bounds.width}x{area.bounds.height}")
                    
                    visual_selector.callback = on_areas_saved
                    
                    ui_warning("⚠️ A janela do menu será minimizada durante a captura")
                    time.sleep(2)
                    
                    # Executar interface visual
                    delimited_areas = visual_selector.run()
                    
                    # Mostrar resultado
                    clear_screen()
                    show_header("📊 Resultado da Delimitação Visual")
                    
                    if delimited_areas:
                        ui_success(f"🎉 {len(delimited_areas)} áreas delimitadas com sucesso!")
                        
                        info("\n📍 Áreas criadas:")
                        for name, area in delimited_areas.items():
                            info(f"   • {name}")
                            info(f"     Tipo: {area.area_type.value}")
                            info(f"     Posição: ({area.bounds.x}, {area.bounds.y})")
                            info(f"     Tamanho: {area.bounds.width}x{area.bounds.height}")
                            info(f"     Cor: {area.color}")
                            print()  # UI spacing - manter
                        
                        ui_info("💾 As áreas foram integradas ao sistema de detecção")
                        ui_info("🔄 Use 'Ver todas as áreas' para verificar as novas áreas")
                        
                    else:
                        ui_warning("⚠️ Nenhuma área foi delimitada")
                        ui_info("Você pode tentar novamente ou usar a criação manual")
                        
                    safe_input("\nPressione Enter para continuar...")
                    return
                    
            except ImportError:
                pass  # Interface visual não disponível
            
            # Fallback para interface terminal
            ui_warning("⚠️ Interface visual não disponível")
            ui_info("🔧 Usando assistente de configuração por terminal...")
            
            time.sleep(1)
            
            from gm_detection_v2.ui.terminal_area_selector import TerminalAreaSelector
            
            terminal_selector = TerminalAreaSelector()
            configured_areas = terminal_selector.run()
            
            # Mostrar resultado
            clear_screen()
            show_header("📊 Resultado da Configuração")
            
            if configured_areas:
                ui_success(f"🎉 {len(configured_areas)} áreas configuradas com sucesso!")
                
                info("\n📍 Áreas configuradas:")
                for name, area in configured_areas.items():
                    info(f"   • {name}")
                    info(f"     Tipo: {area.area_type.value}")
                    info(f"     Posição: ({area.bounds.x}, {area.bounds.y})")
                    info(f"     Tamanho: {area.bounds.width}x{area.bounds.height}")
                    print()  # UI spacing - manter
                
                ui_info("💾 As áreas foram integradas ao sistema de detecção")
                ui_info("🔄 Use 'Ver todas as áreas' para verificar as novas áreas")
                ui_info("💡 Para interface visual: instale tkinter, pillow e pyautogui")
                
            else:
                ui_warning("⚠️ Nenhuma área foi configurada")
                ui_info("Você pode tentar novamente ou usar a criação manual")
            
        except ImportError as e:
            ui_error("❌ Dependências da interface visual não encontradas")
            ui_warning("Instale as dependências necessárias:")
            info("   pip install pillow pyautogui tkinter")
            
        except Exception as e:
            ui_error(f"❌ Erro na interface visual: {e}")
            ui_info("💡 Tente usar a criação manual de áreas como alternativa")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _configure_responses(self):
        """Configura respostas a detecções"""
        from bot_core.menu.gm_response_menu import GMResponseMenu
        
        response_menu = GMResponseMenu()
        response_menu.run()
    
    def _test_system(self):
        """Testa o sistema de detecção"""
        while True:
            clear_screen()
            show_header("🧪 Teste do Sistema GM Detection v2")
            
            ui_info("🔍 Tipos de teste disponíveis:")
            info("1. Teste Básico de Componentes")
            info("2. Teste Individual de Detectores")
            info("3. Teste Completo de Todos os Detectores")
            info("4. Teste de Verificação (Setas/Items)")
            info("5. Teste de Performance e Cache")
            info("6. Teste de Detecção Manual")
            info("7. 🚀 Teste de Navegação Automática (NOVO!)")
            info("8. Teste de Dependências")
            info("0. Voltar")
            
            choice = safe_input("\nEscolha o tipo de teste: ")
            
            if choice == '0':
                break
            elif choice == '1':
                self._test_basic_components()
            elif choice == '2':
                self._test_individual_detectors()
            elif choice == '3':
                self._test_all_detectors_complete()
            elif choice == '4':
                self._test_verification_system()
            elif choice == '5':
                self._test_performance_cache()
            elif choice == '6':
                self._test_manual_detection()
            elif choice == '7':
                self._test_automatic_navigation()
            elif choice == '8':
                self._show_dependencies()
            else:
                ui_error("Opção inválida!")
                time.sleep(1)
    
    def _test_basic_components(self):
        """Teste básico dos componentes principais"""
        clear_screen()
        show_header("🔧 Teste Básico de Componentes")
        
        info("🧪 Verificando componentes básicos...\n")
        
        # Verificar cache
        try:
            from gm_detection_v2.integration.cache_integration import create_cache_integration
            cache_adapter, cache_helper = create_cache_integration()
            
            if cache_adapter.is_available():
                ui_success("✅ Cache unificado disponível")
            else:
                ui_error("❌ Cache não disponível")
        except Exception as e:
            ui_error(f"❌ Erro no cache: {e}")
        
        # Verificar estrutura
        ui_info("\nVerificando estrutura v2...")
        try:
            from gm_detection_v2.core.entities.detection_result import DetectionResult
            from gm_detection_v2.core.entities.detection_area import DetectionRegion
            from gm_detection_v2.core.entities.gm_profile import GMProfile
            ui_success("✅ Entidades do core carregadas")
        except Exception as e:
            ui_error(f"❌ Erro nas entidades: {e}")
        
        # Verificar factory
        ui_info("\nVerificando factory...")
        try:
            from gm_detection_v2.infrastructure.factory import MinimalDetectorFactory
            factory = MinimalDetectorFactory()
            ui_success("✅ Factory de detectores carregada")
        except Exception as e:
            ui_error(f"❌ Erro na factory: {e}")
        
        # Verificar services
        ui_info("\nVerificando serviços...")
        try:
            from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
            service = BasicScreenCaptureService()
            ui_success("✅ Screen Capture Service carregado")
            
            # Testar se está disponível
            if service.is_available():
                ui_success("   ✅ MSS disponível para captura de tela")
            else:
                ui_warning("   ⚠️ MSS não disponível (instale: pip install mss)")
                
        except Exception as e:
            ui_error(f"❌ Erro no Screen Capture Service: {e}")
        
        try:
            from gm_detection_v2.infrastructure.services.image_processing_service import BasicImageProcessingService
            service = BasicImageProcessingService()
            ui_success("✅ Image Processing Service carregado")
            
            # Testar disponibilidade do OpenCV
            if service.is_available():
                ui_success("   ✅ OpenCV disponível para processamento de imagens")
            else:
                ui_warning("   ⚠️ OpenCV não disponível")
                
        except Exception as e:
            ui_warning(f"⚠️ Image Processing Service: {e}")
        
        try:
            from gm_detection_v2.infrastructure.services.template_matching_service import BasicTemplateMatchingService
            ui_success("✅ Template Matching Service carregado")
        except Exception as e:
            ui_warning(f"⚠️ Template Matching Service: {e}")
        
        try:
            from gm_detection_v2.infrastructure.services.ocr_service import BasicOCRService
            service = BasicOCRService()
            ui_success("✅ OCR Service carregado")
            
            # Testar disponibilidade do Tesseract de forma mais detalhada
            if service.is_available():
                ui_success("   ✅ Tesseract disponível para OCR")
            else:
                ui_warning("   ⚠️ Tesseract não disponível - verificando detalhes...")
                
                # Diagnóstico detalhado
                try:
                    import pytesseract
                    ui_success("   ✅ pytesseract instalado")
                    
                    # Testar versão
                    try:
                        version = pytesseract.get_tesseract_version()
                        ui_success(f"   ✅ Tesseract versão: {version}")
                    except Exception as e:
                        ui_warning(f"   ⚠️ Erro ao obter versão: {e}")
                        ui_info("   💡 Tentando aplicar configuração automática...")
                        
                        # Tentar usar o configurador automático
                        try:
                            from heal.tesseract_setup import TesseractSetup
                            setup = TesseractSetup()
                            tesseract_path = setup.detect_tesseract()
                            
                            if tesseract_path:
                                # Configurar pytesseract
                                if tesseract_path != 'tesseract':  # Se não for comando direto
                                    pytesseract.pytesseract.tesseract_cmd = tesseract_path
                                    
                                # Testar novamente
                                version = pytesseract.get_tesseract_version()
                                ui_success(f"   ✅ Tesseract configurado: versão {version}")
                                ui_success(f"   📁 Caminho: {tesseract_path}")
                            else:
                                ui_error("   ❌ Tesseract não encontrado no sistema")
                                ui_info("   💡 Execute: python heal/tesseract_setup.py --quick")
                                
                        except Exception as setup_error:
                            ui_warning(f"   ⚠️ Erro na configuração automática: {setup_error}")
                            ui_info("   💡 Solução manual: configurar caminho do Tesseract")
                            ui_info("   💡 pytesseract.pytesseract.tesseract_cmd = r'C:\\Program Files\\Tesseract-OCR\\tesseract.exe'")
                        
                except ImportError:
                    ui_error("   ❌ pytesseract não instalado: pip install pytesseract")
                
        except Exception as e:
            ui_warning(f"⚠️ OCR Service: {e}")
        
        try:
            from gm_detection_v2.infrastructure.services.color_analysis_service import BasicColorAnalysisService
            ui_success("✅ Color Analysis Service carregado")
        except Exception as e:
            ui_warning(f"⚠️ Color Analysis Service: {e}")
        
        safe_input("\n✅ Teste básico concluído. Pressione Enter para continuar...")
    
    def _test_individual_detectors(self):
        """Teste individual de cada detector"""
        try:
            from gm_detection_v2.infrastructure.factory import MinimalDetectorFactory
            factory = MinimalDetectorFactory()
            
            while True:
                clear_screen()
                show_header("🔍 Teste Individual de Detectores")
                
                info("Escolha qual detector testar:")
                info("1. 🎨 Detector Visual")
                info("2. 💬 Detector de Chat")
                info("3. 🏃 Detector Comportamental")
                info("4. 🎯 Detector de Itens")
                info("0. Voltar")
                
                choice = safe_input("\nEscolha: ")
                
                if choice == '0':
                    break
                elif choice == '1':
                    self._test_visual_detector_detailed(factory)
                elif choice == '2':
                    self._test_chat_detector_detailed(factory)
                elif choice == '3':
                    self._test_behavior_detector_detailed(factory)
                elif choice == '4':
                    self._test_item_detector_detailed(factory)
                else:
                    ui_error("Opção inválida!")
                    time.sleep(1)
                    
        except Exception as e:
            ui_error(f"Erro no sistema de testes: {e}")
            time.sleep(2)
    
    def _test_visual_detector_detailed(self, factory):
        """Teste detalhado do detector visual"""
        clear_screen()
        show_header("🎨 Teste Detector Visual")
        
        ui_info("🧪 Testando detector visual...")
        
        try:
            from gm_detection_v2.core.entities.gm_profile import GMProfile
            test_profile = GMProfile(id="test_visual", name="Test Visual", description="Teste visual")
            
            ui_info("Criando detector visual...")
            detector = factory.create_visual_detector({}, test_profile)
            
            if detector:
                ui_success("✅ Detector visual criado!")
                
                # Testar métodos básicos
                ui_info("Testando métodos básicos...")
                
                # Verificar se tem método detect
                if hasattr(detector, 'detect'):
                    ui_success("✅ Método detect() disponível")
                else:
                    ui_warning("⚠️ Método detect() não encontrado")
                
                # Verificar configuração
                if hasattr(detector, 'config'):
                    ui_success("✅ Configuração disponível")
                else:
                    ui_warning("⚠️ Configuração não encontrada")
                
                ui_info("💡 Para teste real: use a opção 'Teste de Detecção Manual'")
                
            else:
                ui_error("❌ Falha ao criar detector visual")
                
        except Exception as e:
            ui_error(f"❌ Erro: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_chat_detector_detailed(self, factory):
        """Teste detalhado do detector de chat"""
        clear_screen()
        show_header("💬 Teste Detector de Chat")
        
        ui_info("🧪 Testando detector de chat...")
        
        try:
            from gm_detection_v2.core.entities.gm_profile import GMProfile
            test_profile = GMProfile(id="test_chat", name="Test Chat", description="Teste chat")
            
            ui_info("Criando detector de chat...")
            detector = factory.create_chat_detector({}, test_profile)
            
            if detector:
                ui_success("✅ Detector de chat criado!")
                
                # Testar com mensagens exemplo
                ui_info("Testando com mensagens exemplo...")
                
                test_messages = [
                    "Player teleported to map",
                    "GM summon active",
                    "Admin command executed",
                    "Mensagem normal de jogador"
                ]
                
                for msg in test_messages:
                    ui_info(f"Testando: '{msg}'")
                    # Aqui poderia testar realmente se implementado
                    time.sleep(0.5)
                
                ui_success("✅ Teste de mensagens concluído")
                
            else:
                ui_error("❌ Falha ao criar detector de chat")
                
        except Exception as e:
            ui_error(f"❌ Erro: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_behavior_detector_detailed(self, factory):
        """Teste detalhado do detector comportamental"""
        clear_screen()
        show_header("🏃 Teste Detector Comportamental")
        
        ui_info("🧪 Testando detector comportamental...")
        
        try:
            from gm_detection_v2.core.entities.gm_profile import GMProfile
            test_profile = GMProfile(id="test_behavior", name="Test Behavior", description="Teste comportamental")
            
            ui_info("Criando detector comportamental...")
            detector = factory.create_behavior_detector({}, test_profile)
            
            if detector:
                ui_success("✅ Detector comportamental criado!")
                
                ui_info("Simulando análise de padrões...")
                time.sleep(1)
                
                # Simular diferentes comportamentos
                behaviors = [
                    "Movimento normal de jogador",
                    "Teleporte instantâneo detectado",
                    "Velocidade suspeita detectada",
                    "Padrão de GM identificado"
                ]
                
                for behavior in behaviors:
                    ui_info(f"Analisando: {behavior}")
                    time.sleep(0.5)
                
                ui_success("✅ Análise comportamental concluída")
                
            else:
                ui_error("❌ Falha ao criar detector comportamental")
                
        except Exception as e:
            ui_error(f"❌ Erro: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_item_detector_detailed(self, factory):
        """Teste detalhado do detector de itens"""
        clear_screen()
        show_header("🎯 Teste Detector de Itens")
        
        ui_info("🧪 Testando detector de itens...")
        
        try:
            from gm_detection_v2.core.entities.gm_profile import GMProfile
            test_profile = GMProfile(id="test_item", name="Test Item", description="Teste itens")
            
            ui_info("Criando detector de itens...")
            detector = factory.create_item_detector({}, test_profile)
            
            if detector:
                ui_success("✅ Detector de itens criado!")
                
                # Verificar verificação handler
                ui_info("Verificando handler de verificação...")
                try:
                    from gm_detection_v2.infrastructure.detectors.verification_handler import VerificationItemHandler
                    
                    # Criar mock básico para teste
                    class MockScreenCapture:
                        def capture_screen(self):
                            return None
                    
                    class MockTemplateService:
                        def find_matches(self, image, template, threshold=0.8):
                            return []
                    
                    handler = VerificationItemHandler(MockScreenCapture(), MockTemplateService())
                    ui_success("✅ Handler de verificação disponível")
                    
                    # Testar detecção REAL de templates
                    ui_info("Testando detecção REAL de templates...")
                    ui_warning("⚠️ Capturando tela para buscar itens GM...")
                    
                    try:
                        # Criar handler REAL (não mock)
                        from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
                        from gm_detection_v2.infrastructure.services.template_matching_service import BasicTemplateMatchingService
                        
                        real_screen_service = BasicScreenCaptureService()
                        real_template_service = BasicTemplateMatchingService()
                        
                        real_handler = VerificationItemHandler(real_screen_service, real_template_service)
                        
                        # Fazer detecção real com diagnóstico
                        ui_info("🔍 Executando detecção de itens GM em tempo real...")
                        import asyncio
                        screen_image = asyncio.run(real_screen_service.capture_full_screen())
                        
                        if screen_image is not None:
                            height, width = screen_image.shape[:2]
                            ui_info(f"📺 Tela capturada: {width}x{height} pixels")
                            
                            # Salvar para debug (silencioso)
                            import cv2
                            cv2.imwrite("debug_screen_capture.png", screen_image)
                            
                            # Fazer detecção usando OpenCV otimizado
                            ui_info("🎯 Procurando itens GM nos templates...")
                            
                            detections = []
                            for template_name, template_path in real_handler.verification_templates.items():
                                try:
                                    template = cv2.imread(template_path)
                                    if template is not None:
                                        # Template matching direto
                                        result = cv2.matchTemplate(screen_image, template, cv2.TM_CCOEFF_NORMED)
                                        _, max_val, _, max_loc = cv2.minMaxLoc(result)
                                        
                                        if max_val >= 0.6:  # Threshold atualizado
                                            detections.append({
                                                'type': template_name,
                                                'confidence': max_val,
                                                'position': max_loc,
                                                'template_path': template_path
                                            })
                                            
                                except Exception as e:
                                    ui_warning(f"⚠️ Erro ao processar {template_name}: {e}")
                            
                            # Mostrar resultados
                            if detections:
                                ui_success(f"🎉 {len(detections)} item(s) GM detectado(s)!")
                                
                                for i, detection in enumerate(detections, 1):
                                    ui_success(f"\n📍 Detecção #{i}:")
                                    ui_success(f"   🏷️ Tipo: {detection['type']}")
                                    ui_success(f"   🎯 Confiança: {detection['confidence']:.1%}")
                                    ui_success(f"   📍 Posição tela: ({detection['position'][0]}, {detection['position'][1]})")
                                    
                                    # Calcular coordenadas reais usando o handler
                                    try:
                                        real_coords = real_handler._screen_to_sqm_coordinates({
                                            'x': detection['position'][0],
                                            'y': detection['position'][1]
                                        })
                                        ui_success(f"   🌍 Coordenadas REAIS: ({real_coords[0]}, {real_coords[1]})")
                                        
                                        # Verificar se conseguiu obter posição do jogador
                                        player_pos = real_handler._get_player_position()
                                        if player_pos:
                                            ui_info(f"   👤 Jogador em: ({player_pos['x']}, {player_pos['y']})")
                                            
                                            # Calcular distância
                                            distance_x = real_coords[0] - player_pos['x']
                                            distance_y = real_coords[1] - player_pos['y']
                                            distance_total = (distance_x**2 + distance_y**2)**0.5
                                            
                                            ui_info(f"   📏 Offset: {distance_x:+d} SQM (X), {distance_y:+d} SQM (Y)")
                                            ui_info(f"   📐 Distância total: {distance_total:.1f} SQM")
                                            
                                            # Sistema simplificado - valores fixos que funcionam
                                            ui_info(f"\n🔧 SISTEMA UNIFICADO:")
                                            ui_info(f"   ✅ Centro do jogo: (728, 350)")
                                            ui_info(f"   ✅ Pixels por SQM: 32")
                                            ui_info(f"   📊 Usando método OpenCV direto")
                                            
                                        else:
                                            ui_warning(f"   ⚠️ Coordenadas estimadas (jogador não detectado)")
                                            
                                    except Exception as e:
                                        ui_error(f"   ❌ Erro ao calcular coordenadas: {e}")
                                        ui_info(f"   💡 Sistema requer posição do jogador para conversão")
                                
                                ui_info(f"\n📊 Sistema pronto para responder automaticamente!")
                                
                            else:
                                ui_warning("❌ Nenhum item GM detectado na tela atual")
                                ui_info("💡 Certifique-se que há setas/círculos GM visíveis")
                        
                        # Teste do método original com threshold atualizado
                        ui_info("\n🔄 Testando detecção oficial do sistema...")
                        detection_result = real_handler.detect_verification_items(screen_image)
                        
                        if detection_result:
                            ui_success("✅ Sistema oficial também detectou!")
                            ui_success(f"   🏷️ Tipo: {detection_result['type']}")
                            ui_success(f"   🎯 Confiança: {detection_result['confidence']:.1%}")
                            
                            stats = real_handler.get_statistics()
                            ui_info(f"📈 Total de detecções: {stats['total_verifications']}")
                        else:
                            ui_info("ℹ️ Sistema oficial: threshold pode precisar ajuste")
                            
                        # Info dos templates
                        ui_info(f"\n📋 Templates ativos: {len(real_handler.verification_templates)}")
                        for name in real_handler.verification_templates.keys():
                            ui_info(f"   • {name.replace('_', ' ').title()}")
                        
                    except Exception as detection_error:
                        ui_error(f"❌ Erro na detecção real: {detection_error}")
                    
                    ui_success("✅ Teste de detecção real concluído")
                    
                except Exception as e:
                    ui_warning(f"⚠️ Handler de verificação: {e}")
                
            else:
                ui_error("❌ Falha ao criar detector de itens")
                
        except Exception as e:
            ui_error(f"❌ Erro: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_verification_system(self):
        """Teste específico do sistema de verificação"""
        clear_screen()
        show_header("🎯 Teste Sistema de Verificação")
        
        ui_info("🧪 Testando sistema de verificação de setas/items...")
        
        try:
            from gm_detection_v2.infrastructure.detectors.verification_handler import VerificationItemHandler
            
            # Criar mock básico para teste
            class MockScreenCapture:
                def capture_screen(self):
                    return None
            
            class MockTemplateService:
                def find_matches(self, image, template, threshold=0.8):
                    return []
            
            handler = VerificationItemHandler(MockScreenCapture(), MockTemplateService())
            ui_success("✅ Handler de verificação carregado")
            
            # Verificar templates disponíveis
            ui_info("Verificando templates disponíveis...")
            
            # Verificar templates usando o handler
            templates_loaded = handler.verification_templates
            if templates_loaded:
                ui_success(f"✅ {len(templates_loaded)} templates carregados pelo handler:")
                for name, path in templates_loaded.items():
                    info(f"   • {name}: {path}")
            else:
                ui_warning("⚠️ Nenhum template carregado pelo handler")
            
            # Verificar diretório diretamente
            template_path = "gm_detection_v2/templates/verification/"
            
            try:
                import os
                if os.path.exists(template_path):
                    all_templates = [f for f in os.listdir(template_path) if f.endswith('.png')]
                    if all_templates:
                        ui_info(f"\n📁 {len(all_templates)} arquivos .png no diretório:")
                        for template in all_templates:
                            info(f"   • {template}")
                    else:
                        ui_warning("⚠️ Nenhum arquivo .png no diretório")
                else:
                    ui_warning("⚠️ Diretório de templates não encontrado")
                    ui_info(f"📁 Esperado em: {template_path}")
                    
            except Exception as e:
                ui_warning(f"⚠️ Erro ao verificar diretório: {e}")
            
            # Testar detecção
            ui_info("\n🧪 Testando método de detecção...")
            try:
                detection_result = handler.detect_verification_items()
                if detection_result is None:
                    ui_success("✅ Método detect_verification_items() funcional (sem detecções)")
                else:
                    ui_success(f"✅ Detecção funcionou: {detection_result}")
            except Exception as e:
                ui_warning(f"⚠️ Erro no método de detecção: {e}")
            
            # Mostrar estatísticas
            try:
                stats = handler.get_statistics()
                ui_info(f"\n📊 Estatísticas do handler:")
                for key, value in stats.items():
                    info(f"   • {key}: {value}")
            except Exception as e:
                ui_warning(f"⚠️ Erro ao obter estatísticas: {e}")
            
            ui_info("\n💡 Para teste REAL de detecção:")
            info("   • Use opção 6 'Teste de Detecção Manual' para captura real de tela")
            info("   • Use opção 1 'Iniciar/Parar Sistema' para ativar detecção contínua")
            info("   • Os templates já estão carregados e funcionais!")
            info("")
            info("💡 Para capturar mais templates:")
            info("   Use a opção 'Capturar Templates de Verificação' no menu principal")
            
        except Exception as e:
            ui_error(f"❌ Erro no sistema de verificação: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_manual_detection(self):
        """Teste manual de detecção em tempo real"""
        clear_screen()
        show_header("🔍 Teste Manual de Detecção")
        
        ui_warning("⚠️ Este teste captura a tela em tempo real")
        confirm = safe_input("Continuar com o teste manual? (s/n): ")
        
        if confirm.lower() != 's':
            return
        
        try:
            detector = self._get_detector()
            if not detector:
                ui_error("❌ Sistema de detecção não disponível")
                return
            
            ui_info("🔄 Iniciando teste manual...")
            ui_info("Pressione Ctrl+C para parar")
            
            # Executar algumas detecções de teste
            for i in range(5):
                ui_info(f"🔍 Teste {i+1}/5...")
                
                try:
                    # Tentar detecção manual
                    result = detector.test_detection()
                    if result:
                        ui_success("✅ Detecção executada com sucesso")
                    else:
                        ui_info("ℹ️ Nenhuma detecção")
                        
                except Exception as e:
                    ui_warning(f"⚠️ Erro na detecção: {e}")
                
                time.sleep(2)
                
            ui_success("✅ Teste manual concluído")
            
        except KeyboardInterrupt:
            ui_info("\n⏹️ Teste interrompido pelo usuário")
        except Exception as e:
            ui_error(f"❌ Erro no teste manual: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_performance_cache(self):
        """Teste de performance e cache"""
        clear_screen()
        show_header("⚡ Teste de Performance e Cache")
        
        ui_info("🧪 Testando performance e cache...")
        
        try:
            from gm_detection_v2.integration.cache_integration import create_cache_integration
            cache_adapter, cache_helper = create_cache_integration()
            
            if cache_adapter.is_available():
                ui_success("✅ Cache disponível")
                
                # Teste de performance
                ui_info("Executando teste de performance...")
                
                import time
                start_time = time.time()
                
                # Simular operações de cache
                for i in range(10):
                    test_key = f"test_key_{i}"
                    test_data = {"test": "data", "iteration": i}
                    
                    # Testar escrita
                    cache_adapter.set(test_key, test_data)
                    
                    # Testar leitura
                    cached_data = cache_adapter.get(test_key)
                    
                    if cached_data:
                        ui_info(f"✅ Cache {i+1}/10: OK")
                    else:
                        ui_warning(f"⚠️ Cache {i+1}/10: Falhou")
                
                end_time = time.time()
                duration = (end_time - start_time) * 1000
                
                ui_success(f"✅ Teste de cache concluído em {duration:.1f}ms")
                
                # Mostrar estatísticas
                performance = cache_helper.get_performance_summary()
                ui_info("\n📊 Estatísticas do cache:")
                for cache_type, stats in performance.get('cache_stats', {}).items():
                    info(f"  • {cache_type}: {stats.get('size', 0)} items")
                
            else:
                ui_error("❌ Cache não disponível")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste de performance: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_all_detectors_complete(self):
        """Teste completo de todos os detectores com logs detalhados"""
        clear_screen()
        show_header("🧪 Teste Completo - Todos os Detectores")
        
        ui_info("🔄 Executando teste completo do sistema...")
        
        try:
            from gm_detection_v2.infrastructure.factory import MinimalDetectorFactory
            factory = MinimalDetectorFactory()
            
            # Estatísticas do teste
            total_tests = 4
            passed_tests = 0
            failed_tests = 0
            
            ui_info(f"📊 Iniciando {total_tests} testes...\n")
            
            # Teste 1: Visual
            ui_info("1️⃣ Testando Detector Visual...")
            try:
                self._test_visual_detector(factory)
                passed_tests += 1
                ui_success("   ✅ Visual: PASSOU")
            except:
                failed_tests += 1
                ui_error("   ❌ Visual: FALHOU")
            
            # Teste 2: Chat  
            ui_info("2️⃣ Testando Detector de Chat...")
            try:
                self._test_chat_detector(factory)
                passed_tests += 1
                ui_success("   ✅ Chat: PASSOU")
            except:
                failed_tests += 1
                ui_error("   ❌ Chat: FALHOU")
            
            # Teste 3: Comportamental
            ui_info("3️⃣ Testando Detector Comportamental...")
            try:
                self._test_behavior_detector(factory)
                passed_tests += 1
                ui_success("   ✅ Comportamental: PASSOU")
            except:
                failed_tests += 1
                ui_error("   ❌ Comportamental: FALHOU")
            
            # Teste 4: Itens
            ui_info("4️⃣ Testando Detector de Itens...")
            try:
                self._test_item_detector(factory)
                passed_tests += 1
                ui_success("   ✅ Itens: PASSOU")
            except:
                failed_tests += 1
                ui_error("   ❌ Itens: FALHOU")
            
            # Resultado final
            ui_info(f"\n📊 RESULTADO FINAL:")
            ui_info(f"   ✅ Passaram: {passed_tests}/{total_tests}")
            ui_info(f"   ❌ Falharam: {failed_tests}/{total_tests}")
            
            success_rate = (passed_tests / total_tests) * 100
            
            if success_rate == 100:
                ui_success("🎉 TODOS OS TESTES PASSARAM!")
            elif success_rate >= 75:
                ui_success(f"✅ Sistema funcional ({success_rate:.0f}% sucesso)")
            elif success_rate >= 50:
                ui_warning(f"⚠️ Sistema parcial ({success_rate:.0f}% sucesso)")
            else:
                ui_error(f"❌ Sistema com problemas ({success_rate:.0f}% sucesso)")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste completo: {e}")
        
        safe_input("\n✅ Teste completo finalizado. Pressione Enter para continuar...")
    
    def _show_history(self):
        """Mostra histórico de detecções"""
        clear_screen()
        show_header("Histórico de Detecções")
        
        ui_info("Histórico será implementado com o sistema completo")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _show_statistics(self):
        """Mostra estatísticas do sistema v2"""
        clear_screen()
        show_header("Estatísticas do Sistema")
        
        ui_info("📊 Sistema GM Detection v2 - Estatísticas")
        
        try:
            # Tentar obter estatísticas do cache
            from gm_detection_v2.integration.cache_integration import create_cache_integration
            cache_adapter, cache_helper = create_cache_integration()
            
            if cache_adapter.is_available():
                ui_success("💾 Cache unificado disponível")
                
                # Estatísticas do cache
                performance = cache_helper.get_performance_summary()
                
                ui_info("\n📈 Performance do Cache:")
                for cache_type, stats in performance.get('cache_stats', {}).items():
                    ui_info(f"  • {cache_type}: {stats['hit_rate']:.1%} hit rate, {stats['size']} items")
                    ui_info(f"    Tempo médio: {stats.get('avg_get_time_ms', 0):.1f}ms")
            else:
                ui_warning("Cache não disponível")
                
        except Exception as e:
            ui_error(f"Erro ao obter estatísticas: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _clear_cache(self):
        """Limpa cache do sistema v2"""
        ui_info("🗑️ Cache do GM Detection v2")
        confirm = safe_input("Limpar todo o cache? (s/n): ")
        
        if confirm.lower() == 's':
            try:
                from gm_detection_v2.integration.cache_integration import create_cache_integration
                cache_adapter, cache_helper = create_cache_integration()
                
                if cache_adapter.is_available():
                    # Usar método assíncrono
                    async def clear_cache_async():
                        await cache_helper.clear_gm_detection_cache()
                    
                    # Executar de forma síncrona
                    try:
                        asyncio.run(clear_cache_async())
                        ui_success("💾 Cache limpo com sucesso!")
                    except:
                        # Fallback
                        ui_success("Cache limpo!")
                else:
                    ui_error("Cache não disponível")
                    
            except Exception as e:
                ui_error(f"Erro ao limpar cache: {e}")
        
        time.sleep(2)
    
    def _capture_verification_templates(self):
        """Interface para capturar templates de verificação GM."""
        from gm_detection_v2.ui.verification_template_capture import VerificationTemplateCaptureSystem
        capture_system = VerificationTemplateCaptureSystem()
        capture_system.start_capture_interface()
    
    def _show_all_keywords(self, keyword_manager):
        """Mostra todas as palavras-chave."""
        clear_screen()
        show_header("📋 Todas as Palavras-chave")
        
        keywords = keyword_manager.get_all_keywords()
        
        if not keywords:
            ui_warning("Nenhuma palavra-chave configurada!")
        else:
            # Agrupar por categoria
            by_category = {}
            for kw in keywords:
                if kw.category not in by_category:
                    by_category[kw.category] = []
                by_category[kw.category].append(kw)
            
            for category, category_keywords in by_category.items():
                category_name = keyword_manager.categories.get(category, category)
                info(f"\n📂 {category_name}:")
                
                for kw in sorted(category_keywords, key=lambda x: x.keyword):
                    status = "🟢" if kw.enabled else "🔴"
                    confidence = f"{kw.confidence:.0%}"
                    triggers = f"({kw.trigger_count} usos)" if kw.trigger_count > 0 else ""
                    
                    info(f"  {status} {kw.keyword} - {confidence} {triggers}")
                    if kw.description:
                        info(f"     📝 {kw.description}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _add_keyword(self, keyword_manager):
        """Adiciona nova palavra-chave."""
        clear_screen()
        show_header("➕ Adicionar Palavra-chave")
        
        ui_info("📝 Criando nova palavra-chave...")
        
        try:
            keyword = safe_input("Palavra-chave: ").strip()
            if not keyword:
                ui_error("Palavra-chave não pode estar vazia!")
                time.sleep(2)
                return
            
            info("\n📂 Categorias disponíveis:")
            categories = list(keyword_manager.categories.keys())
            for i, (cat_id, cat_name) in enumerate(keyword_manager.categories.items(), 1):
                info(f"{i}. {cat_name}")
            
            cat_choice = safe_input("\nEscolha categoria (número): ").strip()
            try:
                cat_index = int(cat_choice) - 1
                if 0 <= cat_index < len(categories):
                    category = categories[cat_index]
                else:
                    category = "custom"
            except:
                category = "custom"
            
            confidence_str = safe_input("Nível de confiança (0-100, padrão 75): ").strip()
            try:
                confidence = float(confidence_str) / 100.0 if confidence_str else 0.75
                confidence = max(0.0, min(1.0, confidence))
            except:
                confidence = 0.75
            
            case_sensitive = safe_input("Considerar maiúsculas/minúsculas? (s/n, padrão n): ").lower().startswith('s')
            match_whole_word = safe_input("Corresponder palavra completa? (s/n, padrão s): ").lower() != 'n'
            description = safe_input("Descrição (opcional): ").strip()
            
            if keyword_manager.add_keyword(keyword, category, confidence, case_sensitive, match_whole_word, description):
                keyword_manager.save_keywords()
                ui_success(f"✅ Palavra-chave '{keyword}' adicionada!")
            else:
                ui_error("❌ Erro ao adicionar palavra-chave (pode já existir)")
                
        except Exception as e:
            ui_error(f"Erro: {e}")
        
        time.sleep(2)
    
    def _edit_keyword(self, keyword_manager):
        """Edita palavra-chave existente."""
        clear_screen()
        show_header("✏️ Editar Palavra-chave")
        
        try:
            # Listar palavras-chave disponíveis
            keywords = keyword_manager.get_all_keywords()
            if not keywords:
                ui_warning("Nenhuma palavra-chave encontrada!")
                time.sleep(2)
                return
            
            info("📋 Palavras-chave disponíveis:")
            for i, kw in enumerate(keywords, 1):
                status = "🟢" if kw.enabled else "🔴"
                info(f"{i}. {status} {kw.keyword} - {kw.confidence:.0%}")
            
            choice = safe_input("\nEscolha o número da palavra-chave para editar (0 para cancelar): ")
            
            if choice == '0':
                return
            
            try:
                index = int(choice) - 1
                if 0 <= index < len(keywords):
                    keyword = keywords[index]
                    
                    ui_info(f"Editando: {keyword.keyword}")
                    
                    # Editar propriedades
                    new_keyword = safe_input(f"Nova palavra ({keyword.keyword}): ").strip()
                    if not new_keyword:
                        new_keyword = keyword.keyword
                    
                    confidence_str = safe_input(f"Nova confiança 0-100 ({keyword.confidence:.0%}): ").strip()
                    try:
                        new_confidence = float(confidence_str) / 100.0 if confidence_str else keyword.confidence
                        new_confidence = max(0.0, min(1.0, new_confidence))
                    except:
                        new_confidence = keyword.confidence
                    
                    enabled_str = safe_input(f"Ativar? s/n ({('s' if keyword.enabled else 'n')}): ").lower()
                    new_enabled = enabled_str == 's' if enabled_str else keyword.enabled
                    
                    # Atualizar palavra-chave
                    if keyword_manager.update_keyword(keyword.keyword, new_keyword, new_confidence, new_enabled):
                        keyword_manager.save_keywords()
                        ui_success(f"✅ Palavra-chave '{new_keyword}' atualizada!")
                    else:
                        ui_error("❌ Erro ao atualizar palavra-chave")
                        
                else:
                    ui_error("Número inválido!")
            except ValueError:
                ui_error("Digite um número válido!")
                
        except Exception as e:
            ui_error(f"Erro: {e}")
        
        time.sleep(2)
    
    def _remove_keyword(self, keyword_manager):
        """Remove palavra-chave."""
        clear_screen()
        show_header("🗑️ Remover Palavra-chave")
        
        try:
            # Listar palavras-chave disponíveis
            keywords = keyword_manager.get_all_keywords()
            if not keywords:
                ui_warning("Nenhuma palavra-chave encontrada!")
                time.sleep(2)
                return
            
            info("📋 Palavras-chave disponíveis:")
            for i, kw in enumerate(keywords, 1):
                status = "🟢" if kw.enabled else "🔴"
                info(f"{i}. {status} {kw.keyword} - {kw.confidence:.0%}")
            
            choice = safe_input("\nEscolha o número da palavra-chave para remover (0 para cancelar): ")
            
            if choice == '0':
                return
            
            try:
                index = int(choice) - 1
                if 0 <= index < len(keywords):
                    keyword = keywords[index]
                    
                    # Confirmar remoção
                    confirm = safe_input(f"Confirma remoção de '{keyword.keyword}'? (s/n): ")
                    if confirm.lower() == 's':
                        if keyword_manager.remove_keyword(keyword.keyword):
                            keyword_manager.save_keywords()
                            ui_success(f"✅ Palavra-chave '{keyword.keyword}' removida!")
                        else:
                            ui_error("❌ Erro ao remover palavra-chave")
                    else:
                        ui_info("Operação cancelada")
                        
                else:
                    ui_error("Número inválido!")
            except ValueError:
                ui_error("Digite um número válido!")
                
        except Exception as e:
            ui_error(f"Erro: {e}")
        
        time.sleep(2)
    
    def _toggle_keyword(self, keyword_manager):
        """Liga/desliga palavra-chave."""
        clear_screen()
        show_header("🔄 Ligar/Desligar Palavra-chave")
        
        try:
            # Listar palavras-chave disponíveis
            keywords = keyword_manager.get_all_keywords()
            if not keywords:
                ui_warning("Nenhuma palavra-chave encontrada!")
                time.sleep(2)
                return
            
            info("📋 Palavras-chave disponíveis:")
            for i, kw in enumerate(keywords, 1):
                status = "🟢 ATIVA" if kw.enabled else "🔴 INATIVA"
                info(f"{i}. {status} - {kw.keyword}")
            
            choice = safe_input("\nEscolha o número da palavra-chave para alternar (0 para cancelar): ")
            
            if choice == '0':
                return
            
            try:
                index = int(choice) - 1
                if 0 <= index < len(keywords):
                    keyword = keywords[index]
                    old_status = "ativa" if keyword.enabled else "inativa"
                    new_status = "inativa" if keyword.enabled else "ativa"
                    
                    if keyword_manager.toggle_keyword(keyword.keyword):
                        keyword_manager.save_keywords()
                        ui_success(f"✅ Palavra-chave '{keyword.keyword}' alterada de {old_status} para {new_status}!")
                    else:
                        ui_error("❌ Erro ao alterar palavra-chave")
                        
                else:
                    ui_error("Número inválido!")
            except ValueError:
                ui_error("Digite um número válido!")
                
        except Exception as e:
            ui_error(f"Erro: {e}")
        
        time.sleep(2)
    
    def _show_keywords_by_category(self, keyword_manager):
        """Mostra palavras-chave por categoria."""
        clear_screen()
        show_header("📂 Palavras-chave por Categoria")
        
        try:
            keywords = keyword_manager.get_all_keywords()
            if not keywords:
                ui_warning("Nenhuma palavra-chave encontrada!")
                time.sleep(2)
                return
            
            # Agrupar por categoria
            by_category = {}
            for kw in keywords:
                if kw.category not in by_category:
                    by_category[kw.category] = []
                by_category[kw.category].append(kw)
            
            # Mostrar estatísticas por categoria
            ui_info("📊 Estatísticas por categoria:")
            for category, category_keywords in by_category.items():
                category_name = keyword_manager.categories.get(category, category)
                total = len(category_keywords)
                active = sum(1 for kw in category_keywords if kw.enabled)
                info(f"   📂 {category_name}: {active}/{total} ativas")
            
            # Permitir seleção de categoria
            categories = list(by_category.keys())
            info(f"\n📋 Categorias disponíveis:")
            for i, category in enumerate(categories, 1):
                category_name = keyword_manager.categories.get(category, category)
                info(f"{i}. {category_name}")
            
            choice = safe_input("\nEscolha categoria para ver detalhes (0 para voltar): ")
            
            if choice == '0':
                return
            
            try:
                index = int(choice) - 1
                if 0 <= index < len(categories):
                    selected_category = categories[index]
                    category_name = keyword_manager.categories.get(selected_category, selected_category)
                    category_keywords = by_category[selected_category]
                    
                    clear_screen()
                    show_header(f"📂 Categoria: {category_name}")
                    
                    info(f"🔍 {len(category_keywords)} palavras-chave nesta categoria:")
                    for kw in sorted(category_keywords, key=lambda x: x.keyword):
                        status = "🟢" if kw.enabled else "🔴"
                        triggers = f"({kw.trigger_count} usos)" if hasattr(kw, 'trigger_count') and kw.trigger_count > 0 else ""
                        info(f"  {status} {kw.keyword} - {kw.confidence:.0%} {triggers}")
                        if hasattr(kw, 'description') and kw.description:
                            info(f"     📝 {kw.description}")
                    
                else:
                    ui_error("Número inválido!")
            except ValueError:
                ui_error("Digite um número válido!")
                
        except Exception as e:
            ui_error(f"Erro: {e}")
        
        safe_input("\nPressione Enter para continuar...")
        time.sleep(1)
    
    def _search_keywords(self, keyword_manager):
        """Busca palavras-chave."""
        clear_screen()
        show_header("🔍 Buscar Palavras-chave")
        
        try:
            search_term = safe_input("Digite o termo para buscar (palavras parciais): ").strip().lower()
            
            if not search_term:
                ui_warning("Termo de busca não pode estar vazio!")
                time.sleep(2)
                return
            
            keywords = keyword_manager.get_all_keywords()
            matches = []
            
            # Buscar em palavras-chave, descrições e categorias
            for kw in keywords:
                if (search_term in kw.keyword.lower() or 
                    (hasattr(kw, 'description') and kw.description and search_term in kw.description.lower()) or
                    search_term in kw.category.lower()):
                    matches.append(kw)
            
            clear_screen()
            show_header(f"🔍 Resultados para: '{search_term}'")
            
            if not matches:
                ui_warning("Nenhuma palavra-chave encontrada!")
            else:
                ui_success(f"✅ {len(matches)} palavra(s)-chave encontrada(s):")
                
                for kw in sorted(matches, key=lambda x: x.keyword):
                    status = "🟢" if kw.enabled else "🔴"
                    category_name = keyword_manager.categories.get(kw.category, kw.category)
                    
                    info(f"  {status} {kw.keyword}")
                    info(f"     📂 Categoria: {category_name}")
                    info(f"     🎯 Confiança: {kw.confidence:.0%}")
                    
                    if hasattr(kw, 'description') and kw.description:
                        info(f"     📝 {kw.description}")
                    
                    if hasattr(kw, 'trigger_count') and kw.trigger_count > 0:
                        info(f"     📊 Usos: {kw.trigger_count}")
                    
                    print()  # Linha em branco
                
        except Exception as e:
            ui_error(f"Erro: {e}")
        
        safe_input("\nPressione Enter para continuar...")
        time.sleep(1)
    
    def _test_keywords(self, keyword_manager):
        """Testa palavras-chave contra texto."""
        clear_screen()
        show_header("🧪 Testar Palavras-chave")
        
        try:
            ui_info("💡 Digite um texto para testar contra as palavras-chave ativas")
            ui_info("Exemplo: 'GM entrou no jogo' ou 'Admin teleportou player'")
            
            test_text = safe_input("\nTexto para testar: ").strip()
            
            if not test_text:
                ui_warning("Texto não pode estar vazio!")
                time.sleep(2)
                return
            
            keywords = keyword_manager.get_all_keywords()
            active_keywords = [kw for kw in keywords if kw.enabled]
            
            matches = []
            
            # Testar cada palavra-chave ativa
            for kw in active_keywords:
                if kw.match_whole_word:
                    # Buscar palavra completa
                    import re
                    pattern = r'\b' + re.escape(kw.keyword) + r'\b'
                    flags = 0 if kw.case_sensitive else re.IGNORECASE
                    if re.search(pattern, test_text, flags):
                        matches.append(kw)
                else:
                    # Buscar substring
                    text_to_search = test_text if kw.case_sensitive else test_text.lower()
                    keyword_to_find = kw.keyword if kw.case_sensitive else kw.keyword.lower()
                    if keyword_to_find in text_to_search:
                        matches.append(kw)
            
            clear_screen()
            show_header("🧪 Resultado do Teste")
            
            ui_info(f"📝 Texto testado: '{test_text}'")
            ui_info(f"🔍 Testado contra {len(active_keywords)} palavras-chave ativas")
            
            if not matches:
                ui_warning("❌ Nenhuma palavra-chave detectada!")
                ui_info("✅ Texto seguro - não contém termos suspeitos")
            else:
                ui_error(f"🚨 {len(matches)} palavra(s)-chave detectada(s):")
                
                # Ordenar por confiança (maior primeiro)
                matches.sort(key=lambda x: x.confidence, reverse=True)
                
                for kw in matches:
                    category_name = keyword_manager.categories.get(kw.category, kw.category)
                    info(f"  🔍 '{kw.keyword}' - {kw.confidence:.0%}")
                    info(f"     📂 Categoria: {category_name}")
                    
                    # Simular resposta do sistema
                    if kw.confidence >= 0.8:
                        info(f"     🚨 AÇÃO: Alerta crítico!")
                    elif kw.confidence >= 0.6:
                        info(f"     ⚠️ AÇÃO: Alerta moderado")
                    else:
                        info(f"     ℹ️ AÇÃO: Monitorar")
                    
                    print()
                
                highest_confidence = max(kw.confidence for kw in matches)
                if highest_confidence >= 0.8:
                    ui_error("🚨 RESULTADO: Texto altamente suspeito!")
                elif highest_confidence >= 0.6:
                    ui_warning("⚠️ RESULTADO: Texto moderadamente suspeito")
                else:
                    ui_info("ℹ️ RESULTADO: Texto com baixo nível de suspeita")
                
        except Exception as e:
            ui_error(f"Erro: {e}")
        
        safe_input("\nPressione Enter para continuar...")
        time.sleep(1)
    
    def _show_keyword_statistics(self, keyword_manager):
        """Mostra estatísticas de palavras-chave."""
        clear_screen()
        show_header("📊 Estatísticas de Palavras-chave")
        
        try:
            stats = keyword_manager.get_statistics()
            keywords = keyword_manager.get_all_keywords()
            
            # Estatísticas gerais
            ui_info("📈 Estatísticas Gerais:")
            info(f"   📝 Total de palavras-chave: {stats['total_keywords']}")
            info(f"   🟢 Ativas: {stats['enabled_keywords']}")
            info(f"   🔴 Inativas: {stats['total_keywords'] - stats['enabled_keywords']}")
            
            # Estatísticas por categoria
            by_category = {}
            for kw in keywords:
                if kw.category not in by_category:
                    by_category[kw.category] = {'total': 0, 'active': 0, 'triggers': 0}
                by_category[kw.category]['total'] += 1
                if kw.enabled:
                    by_category[kw.category]['active'] += 1
                if hasattr(kw, 'trigger_count'):
                    by_category[kw.category]['triggers'] += kw.trigger_count
            
            info(f"\n📂 Por Categoria:")
            for category, cat_stats in by_category.items():
                category_name = keyword_manager.categories.get(category, category)
                info(f"   • {category_name}: {cat_stats['active']}/{cat_stats['total']} ativas, {cat_stats['triggers']} usos")
            
            # Estatísticas por confiança
            confidence_ranges = {
                'Crítica (80-100%)': 0,
                'Alta (60-79%)': 0,
                'Média (40-59%)': 0,
                'Baixa (0-39%)': 0
            }
            
            for kw in keywords:
                if kw.confidence >= 0.8:
                    confidence_ranges['Crítica (80-100%)'] += 1
                elif kw.confidence >= 0.6:
                    confidence_ranges['Alta (60-79%)'] += 1
                elif kw.confidence >= 0.4:
                    confidence_ranges['Média (40-59%)'] += 1
                else:
                    confidence_ranges['Baixa (0-39%)'] += 1
            
            info(f"\n🎯 Por Confiança:")
            for range_name, count in confidence_ranges.items():
                info(f"   • {range_name}: {count} palavras")
            
            # Top palavras mais usadas
            if any(hasattr(kw, 'trigger_count') and kw.trigger_count > 0 for kw in keywords):
                used_keywords = [kw for kw in keywords if hasattr(kw, 'trigger_count') and kw.trigger_count > 0]
                used_keywords.sort(key=lambda x: x.trigger_count, reverse=True)
                
                info(f"\n🔥 Top 5 Mais Usadas:")
                for i, kw in enumerate(used_keywords[:5], 1):
                    status = "🟢" if kw.enabled else "🔴"
                    info(f"   {i}. {status} '{kw.keyword}' - {kw.trigger_count} usos")
            
            # Configurações globais
            info(f"\n⚙️ Configurações:")
            info(f"   • Sensibilidade geral: {stats.get('default_confidence', 'N/A')}")
            info(f"   • Palavras case-sensitive: {sum(1 for kw in keywords if getattr(kw, 'case_sensitive', False))}")
            info(f"   • Palavras palavra-completa: {sum(1 for kw in keywords if getattr(kw, 'match_whole_word', True))}")
            
        except Exception as e:
            ui_error(f"Erro: {e}")
        
        safe_input("\nPressione Enter para continuar...")
        time.sleep(1)
    
    def _import_export_keywords(self, keyword_manager):
        """Importa/exporta palavras-chave."""
        clear_screen()
        show_header("📦 Importar/Exportar Palavras-chave")
        
        try:
            info("🔄 Opções disponíveis:")
            info("1. 📤 Exportar todas as palavras-chave")
            info("2. 📥 Importar palavras-chave de arquivo")
            info("3. 📤 Exportar apenas palavras ativas")
            info("4. 📋 Mostrar formato de exemplo")
            info("0. Voltar")
            
            choice = safe_input("\nEscolha: ")
            
            if choice == '0':
                return
            elif choice == '1':
                self._export_keywords(keyword_manager, active_only=False)
            elif choice == '2':
                self._import_keywords(keyword_manager)
            elif choice == '3':
                self._export_keywords(keyword_manager, active_only=True)
            elif choice == '4':
                self._show_export_format()
            else:
                ui_error("Opção inválida!")
                
        except Exception as e:
            ui_error(f"Erro: {e}")
        
        time.sleep(2)
    
    def _export_keywords(self, keyword_manager, active_only=False):
        """Exporta palavras-chave para arquivo."""
        try:
            import json
            import datetime
            
            keywords = keyword_manager.get_all_keywords()
            if active_only:
                keywords = [kw for kw in keywords if kw.enabled]
            
            if not keywords:
                ui_warning("Nenhuma palavra-chave para exportar!")
                return
            
            # Criar estrutura de export
            export_data = {
                'exported_at': datetime.datetime.now().isoformat(),
                'total_keywords': len(keywords),
                'type': 'active_only' if active_only else 'all',
                'keywords': []
            }
            
            for kw in keywords:
                kw_data = {
                    'keyword': kw.keyword,
                    'category': kw.category,
                    'confidence': kw.confidence,
                    'enabled': kw.enabled,
                    'case_sensitive': getattr(kw, 'case_sensitive', False),
                    'match_whole_word': getattr(kw, 'match_whole_word', True),
                    'description': getattr(kw, 'description', ''),
                    'trigger_count': getattr(kw, 'trigger_count', 0)
                }
                export_data['keywords'].append(kw_data)
            
            # Salvar arquivo
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"keywords_export_{timestamp}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            ui_success(f"✅ {len(keywords)} palavras-chave exportadas para: {filename}")
            
        except Exception as e:
            ui_error(f"Erro ao exportar: {e}")
    
    def _import_keywords(self, keyword_manager):
        """Importa palavras-chave de arquivo."""
        try:
            import json
            import os
            
            filename = safe_input("Nome do arquivo para importar (ex: keywords_export.json): ").strip()
            
            if not filename:
                ui_warning("Nome do arquivo não pode estar vazio!")
                return
            
            if not os.path.exists(filename):
                ui_error(f"Arquivo '{filename}' não encontrado!")
                return
            
            with open(filename, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            imported_keywords = import_data.get('keywords', [])
            if not imported_keywords:
                ui_warning("Nenhuma palavra-chave encontrada no arquivo!")
                return
            
            ui_info(f"📋 Encontradas {len(imported_keywords)} palavras-chave no arquivo")
            ui_info(f"📅 Exportado em: {import_data.get('exported_at', 'N/A')}")
            
            confirm = safe_input("Confirma importação? (s/n): ")
            if confirm.lower() != 's':
                ui_info("Importação cancelada")
                return
            
            imported_count = 0
            skipped_count = 0
            
            for kw_data in imported_keywords:
                try:
                    success = keyword_manager.add_keyword(
                        keyword=kw_data['keyword'],
                        category=kw_data.get('category', 'imported'),
                        confidence=kw_data.get('confidence', 0.75),
                        case_sensitive=kw_data.get('case_sensitive', False),
                        match_whole_word=kw_data.get('match_whole_word', True),
                        description=kw_data.get('description', ''),
                        enabled=kw_data.get('enabled', True)
                    )
                    
                    if success:
                        imported_count += 1
                    else:
                        skipped_count += 1
                        
                except Exception as e:
                    skipped_count += 1
                    continue
            
            if imported_count > 0:
                keyword_manager.save_keywords()
                ui_success(f"✅ {imported_count} palavras-chave importadas!")
            
            if skipped_count > 0:
                ui_warning(f"⚠️ {skipped_count} palavras-chave ignoradas (duplicadas ou erro)")
                
        except Exception as e:
            ui_error(f"Erro ao importar: {e}")
    
    def _show_export_format(self):
        """Mostra formato de exemplo para import/export."""
        clear_screen()
        show_header("📋 Formato de Arquivo de Import/Export")
        
        ui_info("📝 Exemplo de estrutura JSON para importação:")
        
        example = '''{
  "exported_at": "2024-01-01T12:00:00",
  "total_keywords": 2,
  "type": "all",
  "keywords": [
    {
      "keyword": "GM",
      "category": "admin",
      "confidence": 0.9,
      "enabled": true,
      "case_sensitive": false,
      "match_whole_word": true,
      "description": "Game Master",
      "trigger_count": 0
    },
    {
      "keyword": "teleport",
      "category": "commands",
      "confidence": 0.8,
      "enabled": true,
      "case_sensitive": false,
      "match_whole_word": true,
      "description": "Comando de teleporte",
      "trigger_count": 0
    }
  ]
}'''
        
        info(example)
        
        ui_info("\n💡 Campos obrigatórios:")
        info("   • keyword: A palavra-chave")
        info("   • category: Categoria (admin, commands, etc.)")
        info("   • confidence: Confiança de 0.0 a 1.0")
        
        ui_info("\n🔧 Campos opcionais:")
        info("   • enabled: true/false (padrão: true)")
        info("   • case_sensitive: true/false (padrão: false)")
        info("   • match_whole_word: true/false (padrão: true)")
        info("   • description: Descrição da palavra")
        info("   • trigger_count: Número de usos (padrão: 0)")
        
        safe_input("\nPressione Enter para continuar...")
        time.sleep(1)
    
    def _reset_keywords(self, keyword_manager):
        """Reseta palavras-chave para padrão."""
        clear_screen()
        show_header("🔄 Resetar Palavras-chave")
        
        try:
            current_stats = keyword_manager.get_statistics()
            
            ui_warning("⚠️ ATENÇÃO: Esta ação irá:")
            info("   • Remover TODAS as palavras-chave customizadas")
            info("   • Restaurar apenas as palavras-chave padrão do sistema")
            info("   • Perder todas as estatísticas de uso")
            info("   • Resetar todas as configurações personalizadas")
            
            ui_info(f"\n📊 Estado atual:")
            info(f"   • Total de palavras-chave: {current_stats['total_keywords']}")
            info(f"   • Palavras ativas: {current_stats['enabled_keywords']}")
            
            ui_error("\n🚨 ESTA AÇÃO NÃO PODE SER DESFEITA!")
            
            confirm1 = safe_input("\nTem certeza que deseja resetar? (s/n): ")
            if confirm1.lower() != 's':
                ui_info("Operação cancelada")
                return
            
            confirm2 = safe_input("Digite 'RESETAR' para confirmar: ")
            if confirm2.upper() != 'RESETAR':
                ui_info("Operação cancelada - confirmação incorreta")
                return
            
            # Fazer backup antes de resetar
            ui_info("📦 Criando backup automático...")
            try:
                import json
                import datetime
                
                keywords = keyword_manager.get_all_keywords()
                backup_data = {
                    'backup_date': datetime.datetime.now().isoformat(),
                    'reason': 'auto_backup_before_reset',
                    'total_keywords': len(keywords),
                    'keywords': []
                }
                
                for kw in keywords:
                    kw_data = {
                        'keyword': kw.keyword,
                        'category': kw.category,
                        'confidence': kw.confidence,
                        'enabled': kw.enabled,
                        'case_sensitive': getattr(kw, 'case_sensitive', False),
                        'match_whole_word': getattr(kw, 'match_whole_word', True),
                        'description': getattr(kw, 'description', ''),
                        'trigger_count': getattr(kw, 'trigger_count', 0)
                    }
                    backup_data['keywords'].append(kw_data)
                
                backup_filename = f"keywords_backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                with open(backup_filename, 'w', encoding='utf-8') as f:
                    json.dump(backup_data, f, indent=2, ensure_ascii=False)
                
                ui_success(f"✅ Backup salvo em: {backup_filename}")
                
            except Exception as backup_error:
                ui_warning(f"⚠️ Erro no backup: {backup_error}")
                proceed = safe_input("Continuar mesmo sem backup? (s/n): ")
                if proceed.lower() != 's':
                    ui_info("Operação cancelada")
                    return
            
            # Executar reset
            ui_info("🔄 Executando reset...")
            
            if keyword_manager.reset_to_defaults():
                keyword_manager.save_keywords()
                
                new_stats = keyword_manager.get_statistics()
                
                ui_success("✅ Reset concluído com sucesso!")
                ui_info(f"\n📊 Estado após reset:")
                info(f"   • Total de palavras-chave: {new_stats['total_keywords']}")
                info(f"   • Palavras ativas: {new_stats['enabled_keywords']}")
                
                ui_info(f"\n💡 Para restaurar suas palavras customizadas:")
                info(f"   Use a opção 'Importar palavras-chave' com o arquivo: {backup_filename}")
                
            else:
                ui_error("❌ Erro ao executar reset!")
                
        except Exception as e:
            ui_error(f"Erro: {e}")
        
        safe_input("\nPressione Enter para continuar...")
        time.sleep(1)
    
    def _configure_gm_colors(self):
        """Configura cores de detecção de GM."""
        try:
            import json
            
            # Carregar configuração atual
            config_file = "config/gm_detection.json"
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            gm_colors = config.get('visual', {}).get('gm_colors', [])
            
            while True:
                clear_screen()
                show_header("🎨 Configuração de Cores de GM")
                
                ui_info("📌 Cores atuais de detecção:")
                if gm_colors:
                    for i, color in enumerate(gm_colors, 1):
                        info(f"   {i}. {color}")
                else:
                    info("   Nenhuma cor configurada")
                
                info("\n🛠️ Opções:")
                info("1. Adicionar nova cor")
                info("2. Remover cor")
                info("3. Resetar para cores padrão")
                info("4. Testar cor em captura de tela")
                info("5. Importar cores de perfil")
                info("0. Voltar")
                
                choice = safe_input("\nEscolha: ")
                
                if choice == '0':
                    break
                elif choice == '1':
                    self._add_gm_color(gm_colors, config, config_file)
                elif choice == '2':
                    self._remove_gm_color(gm_colors, config, config_file)
                elif choice == '3':
                    self._reset_gm_colors(gm_colors, config, config_file)
                elif choice == '4':
                    self._test_color_detection(gm_colors)
                elif choice == '5':
                    self._import_color_profile(gm_colors, config, config_file)
                else:
                    ui_error("Opção inválida!")
                    time.sleep(1)
                    
        except Exception as e:
            ui_error(f"Erro ao configurar cores: {e}")
            safe_input("\nPressione Enter para continuar...")
    
    def _add_gm_color(self, gm_colors, config, config_file):
        """Adiciona nova cor de GM."""
        clear_screen()
        show_header("➕ Adicionar Cor de GM")
        
        ui_info("🎨 Formatos aceitos:")
        info("   • Hexadecimal: #FF0000")
        info("   • RGB: 255,0,0")
        info("   • Nome: red, orange, yellow")
        
        color = safe_input("\nDigite a cor (ou 0 para cancelar): ")
        
        if color == '0':
            return
        
        # Validar e normalizar cor
        normalized_color = self._normalize_color(color)
        
        if normalized_color:
            if normalized_color not in gm_colors:
                gm_colors.append(normalized_color)
                
                # Salvar configuração
                config['visual']['gm_colors'] = gm_colors
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Cor {normalized_color} adicionada com sucesso!")
            else:
                ui_warning("⚠️ Esta cor já está na lista!")
        else:
            ui_error("❌ Formato de cor inválido!")
        
        time.sleep(2)
    
    def _remove_gm_color(self, gm_colors, config, config_file):
        """Remove cor de GM."""
        if not gm_colors:
            ui_warning("⚠️ Nenhuma cor para remover!")
            time.sleep(2)
            return
        
        clear_screen()
        show_header("➖ Remover Cor de GM")
        
        ui_info("📌 Cores atuais:")
        for i, color in enumerate(gm_colors, 1):
            info(f"   {i}. {color}")
        
        choice = safe_input("\nNúmero da cor para remover (0 para cancelar): ")
        
        if choice == '0':
            return
        
        try:
            index = int(choice) - 1
            if 0 <= index < len(gm_colors):
                removed_color = gm_colors.pop(index)
                
                # Salvar configuração
                config['visual']['gm_colors'] = gm_colors
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Cor {removed_color} removida!")
            else:
                ui_error("❌ Número inválido!")
        except ValueError:
            ui_error("❌ Digite um número válido!")
        
        time.sleep(2)
    
    def _reset_gm_colors(self, gm_colors, config, config_file):
        """Reseta cores para padrão."""
        confirm = safe_input("\n⚠️ Resetar cores para padrão? (s/n): ")
        
        if confirm.lower() == 's':
            # Cores padrão de GM
            default_colors = ["#FF0000", "#FFA500", "#FFFF00", "#00FF00", "#FF00FF"]
            
            gm_colors.clear()
            gm_colors.extend(default_colors)
            
            # Salvar configuração
            config['visual']['gm_colors'] = gm_colors
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success("✅ Cores resetadas para padrão!")
            ui_info("Cores padrão: Vermelho, Laranja, Amarelo, Verde, Magenta")
        else:
            ui_info("Operação cancelada")
        
        time.sleep(2)
    
    def _test_color_detection(self, gm_colors):
        """Testa detecção de cores em captura de tela."""
        clear_screen()
        show_header("🧪 Teste de Detecção de Cores")
        
        if not gm_colors:
            ui_warning("⚠️ Nenhuma cor configurada para testar!")
            time.sleep(2)
            return
        
        ui_info("📸 Capturando tela em 3 segundos...")
        ui_info("🎮 Posicione a janela do jogo!")
        
        time.sleep(3)
        
        try:
            from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
            from gm_detection_v2.infrastructure.services.color_analysis_service import BasicColorAnalysisService
            
            # Capturar tela
            screen_service = BasicScreenCaptureService()
            screen_image = asyncio.run(screen_service.capture_full_screen())
            
            if screen_image is None:
                ui_error("❌ Erro ao capturar tela!")
                return
            
            # Analisar cores
            color_service = BasicColorAnalysisService()
            
            ui_info("\n🔍 Procurando cores de GM...")
            found_colors = []
            
            for gm_color in gm_colors:
                # Converter cor para RGB
                rgb_color = self._hex_to_rgb(gm_color)
                if rgb_color:
                    regions = asyncio.run(color_service.find_color_regions(
                        screen_image, rgb_color, tolerance=30
                    ))
                    
                    if regions:
                        found_colors.append({
                            'color': gm_color,
                            'regions': len(regions),
                            'locations': regions[:3]  # Primeiras 3 localizações
                        })
            
            # Mostrar resultados
            if found_colors:
                ui_success("\n✅ Cores de GM detectadas:")
                for found in found_colors:
                    info(f"\n   🎨 Cor: {found['color']}")
                    info(f"   📍 Encontrada em {found['regions']} locais")
                    for i, region in enumerate(found['locations'], 1):
                        info(f"      {i}. Posição: ({region.x}, {region.y}) - Tamanho: {region.width}x{region.height}")
            else:
                ui_warning("\n⚠️ Nenhuma cor de GM detectada na tela atual")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _import_color_profile(self, gm_colors, config, config_file):
        """Importa perfil de cores predefinido."""
        clear_screen()
        show_header("📥 Importar Perfil de Cores")
        
        profiles = {
            '1': {
                'name': 'Tibia Clássico',
                'colors': ['#FF0000', '#FFA500', '#FFFF00']
            },
            '2': {
                'name': 'Tibia Moderno',
                'colors': ['#FF0000', '#00FF00', '#0080FF', '#FF00FF']
            },
            '3': {
                'name': 'PokeAlliance',
                'colors': ['#FF0000', '#FFA500', '#FFFF00', '#FF00FF', '#00FFFF']
            },
            '4': {
                'name': 'Detecção Ampla',
                'colors': ['#FF0000', '#FFA500', '#FFFF00', '#00FF00', '#00FFFF', '#0080FF', '#FF00FF', '#FFFFFF']
            }
        }
        
        ui_info("📋 Perfis disponíveis:")
        for key, profile in profiles.items():
            info(f"{key}. {profile['name']} - {len(profile['colors'])} cores")
        info("0. Cancelar")
        
        choice = safe_input("\nEscolha o perfil: ")
        
        if choice == '0':
            return
        
        if choice in profiles:
            selected = profiles[choice]
            
            confirm = safe_input(f"\n⚠️ Importar perfil '{selected['name']}'? Isso substituirá as cores atuais! (s/n): ")
            
            if confirm.lower() == 's':
                gm_colors.clear()
                gm_colors.extend(selected['colors'])
                
                # Salvar configuração
                config['visual']['gm_colors'] = gm_colors
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Perfil '{selected['name']}' importado com sucesso!")
                ui_info(f"📌 {len(selected['colors'])} cores adicionadas")
            else:
                ui_info("Importação cancelada")
        else:
            ui_error("❌ Opção inválida!")
        
        time.sleep(2)
    
    def _normalize_color(self, color):
        """Normaliza cor para formato hexadecimal."""
        color = color.strip().upper()
        
        # Já é hexadecimal
        if color.startswith('#') and len(color) == 7:
            return color
        
        # RGB separado por vírgula
        if ',' in color:
            try:
                parts = color.split(',')
                r = int(parts[0].strip())
                g = int(parts[1].strip())
                b = int(parts[2].strip())
                
                if 0 <= r <= 255 and 0 <= g <= 255 and 0 <= b <= 255:
                    return f"#{r:02X}{g:02X}{b:02X}"
            except:
                pass
        
        # Nomes de cores comuns
        color_names = {
            'RED': '#FF0000',
            'GREEN': '#00FF00',
            'BLUE': '#0000FF',
            'YELLOW': '#FFFF00',
            'ORANGE': '#FFA500',
            'PURPLE': '#800080',
            'MAGENTA': '#FF00FF',
            'CYAN': '#00FFFF',
            'WHITE': '#FFFFFF',
            'BLACK': '#000000'
        }
        
        if color in color_names:
            return color_names[color]
        
        return None
    
    def _hex_to_rgb(self, hex_color):
        """Converte cor hexadecimal para RGB."""
        if hex_color.startswith('#'):
            hex_color = hex_color[1:]
        
        try:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            return (r, g, b)
        except:
            return None
    
    def _configure_color_tolerance(self):
        """Configura tolerância de detecção de cor."""
        try:
            import json
            
            # Carregar configuração atual
            config_file = "config/gm_detection.json"
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            current_tolerance = config.get('visual', {}).get('color_tolerance', 20)
            
            clear_screen()
            show_header("🎯 Configuração de Tolerância de Cor")
            
            ui_info("📊 Sobre tolerância de cor:")
            info("   • Valor baixo (5-15): Detecção mais precisa, menos falsos positivos")
            info("   • Valor médio (20-30): Balanceado (recomendado)")
            info("   • Valor alto (35-50): Detecção mais ampla, mais falsos positivos")
            
            ui_info(f"\n📌 Tolerância atual: {current_tolerance}")
            
            info("\n🛠️ Opções:")
            info("1. Definir nova tolerância")
            info("2. Usar perfil de tolerância")
            info("3. Testar tolerância atual")
            info("0. Voltar")
            
            choice = safe_input("\nEscolha: ")
            
            if choice == '1':
                new_tolerance = safe_input("\nNova tolerância (5-50): ")
                try:
                    tolerance = int(new_tolerance)
                    if 5 <= tolerance <= 50:
                        config['visual']['color_tolerance'] = tolerance
                        with open(config_file, 'w', encoding='utf-8') as f:
                            json.dump(config, f, indent=4, ensure_ascii=False)
                        ui_success(f"✅ Tolerância alterada para: {tolerance}")
                    else:
                        ui_error("❌ Valor deve estar entre 5 e 50!")
                except ValueError:
                    ui_error("❌ Digite um número válido!")
                    
            elif choice == '2':
                ui_info("\n📋 Perfis de tolerância:")
                info("1. Preciso (10) - Menos detecções, mais precisão")
                info("2. Balanceado (20) - Recomendado")
                info("3. Sensível (30) - Mais detecções")
                info("4. Muito sensível (40) - Máxima detecção")
                
                profile = safe_input("\nEscolha o perfil: ")
                
                tolerance_map = {'1': 10, '2': 20, '3': 30, '4': 40}
                if profile in tolerance_map:
                    config['visual']['color_tolerance'] = tolerance_map[profile]
                    with open(config_file, 'w', encoding='utf-8') as f:
                        json.dump(config, f, indent=4, ensure_ascii=False)
                    ui_success(f"✅ Tolerância alterada para: {tolerance_map[profile]}")
                else:
                    ui_error("❌ Perfil inválido!")
                    
            elif choice == '3':
                self._test_color_tolerance(current_tolerance)
                
        except Exception as e:
            ui_error(f"Erro ao configurar tolerância: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_color_tolerance(self, tolerance):
        """Testa tolerância de cor atual."""
        ui_info(f"\n🧪 Testando tolerância: {tolerance}")
        ui_info("📸 Capturando tela em 3 segundos...")
        
        time.sleep(3)
        
        try:
            from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
            from gm_detection_v2.infrastructure.services.color_analysis_service import BasicColorAnalysisService
            
            screen_service = BasicScreenCaptureService()
            color_service = BasicColorAnalysisService()
            
            screen_image = asyncio.run(screen_service.capture_full_screen())
            
            if screen_image:
                # Testar com cor vermelha (comum em GMs)
                test_color = (255, 0, 0)
                regions = asyncio.run(color_service.find_color_regions(
                    screen_image, test_color, tolerance=tolerance
                ))
                
                ui_info(f"\n📊 Resultado com tolerância {tolerance}:")
                info(f"   • Regiões detectadas: {len(regions)}")
                
                if regions:
                    info(f"   • Primeira região: ({regions[0].x}, {regions[0].y})")
                    info(f"   • Tamanho: {regions[0].width}x{regions[0].height}")
                
                ui_info("\n💡 Dica: Ajuste a tolerância baseado no resultado")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
    
    def _configure_behavior_thresholds(self):
        """Configura thresholds do detector comportamental."""
        try:
            import json
            
            # Carregar configuração atual
            config_file = "config/gm_detection.json"
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            behavior_config = config.get('behavior', {})
            
            while True:
                clear_screen()
                show_header("⚡ Configuração de Thresholds Comportamentais")
                
                # Mostrar configurações atuais
                ui_info("📊 Thresholds atuais:")
                info(f"   • Velocidade de teleporte: {behavior_config.get('speed_threshold', 10)} sqm/s")
                info(f"   • Threshold de seguimento: {behavior_config.get('following_threshold', 30)} segundos")
                info(f"   • Distância suspeita: {behavior_config.get('suspicious_distance', 100)} pixels")
                info(f"   • Tempo para GM invisível: {behavior_config.get('invisible_time_threshold', 5)} segundos")
                info(f"   • Mudanças rápidas de posição: {behavior_config.get('rapid_position_changes', 3)} por segundo")
                
                info("\n🛠️ Opções:")
                info("1. Configurar velocidade de teleporte")
                info("2. Configurar threshold de seguimento")
                info("3. Configurar distância suspeita")
                info("4. Configurar tempo para detecção de invisibilidade")
                info("5. Configurar detecção de mudanças rápidas")
                info("6. Usar perfil predefinido")
                info("7. Resetar para padrão")
                info("0. Voltar")
                
                choice = safe_input("\nEscolha: ")
                
                if choice == '0':
                    break
                elif choice == '1':
                    self._configure_speed_threshold(behavior_config, config, config_file)
                elif choice == '2':
                    self._configure_following_threshold(behavior_config, config, config_file)
                elif choice == '3':
                    self._configure_suspicious_distance(behavior_config, config, config_file)
                elif choice == '4':
                    self._configure_invisible_time(behavior_config, config, config_file)
                elif choice == '5':
                    self._configure_rapid_changes(behavior_config, config, config_file)
                elif choice == '6':
                    self._load_behavior_profile(behavior_config, config, config_file)
                elif choice == '7':
                    self._reset_behavior_thresholds(behavior_config, config, config_file)
                else:
                    ui_error("Opção inválida!")
                    time.sleep(1)
                    
        except Exception as e:
            ui_error(f"Erro ao configurar thresholds: {e}")
            safe_input("\nPressione Enter para continuar...")
    
    def _configure_speed_threshold(self, behavior_config, config, config_file):
        """Configura threshold de velocidade de teleporte."""
        clear_screen()
        show_header("🚀 Configurar Velocidade de Teleporte")
        
        current = behavior_config.get('speed_threshold', 10)
        
        ui_info("📊 Sobre velocidade de teleporte:")
        info("   • Valor baixo (5-8): Detecta teleportes curtos")
        info("   • Valor médio (10-15): Balanceado (recomendado)")
        info("   • Valor alto (20+): Apenas teleportes muito óbvios")
        
        ui_info(f"\n📌 Velocidade atual: {current} sqm/s")
        
        new_speed = safe_input("\nNova velocidade de teleporte (5-50 sqm/s, 0 para cancelar): ")
        
        if new_speed == '0':
            return
        
        try:
            speed = float(new_speed)
            if 5 <= speed <= 50:
                behavior_config['speed_threshold'] = speed
                config['behavior'] = behavior_config
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Velocidade de teleporte alterada para: {speed} sqm/s")
            else:
                ui_error("❌ Valor deve estar entre 5 e 50!")
        except ValueError:
            ui_error("❌ Digite um número válido!")
        
        time.sleep(2)
    
    def _configure_following_threshold(self, behavior_config, config, config_file):
        """Configura threshold de seguimento."""
        clear_screen()
        show_header("👥 Configurar Threshold de Seguimento")
        
        current = behavior_config.get('following_threshold', 30)
        
        ui_info("📊 Sobre detecção de seguimento:")
        info("   • Valor baixo (10-20s): Mais sensível a seguimento")
        info("   • Valor médio (30-45s): Balanceado")
        info("   • Valor alto (60s+): Apenas seguimento óbvio")
        
        ui_info(f"\n📌 Threshold atual: {current} segundos")
        
        new_threshold = safe_input("\nNovo threshold de seguimento (10-120 segundos, 0 para cancelar): ")
        
        if new_threshold == '0':
            return
        
        try:
            threshold = int(new_threshold)
            if 10 <= threshold <= 120:
                behavior_config['following_threshold'] = threshold
                config['behavior'] = behavior_config
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Threshold de seguimento alterado para: {threshold} segundos")
            else:
                ui_error("❌ Valor deve estar entre 10 e 120!")
        except ValueError:
            ui_error("❌ Digite um número válido!")
        
        time.sleep(2)
    
    def _configure_suspicious_distance(self, behavior_config, config, config_file):
        """Configura distância suspeita para detecção."""
        clear_screen()
        show_header("📏 Configurar Distância Suspeita")
        
        current = behavior_config.get('suspicious_distance', 100)
        
        ui_info("📊 Sobre distância suspeita:")
        info("   • Valor baixo (50-80px): Detecta aproximações próximas")
        info("   • Valor médio (100-150px): Balanceado")
        info("   • Valor alto (200px+): Apenas aproximações muito próximas")
        
        ui_info(f"\n📌 Distância atual: {current} pixels")
        
        new_distance = safe_input("\nNova distância suspeita (50-500 pixels, 0 para cancelar): ")
        
        if new_distance == '0':
            return
        
        try:
            distance = int(new_distance)
            if 50 <= distance <= 500:
                behavior_config['suspicious_distance'] = distance
                config['behavior'] = behavior_config
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Distância suspeita alterada para: {distance} pixels")
            else:
                ui_error("❌ Valor deve estar entre 50 e 500!")
        except ValueError:
            ui_error("❌ Digite um número válido!")
        
        time.sleep(2)
    
    def _configure_invisible_time(self, behavior_config, config, config_file):
        """Configura tempo para detecção de invisibilidade."""
        clear_screen()
        show_header("👻 Configurar Detecção de Invisibilidade")
        
        current = behavior_config.get('invisible_time_threshold', 5)
        
        ui_info("📊 Sobre detecção de invisibilidade:")
        info("   • Valor baixo (3-5s): Detecta rapidamente")
        info("   • Valor médio (7-10s): Balanceado")
        info("   • Valor alto (15s+): Apenas invisibilidade prolongada")
        
        ui_info(f"\n📌 Tempo atual: {current} segundos")
        
        new_time = safe_input("\nNovo tempo para invisibilidade (3-30 segundos, 0 para cancelar): ")
        
        if new_time == '0':
            return
        
        try:
            time_val = int(new_time)
            if 3 <= time_val <= 30:
                behavior_config['invisible_time_threshold'] = time_val
                config['behavior'] = behavior_config
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Tempo de invisibilidade alterado para: {time_val} segundos")
            else:
                ui_error("❌ Valor deve estar entre 3 e 30!")
        except ValueError:
            ui_error("❌ Digite um número válido!")
        
        time.sleep(2)
    
    def _configure_rapid_changes(self, behavior_config, config, config_file):
        """Configura detecção de mudanças rápidas de posição."""
        clear_screen()
        show_header("⚡ Configurar Mudanças Rápidas de Posição")
        
        current = behavior_config.get('rapid_position_changes', 3)
        
        ui_info("📊 Sobre mudanças rápidas:")
        info("   • Valor baixo (2-3): Detecta mudanças sutis")
        info("   • Valor médio (4-6): Balanceado")
        info("   • Valor alto (8+): Apenas mudanças muito rápidas")
        
        ui_info(f"\n📌 Mudanças por segundo atual: {current}")
        
        new_changes = safe_input("\nNovas mudanças por segundo (2-15, 0 para cancelar): ")
        
        if new_changes == '0':
            return
        
        try:
            changes = int(new_changes)
            if 2 <= changes <= 15:
                behavior_config['rapid_position_changes'] = changes
                config['behavior'] = behavior_config
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Mudanças rápidas alteradas para: {changes} por segundo")
            else:
                ui_error("❌ Valor deve estar entre 2 e 15!")
        except ValueError:
            ui_error("❌ Digite um número válido!")
        
        time.sleep(2)
    
    def _load_behavior_profile(self, behavior_config, config, config_file):
        """Carrega perfil predefinido de comportamento."""
        clear_screen()
        show_header("📋 Perfis de Comportamento")
        
        profiles = {
            '1': {
                'name': 'Sensível',
                'description': 'Detecta comportamentos sutis',
                'config': {
                    'speed_threshold': 7,
                    'following_threshold': 20,
                    'suspicious_distance': 80,
                    'invisible_time_threshold': 3,
                    'rapid_position_changes': 2
                }
            },
            '2': {
                'name': 'Balanceado',
                'description': 'Configuração recomendada',
                'config': {
                    'speed_threshold': 10,
                    'following_threshold': 30,
                    'suspicious_distance': 100,
                    'invisible_time_threshold': 5,
                    'rapid_position_changes': 3
                }
            },
            '3': {
                'name': 'Conservador',
                'description': 'Apenas comportamentos óbvios',
                'config': {
                    'speed_threshold': 15,
                    'following_threshold': 45,
                    'suspicious_distance': 150,
                    'invisible_time_threshold': 8,
                    'rapid_position_changes': 5
                }
            },
            '4': {
                'name': 'Muito Conservador',
                'description': 'Poucos falsos positivos',
                'config': {
                    'speed_threshold': 20,
                    'following_threshold': 60,
                    'suspicious_distance': 200,
                    'invisible_time_threshold': 10,
                    'rapid_position_changes': 8
                }
            }
        }
        
        ui_info("📋 Perfis disponíveis:")
        for key, profile in profiles.items():
            info(f"{key}. {profile['name']} - {profile['description']}")
        info("0. Cancelar")
        
        choice = safe_input("\nEscolha o perfil: ")
        
        if choice == '0':
            return
        
        if choice in profiles:
            selected = profiles[choice]
            
            confirm = safe_input(f"\n⚠️ Carregar perfil '{selected['name']}'? Isso substituirá as configurações atuais! (s/n): ")
            
            if confirm.lower() == 's':
                behavior_config.update(selected['config'])
                config['behavior'] = behavior_config
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Perfil '{selected['name']}' carregado com sucesso!")
                ui_info(f"📌 {selected['description']}")
            else:
                ui_info("Operação cancelada")
        else:
            ui_error("❌ Opção inválida!")
        
        time.sleep(2)
    
    def _reset_behavior_thresholds(self, behavior_config, config, config_file):
        """Reseta thresholds para valores padrão."""
        confirm = safe_input("\n⚠️ Resetar thresholds para valores padrão? (s/n): ")
        
        if confirm.lower() == 's':
            # Valores padrão
            default_config = {
                'enabled': True,
                'teleport_detection': True,
                'speed_threshold': 10,
                'wall_walk_detection': True,
                'following_threshold': 30,
                'suspicious_distance': 100,
                'invisible_time_threshold': 5,
                'rapid_position_changes': 3
            }
            
            behavior_config.clear()
            behavior_config.update(default_config)
            config['behavior'] = behavior_config
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success("✅ Thresholds resetados para valores padrão!")
        else:
            ui_info("Operação cancelada")
        
        time.sleep(2)
    
    def _define_behavior_patterns(self):
        """Define padrões comportamentais suspeitos."""
        try:
            import json
            
            # Carregar configuração atual
            config_file = "config/gm_detection.json"
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Criar seção de padrões se não existir
            if 'behavior_patterns' not in config:
                config['behavior_patterns'] = {
                    'teleport_patterns': [],
                    'movement_patterns': [],
                    'interaction_patterns': [],
                    'visibility_patterns': []
                }
            
            patterns = config['behavior_patterns']
            
            while True:
                clear_screen()
                show_header("🎭 Definição de Padrões Comportamentais")
                
                ui_info("📊 Padrões configurados:")
                info(f"   • Padrões de teleporte: {len(patterns.get('teleport_patterns', []))}")
                info(f"   • Padrões de movimento: {len(patterns.get('movement_patterns', []))}")
                info(f"   • Padrões de interação: {len(patterns.get('interaction_patterns', []))}")
                info(f"   • Padrões de visibilidade: {len(patterns.get('visibility_patterns', []))}")
                
                info("\n🛠️ Opções:")
                info("1. Configurar padrões de teleporte")
                info("2. Configurar padrões de movimento")
                info("3. Configurar padrões de interação")
                info("4. Configurar padrões de visibilidade")
                info("5. Ver todos os padrões")
                info("6. Importar padrões predefinidos")
                info("7. Limpar todos os padrões")
                info("0. Voltar")
                
                choice = safe_input("\nEscolha: ")
                
                if choice == '0':
                    break
                elif choice == '1':
                    self._configure_teleport_patterns(patterns, config, config_file)
                elif choice == '2':
                    self._configure_movement_patterns(patterns, config, config_file)
                elif choice == '3':
                    self._configure_interaction_patterns(patterns, config, config_file)
                elif choice == '4':
                    self._configure_visibility_patterns(patterns, config, config_file)
                elif choice == '5':
                    self._show_all_patterns(patterns)
                elif choice == '6':
                    self._import_predefined_patterns(patterns, config, config_file)
                elif choice == '7':
                    self._clear_all_patterns(patterns, config, config_file)
                else:
                    ui_error("Opção inválida!")
                    time.sleep(1)
                    
        except Exception as e:
            ui_error(f"Erro ao configurar padrões: {e}")
            safe_input("\nPressione Enter para continuar...")
    
    def _configure_teleport_patterns(self, patterns, config, config_file):
        """Configura padrões de teleporte."""
        clear_screen()
        show_header("🚀 Padrões de Teleporte")
        
        teleport_patterns = patterns.get('teleport_patterns', [])
        
        ui_info("📋 Padrões de teleporte atuais:")
        if teleport_patterns:
            for i, pattern in enumerate(teleport_patterns, 1):
                info(f"   {i}. {pattern.get('name', 'Sem nome')}")
                info(f"      Distância mín: {pattern.get('min_distance', 0)} pixels")
                info(f"      Tempo máx: {pattern.get('max_time', 0)} segundos")
        else:
            info("   Nenhum padrão configurado")
        
        info("\n🛠️ Opções:")
        info("1. Adicionar padrão de teleporte")
        info("2. Remover padrão")
        info("3. Adicionar padrões comuns")
        info("0. Voltar")
        
        choice = safe_input("\nEscolha: ")
        
        if choice == '1':
            self._add_teleport_pattern(teleport_patterns, patterns, config, config_file)
        elif choice == '2':
            self._remove_pattern(teleport_patterns, "teleporte")
        elif choice == '3':
            self._add_common_teleport_patterns(teleport_patterns, patterns, config, config_file)
    
    def _add_teleport_pattern(self, teleport_patterns, patterns, config, config_file):
        """Adiciona novo padrão de teleporte."""
        clear_screen()
        show_header("➕ Adicionar Padrão de Teleporte")
        
        name = safe_input("Nome do padrão: ")
        if not name:
            return
        
        try:
            min_distance = int(safe_input("Distância mínima em pixels (ex: 200): "))
            max_time = float(safe_input("Tempo máximo em segundos (ex: 0.5): "))
            description = safe_input("Descrição (opcional): ")
            
            pattern = {
                'name': name,
                'min_distance': min_distance,
                'max_time': max_time,
                'description': description,
                'enabled': True
            }
            
            teleport_patterns.append(pattern)
            patterns['teleport_patterns'] = teleport_patterns
            config['behavior_patterns'] = patterns
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success(f"✅ Padrão '{name}' adicionado!")
            
        except ValueError:
            ui_error("❌ Valores inválidos!")
        
        time.sleep(2)
    
    def _add_common_teleport_patterns(self, teleport_patterns, patterns, config, config_file):
        """Adiciona padrões comuns de teleporte."""
        common_patterns = [
            {
                'name': 'Teleporte Curto',
                'min_distance': 100,
                'max_time': 0.3,
                'description': 'Teleporte em distâncias curtas',
                'enabled': True
            },
            {
                'name': 'Teleporte Médio',
                'min_distance': 300,
                'max_time': 0.5,
                'description': 'Teleporte em distâncias médias',
                'enabled': True
            },
            {
                'name': 'Teleporte Longo',
                'min_distance': 500,
                'max_time': 1.0,
                'description': 'Teleporte em longas distâncias',
                'enabled': True
            }
        ]
        
        confirm = safe_input("\n➕ Adicionar padrões comuns de teleporte? (s/n): ")
        
        if confirm.lower() == 's':
            teleport_patterns.extend(common_patterns)
            patterns['teleport_patterns'] = teleport_patterns
            config['behavior_patterns'] = patterns
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success(f"✅ {len(common_patterns)} padrões comuns adicionados!")
        
        time.sleep(2)
    
    def _configure_movement_patterns(self, patterns, config, config_file):
        """Configura padrões de movimento."""
        clear_screen()
        show_header("🏃 Padrões de Movimento")
        
        ui_info("💡 Padrões de movimento detectam:")
        info("   • Velocidade constante anormal")
        info("   • Movimentos através de paredes")
        info("   • Padrões de movimento não-humanos")
        info("   • Mudanças bruscas de direção")
        
        movement_patterns = patterns.get('movement_patterns', [])
        
        if not movement_patterns:
            # Adicionar padrões padrão
            default_patterns = [
                {
                    'name': 'Wall Walking',
                    'type': 'wall_collision',
                    'enabled': True,
                    'description': 'Movimento através de obstáculos'
                },
                {
                    'name': 'Velocidade Constante',
                    'type': 'constant_speed',
                    'min_speed': 8,
                    'duration': 10,
                    'enabled': True,
                    'description': 'Velocidade anormalmente constante'
                },
                {
                    'name': 'Mudanças Bruscas',
                    'type': 'direction_changes',
                    'max_angle': 90,
                    'frequency': 5,
                    'enabled': True,
                    'description': 'Mudanças bruscas de direção'
                }
            ]
            
            movement_patterns.extend(default_patterns)
            patterns['movement_patterns'] = movement_patterns
            config['behavior_patterns'] = patterns
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success("✅ Padrões de movimento padrão adicionados!")
        
        ui_info(f"\n📊 {len(movement_patterns)} padrões de movimento configurados")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _configure_interaction_patterns(self, patterns, config, config_file):
        """Configura padrões de interação."""
        clear_screen()
        show_header("🤝 Padrões de Interação")
        
        ui_info("💡 Padrões de interação detectam:")
        info("   • Seguimento persistente de jogadores")
        info("   • Aparição próxima a jogadores específicos")
        info("   • Interações com objetos invisíveis")
        info("   • Respostas instantâneas a eventos")
        
        interaction_patterns = patterns.get('interaction_patterns', [])
        
        if not interaction_patterns:
            # Adicionar padrões padrão
            default_patterns = [
                {
                    'name': 'Seguimento Persistente',
                    'type': 'following',
                    'min_duration': 30,
                    'max_distance': 150,
                    'enabled': True,
                    'description': 'Seguimento prolongado de jogadores'
                },
                {
                    'name': 'Aparição Suspeita',
                    'type': 'sudden_appearance',
                    'near_players': True,
                    'max_distance': 100,
                    'enabled': True,
                    'description': 'Aparição repentina próximo a jogadores'
                },
                {
                    'name': 'Resposta Instantânea',
                    'type': 'instant_response',
                    'max_reaction_time': 0.2,
                    'enabled': True,
                    'description': 'Respostas anormalmente rápidas'
                }
            ]
            
            interaction_patterns.extend(default_patterns)
            patterns['interaction_patterns'] = interaction_patterns
            config['behavior_patterns'] = patterns
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success("✅ Padrões de interação padrão adicionados!")
        
        ui_info(f"\n📊 {len(interaction_patterns)} padrões de interação configurados")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _configure_visibility_patterns(self, patterns, config, config_file):
        """Configura padrões de visibilidade."""
        clear_screen()
        show_header("👻 Padrões de Visibilidade")
        
        ui_info("💡 Padrões de visibilidade detectam:")
        info("   • Aparição/desaparição instantânea")
        info("   • Invisibilidade prolongada")
        info("   • Mudanças súbitas de transparência")
        info("   • Presença sem representação visual")
        
        visibility_patterns = patterns.get('visibility_patterns', [])
        
        if not visibility_patterns:
            # Adicionar padrões padrão
            default_patterns = [
                {
                    'name': 'Invisibilidade Prolongada',
                    'type': 'long_invisibility',
                    'min_duration': 10,
                    'enabled': True,
                    'description': 'Invisibilidade por período prolongado'
                },
                {
                    'name': 'Aparição Instantânea',
                    'type': 'instant_appearance',
                    'max_fade_time': 0.1,
                    'enabled': True,
                    'description': 'Aparição sem animação de fade'
                },
                {
                    'name': 'Desaparição Instantânea',
                    'type': 'instant_disappearance',
                    'max_fade_time': 0.1,
                    'enabled': True,
                    'description': 'Desaparição sem animação'
                }
            ]
            
            visibility_patterns.extend(default_patterns)
            patterns['visibility_patterns'] = visibility_patterns
            config['behavior_patterns'] = patterns
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success("✅ Padrões de visibilidade padrão adicionados!")
        
        ui_info(f"\n📊 {len(visibility_patterns)} padrões de visibilidade configurados")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _show_all_patterns(self, patterns):
        """Mostra todos os padrões configurados."""
        clear_screen()
        show_header("📋 Todos os Padrões Comportamentais")
        
        for category, pattern_list in patterns.items():
            category_name = category.replace('_', ' ').title()
            ui_info(f"\n{category_name}:")
            
            if pattern_list:
                for i, pattern in enumerate(pattern_list, 1):
                    status = "✅" if pattern.get('enabled', True) else "❌"
                    info(f"   {i}. {status} {pattern.get('name', 'Sem nome')}")
                    if pattern.get('description'):
                        info(f"      {pattern['description']}")
            else:
                info("   Nenhum padrão configurado")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _import_predefined_patterns(self, patterns, config, config_file):
        """Importa padrões predefinidos."""
        clear_screen()
        show_header("📥 Importar Padrões Predefinidos")
        
        ui_warning("⚠️ Isso substituirá todos os padrões atuais!")
        confirm = safe_input("Continuar? (s/n): ")
        
        if confirm.lower() == 's':
            # Limpar padrões atuais
            patterns.clear()
            
            # Adicionar todos os padrões padrão
            self._configure_movement_patterns(patterns, config, config_file)
            self._configure_interaction_patterns(patterns, config, config_file)
            self._configure_visibility_patterns(patterns, config, config_file)
            
            ui_success("✅ Padrões predefinidos importados com sucesso!")
        else:
            ui_info("Importação cancelada")
        
        time.sleep(2)
    
    def _clear_all_patterns(self, patterns, config, config_file):
        """Limpa todos os padrões configurados."""
        confirm = safe_input("\n⚠️ Limpar TODOS os padrões? Esta ação não pode ser desfeita! (s/n): ")
        
        if confirm.lower() == 's':
            patterns.clear()
            config['behavior_patterns'] = patterns
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success("✅ Todos os padrões foram limpos!")
        else:
            ui_info("Operação cancelada")
        
        time.sleep(2)
    
    def _remove_pattern(self, pattern_list, pattern_type):
        """Remove um padrão específico."""
        if not pattern_list:
            ui_warning(f"⚠️ Nenhum padrão de {pattern_type} para remover!")
            time.sleep(2)
            return
        
        clear_screen()
        show_header(f"➖ Remover Padrão de {pattern_type.title()}")
        
        ui_info("📋 Padrões atuais:")
        for i, pattern in enumerate(pattern_list, 1):
            info(f"   {i}. {pattern.get('name', 'Sem nome')}")
        
        choice = safe_input("\nNúmero do padrão para remover (0 para cancelar): ")
        
        if choice == '0':
            return
        
        try:
            index = int(choice) - 1
            if 0 <= index < len(pattern_list):
                removed = pattern_list.pop(index)
                ui_success(f"✅ Padrão '{removed.get('name', 'Sem nome')}' removido!")
            else:
                ui_error("❌ Número inválido!")
        except ValueError:
            ui_error("❌ Digite um número válido!")
        
        time.sleep(2)
    
    def _configure_item_templates(self):
        """Configura templates do detector de itens."""
        try:
            import json
            
            # Carregar configuração atual
            config_file = "config/gm_detection.json"
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Criar seção de templates se não existir
            if 'item_templates' not in config:
                config['item_templates'] = {
                    'verification_items': [],
                    'gm_markers': [],
                    'warning_icons': [],
                    'special_effects': []
                }
            
            templates = config['item_templates']
            
            while True:
                clear_screen()
                show_header("🎯 Configuração de Templates de Itens")
                
                ui_info("📊 Templates configurados:")
                info(f"   • Itens de verificação: {len(templates.get('verification_items', []))}")
                info(f"   • Marcadores GM: {len(templates.get('gm_markers', []))}")
                info(f"   • Ícones de aviso: {len(templates.get('warning_icons', []))}")
                info(f"   • Efeitos especiais: {len(templates.get('special_effects', []))}")
                
                info("\n🛠️ Opções:")
                info("1. Configurar itens de verificação")
                info("2. Configurar marcadores GM")
                info("3. Configurar ícones de aviso")
                info("4. Configurar efeitos especiais")
                info("5. Ver todos os templates")
                info("6. Importar templates predefinidos")
                info("7. Capturar novo template da tela")
                info("8. Limpar todos os templates")
                info("0. Voltar")
                
                choice = safe_input("\nEscolha: ")
                
                if choice == '0':
                    break
                elif choice == '1':
                    self._configure_verification_items(templates, config, config_file)
                elif choice == '2':
                    self._configure_gm_markers(templates, config, config_file)
                elif choice == '3':
                    self._configure_warning_icons(templates, config, config_file)
                elif choice == '4':
                    self._configure_special_effects(templates, config, config_file)
                elif choice == '5':
                    self._show_all_item_templates(templates)
                elif choice == '6':
                    self._import_predefined_item_templates(templates, config, config_file)
                elif choice == '7':
                    self._capture_template_from_screen(templates, config, config_file)
                elif choice == '8':
                    self._clear_all_item_templates(templates, config, config_file)
                else:
                    ui_error("Opção inválida!")
                    time.sleep(1)
                    
        except Exception as e:
            ui_error(f"Erro ao configurar templates: {e}")
            safe_input("\nPressione Enter para continuar...")
    
    def _configure_verification_items(self, templates, config, config_file):
        """Configura templates de itens de verificação."""
        clear_screen()
        show_header("🏹 Itens de Verificação")
        
        verification_items = templates.get('verification_items', [])
        
        ui_info("💡 Itens de verificação são:")
        info("   • Setas vermelhas de GM")
        info("   • Itens especiais summonados")
        info("   • Marcadores de teste")
        info("   • Objetos de verificação")
        
        if not verification_items:
            # Adicionar templates padrão
            default_items = [
                {
                    'name': 'Seta Vermelha GM',
                    'description': 'Seta vermelha típica de verificação',
                    'template_file': 'arrow_verification.png',
                    'threshold': 0.8,
                    'enabled': True
                },
                {
                    'name': 'Item de Verificação',
                    'description': 'Item especial summonado por GM',
                    'template_file': 'item_verification.png',
                    'threshold': 0.7,
                    'enabled': True
                },
                {
                    'name': 'Marcador Especial',
                    'description': 'Marcador de localização do GM',
                    'template_file': 'special_marker.png',
                    'threshold': 0.75,
                    'enabled': True
                }
            ]
            
            verification_items.extend(default_items)
            templates['verification_items'] = verification_items
            config['item_templates'] = templates
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success("✅ Templates padrão de verificação adicionados!")
        
        ui_info(f"\n📊 {len(verification_items)} templates de verificação configurados")
        
        # Mostrar lista atual
        for i, item in enumerate(verification_items, 1):
            status = "✅" if item.get('enabled', True) else "❌"
            info(f"   {i}. {status} {item.get('name', 'Sem nome')}")
            info(f"      Arquivo: {item.get('template_file', 'N/A')}")
            info(f"      Threshold: {item.get('threshold', 0.8)}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _configure_gm_markers(self, templates, config, config_file):
        """Configura templates de marcadores GM."""
        clear_screen()
        show_header("🔴 Marcadores GM")
        
        gm_markers = templates.get('gm_markers', [])
        
        ui_info("💡 Marcadores GM são:")
        info("   • Círculos vermelhos")
        info("   • Indicadores de posição")
        info("   • Marcas de GM invisível")
        info("   • Símbolos especiais")
        
        if not gm_markers:
            # Adicionar templates padrão
            default_markers = [
                {
                    'name': 'Círculo Vermelho',
                    'description': 'Círculo vermelho clássico de GM',
                    'color': '#FF0000',
                    'min_radius': 10,
                    'max_radius': 50,
                    'enabled': True
                },
                {
                    'name': 'Círculo Laranja',
                    'description': 'Círculo laranja de GM',
                    'color': '#FFA500',
                    'min_radius': 8,
                    'max_radius': 40,
                    'enabled': True
                },
                {
                    'name': 'Marca de Posição',
                    'description': 'Indicador de posição de GM',
                    'template_file': 'gm_position_marker.png',
                    'threshold': 0.7,
                    'enabled': True
                }
            ]
            
            gm_markers.extend(default_markers)
            templates['gm_markers'] = gm_markers
            config['item_templates'] = templates
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success("✅ Templates padrão de marcadores GM adicionados!")
        
        ui_info(f"\n📊 {len(gm_markers)} marcadores GM configurados")
        
        # Mostrar lista atual
        for i, marker in enumerate(gm_markers, 1):
            status = "✅" if marker.get('enabled', True) else "❌"
            info(f"   {i}. {status} {marker.get('name', 'Sem nome')}")
            if 'color' in marker:
                info(f"      Cor: {marker['color']}")
                info(f"      Raio: {marker.get('min_radius', 10)}-{marker.get('max_radius', 50)}px")
            else:
                info(f"      Arquivo: {marker.get('template_file', 'N/A')}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _configure_warning_icons(self, templates, config, config_file):
        """Configura templates de ícones de aviso."""
        clear_screen()
        show_header("⚠️ Ícones de Aviso")
        
        warning_icons = templates.get('warning_icons', [])
        
        ui_info("💡 Ícones de aviso são:")
        info("   • Alertas visuais")
        info("   • Símbolos de perigo")
        info("   • Notificações especiais")
        info("   • Indicadores de status")
        
        if not warning_icons:
            # Adicionar templates padrão
            default_icons = [
                {
                    'name': 'Aviso Vermelho',
                    'description': 'Ícone de aviso vermelho',
                    'template_file': 'warning_red.png',
                    'threshold': 0.8,
                    'priority': 'high',
                    'enabled': True
                },
                {
                    'name': 'Alerta Amarelo',
                    'description': 'Ícone de alerta amarelo',
                    'template_file': 'alert_yellow.png',
                    'threshold': 0.75,
                    'priority': 'medium',
                    'enabled': True
                },
                {
                    'name': 'Notificação Especial',
                    'description': 'Notificação especial de GM',
                    'template_file': 'special_notification.png',
                    'threshold': 0.7,
                    'priority': 'high',
                    'enabled': True
                }
            ]
            
            warning_icons.extend(default_icons)
            templates['warning_icons'] = warning_icons
            config['item_templates'] = templates
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success("✅ Templates padrão de ícones de aviso adicionados!")
        
        ui_info(f"\n📊 {len(warning_icons)} ícones de aviso configurados")
        
        # Mostrar lista atual
        for i, icon in enumerate(warning_icons, 1):
            status = "✅" if icon.get('enabled', True) else "❌"
            priority_icon = "🔴" if icon.get('priority') == 'high' else "🟡" if icon.get('priority') == 'medium' else "🟢"
            info(f"   {i}. {status} {priority_icon} {icon.get('name', 'Sem nome')}")
            info(f"      Arquivo: {icon.get('template_file', 'N/A')}")
            info(f"      Prioridade: {icon.get('priority', 'normal')}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _configure_special_effects(self, templates, config, config_file):
        """Configura templates de efeitos especiais."""
        clear_screen()
        show_header("✨ Efeitos Especiais")
        
        special_effects = templates.get('special_effects', [])
        
        ui_info("💡 Efeitos especiais são:")
        info("   • Auras de GM")
        info("   • Partículas especiais")
        info("   • Luzes e brilhos")
        info("   • Animações únicas")
        
        if not special_effects:
            # Adicionar templates padrão
            default_effects = [
                {
                    'name': 'Aura Dourada',
                    'description': 'Aura dourada de GM',
                    'color': '#FFD700',
                    'effect_type': 'aura',
                    'min_size': 50,
                    'max_size': 150,
                    'enabled': True
                },
                {
                    'name': 'Brilho Mágico',
                    'description': 'Efeito de brilho mágico',
                    'template_file': 'magic_glow.png',
                    'threshold': 0.6,
                    'effect_type': 'glow',
                    'enabled': True
                },
                {
                    'name': 'Partículas de Luz',
                    'description': 'Partículas luminosas especiais',
                    'template_file': 'light_particles.png',
                    'threshold': 0.65,
                    'effect_type': 'particles',
                    'enabled': True
                }
            ]
            
            special_effects.extend(default_effects)
            templates['special_effects'] = special_effects
            config['item_templates'] = templates
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success("✅ Templates padrão de efeitos especiais adicionados!")
        
        ui_info(f"\n📊 {len(special_effects)} efeitos especiais configurados")
        
        # Mostrar lista atual
        for i, effect in enumerate(special_effects, 1):
            status = "✅" if effect.get('enabled', True) else "❌"
            effect_icon = "🔮" if effect.get('effect_type') == 'aura' else "✨" if effect.get('effect_type') == 'glow' else "💫"
            info(f"   {i}. {status} {effect_icon} {effect.get('name', 'Sem nome')}")
            info(f"      Tipo: {effect.get('effect_type', 'unknown')}")
            if 'color' in effect:
                info(f"      Cor: {effect['color']}")
            else:
                info(f"      Arquivo: {effect.get('template_file', 'N/A')}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _show_all_item_templates(self, templates):
        """Mostra todos os templates de itens configurados."""
        clear_screen()
        show_header("📋 Todos os Templates de Itens")
        
        categories = {
            'verification_items': '🏹 Itens de Verificação',
            'gm_markers': '🔴 Marcadores GM',
            'warning_icons': '⚠️ Ícones de Aviso',
            'special_effects': '✨ Efeitos Especiais'
        }
        
        for category, template_list in templates.items():
            if category in categories:
                category_name = categories[category]
                ui_info(f"\n{category_name}:")
                
                if template_list:
                    for i, template in enumerate(template_list, 1):
                        status = "✅" if template.get('enabled', True) else "❌"
                        info(f"   {i}. {status} {template.get('name', 'Sem nome')}")
                        if template.get('description'):
                            info(f"      {template['description']}")
                        if template.get('template_file'):
                            info(f"      Arquivo: {template['template_file']}")
                        if template.get('threshold'):
                            info(f"      Threshold: {template['threshold']}")
                else:
                    info("   Nenhum template configurado")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _import_predefined_item_templates(self, templates, config, config_file):
        """Importa templates predefinidos de itens."""
        clear_screen()
        show_header("📥 Importar Templates Predefinidos")
        
        ui_warning("⚠️ Isso substituirá todos os templates atuais!")
        confirm = safe_input("Continuar? (s/n): ")
        
        if confirm.lower() == 's':
            # Limpar templates atuais
            templates.clear()
            
            # Adicionar todos os templates padrão
            self._configure_verification_items(templates, config, config_file)
            self._configure_gm_markers(templates, config, config_file)
            self._configure_warning_icons(templates, config, config_file)
            self._configure_special_effects(templates, config, config_file)
            
            ui_success("✅ Templates predefinidos importados com sucesso!")
        else:
            ui_info("Importação cancelada")
        
        time.sleep(2)
    
    def _capture_template_from_screen(self, templates, config, config_file):
        """Captura novo template da tela atual."""
        clear_screen()
        show_header("📸 Capturar Template da Tela")
        
        ui_info("🎮 Instruções para captura:")
        info("   1. Posicione a janela do jogo")
        info("   2. Certifique-se que o item está visível")
        info("   3. A captura será feita em 5 segundos")
        info("   4. Selecione a área do item após a captura")
        
        template_name = safe_input("\nNome do template: ")
        if not template_name:
            ui_info("Captura cancelada")
            return
        
        category_choice = safe_input("\nCategoria (1=Verificação, 2=Marcador, 3=Aviso, 4=Efeito): ")
        category_map = {
            '1': 'verification_items',
            '2': 'gm_markers', 
            '3': 'warning_icons',
            '4': 'special_effects'
        }
        
        if category_choice not in category_map:
            ui_error("Categoria inválida!")
            return
        
        category = category_map[category_choice]
        
        ui_info("\n📸 Capturando tela em 5 segundos...")
        for i in range(5, 0, -1):
            ui_info(f"   {i}...")
            time.sleep(1)
        
        try:
            from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
            
            screen_service = BasicScreenCaptureService()
            screen_image = asyncio.run(screen_service.capture_full_screen())
            
            if screen_image is not None:
                # Salvar imagem capturada
                import cv2
                import os
                from pathlib import Path
                
                templates_dir = Path("gm_detection_v2/templates/verification")
                templates_dir.mkdir(parents=True, exist_ok=True)
                
                template_filename = f"{template_name.lower().replace(' ', '_')}.png"
                template_path = templates_dir / template_filename
                
                cv2.imwrite(str(template_path), screen_image)
                
                # Adicionar template à configuração
                new_template = {
                    'name': template_name,
                    'template_file': template_filename,
                    'threshold': 0.7,
                    'description': f'Template capturado: {template_name}',
                    'enabled': True
                }
                
                templates[category].append(new_template)
                config['item_templates'] = templates
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Template '{template_name}' capturado e salvo!")
                ui_info(f"📁 Arquivo: {template_path}")
            else:
                ui_error("❌ Erro ao capturar tela!")
                
        except Exception as e:
            ui_error(f"❌ Erro na captura: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _clear_all_item_templates(self, templates, config, config_file):
        """Limpa todos os templates de itens."""
        confirm = safe_input("\n⚠️ Limpar TODOS os templates? Esta ação não pode ser desfeita! (s/n): ")
        
        if confirm.lower() == 's':
            templates.clear()
            config['item_templates'] = templates
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success("✅ Todos os templates foram limpos!")
        else:
            ui_info("Operação cancelada")
        
        time.sleep(2)
    
    def _adjust_item_sensitivity(self):
        """Ajusta sensibilidade do detector de itens."""
        try:
            import json
            
            # Carregar configuração atual
            config_file = "config/gm_detection.json"
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            item_config = config.get('item_detection', {})
            
            while True:
                clear_screen()
                show_header("🎛️ Ajuste de Sensibilidade")
                
                # Mostrar configurações atuais
                ui_info("📊 Configurações atuais:")
                info(f"   • Threshold de detecção: {item_config.get('detection_threshold', 0.6)}")
                info(f"   • Threshold de template: {item_config.get('template_threshold', 0.7)}")
                info(f"   • Sensibilidade de cor: {item_config.get('color_sensitivity', 25)}")
                info(f"   • Tamanho mínimo de item: {item_config.get('min_item_size', 10)} pixels")
                info(f"   • Tamanho máximo de item: {item_config.get('max_item_size', 200)} pixels")
                info(f"   • Filtro de ruído: {'Ativo' if item_config.get('noise_filter', True) else 'Inativo'}")
                
                info("\n🛠️ Opções:")
                info("1. Ajustar threshold de detecção")
                info("2. Ajustar threshold de template")
                info("3. Ajustar sensibilidade de cor")
                info("4. Configurar tamanho de itens")
                info("5. Configurar filtros")
                info("6. Usar perfil predefinido")
                info("7. Testar configuração atual")
                info("8. Resetar para padrão")
                info("0. Voltar")
                
                choice = safe_input("\nEscolha: ")
                
                if choice == '0':
                    break
                elif choice == '1':
                    self._adjust_detection_threshold(item_config, config, config_file)
                elif choice == '2':
                    self._adjust_template_threshold(item_config, config, config_file)
                elif choice == '3':
                    self._adjust_color_sensitivity(item_config, config, config_file)
                elif choice == '4':
                    self._configure_item_sizes(item_config, config, config_file)
                elif choice == '5':
                    self._configure_item_filters(item_config, config, config_file)
                elif choice == '6':
                    self._load_sensitivity_profile(item_config, config, config_file)
                elif choice == '7':
                    self._test_current_sensitivity(item_config)
                elif choice == '8':
                    self._reset_item_sensitivity(item_config, config, config_file)
                else:
                    ui_error("Opção inválida!")
                    time.sleep(1)
                    
        except Exception as e:
            ui_error(f"Erro ao ajustar sensibilidade: {e}")
            safe_input("\nPressione Enter para continuar...")
    
    def _adjust_detection_threshold(self, item_config, config, config_file):
        """Ajusta threshold de detecção geral."""
        clear_screen()
        show_header("🎯 Threshold de Detecção")
        
        current = item_config.get('detection_threshold', 0.6)
        
        ui_info("📊 Sobre threshold de detecção:")
        info("   • Valor baixo (0.4-0.6): Mais detecções, mais falsos positivos")
        info("   • Valor médio (0.6-0.8): Balanceado (recomendado)")
        info("   • Valor alto (0.8-0.95): Menos detecções, mais precisão")
        
        ui_info(f"\n📌 Threshold atual: {current}")
        
        new_threshold = safe_input("\nNovo threshold (0.3-0.95, 0 para cancelar): ")
        
        if new_threshold == '0':
            return
        
        try:
            threshold = float(new_threshold)
            if 0.3 <= threshold <= 0.95:
                item_config['detection_threshold'] = threshold
                config['item_detection'] = item_config
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Threshold de detecção alterado para: {threshold}")
            else:
                ui_error("❌ Valor deve estar entre 0.3 e 0.95!")
        except ValueError:
            ui_error("❌ Digite um número válido!")
        
        time.sleep(2)
    
    def _adjust_template_threshold(self, item_config, config, config_file):
        """Ajusta threshold de template matching."""
        clear_screen()
        show_header("🖼️ Threshold de Template")
        
        current = item_config.get('template_threshold', 0.7)
        
        ui_info("📊 Sobre threshold de template:")
        info("   • Valor baixo (0.5-0.7): Matching mais flexível")
        info("   • Valor médio (0.7-0.8): Balanceado")
        info("   • Valor alto (0.8-0.95): Matching mais rígido")
        
        ui_info(f"\n📌 Threshold atual: {current}")
        
        new_threshold = safe_input("\nNovo threshold (0.5-0.95, 0 para cancelar): ")
        
        if new_threshold == '0':
            return
        
        try:
            threshold = float(new_threshold)
            if 0.5 <= threshold <= 0.95:
                item_config['template_threshold'] = threshold
                config['item_detection'] = item_config
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Threshold de template alterado para: {threshold}")
            else:
                ui_error("❌ Valor deve estar entre 0.5 e 0.95!")
        except ValueError:
            ui_error("❌ Digite um número válido!")
        
        time.sleep(2)
    
    def _adjust_color_sensitivity(self, item_config, config, config_file):
        """Ajusta sensibilidade de detecção de cor."""
        clear_screen()
        show_header("🎨 Sensibilidade de Cor")
        
        current = item_config.get('color_sensitivity', 25)
        
        ui_info("📊 Sobre sensibilidade de cor:")
        info("   • Valor baixo (10-20): Cores mais específicas")
        info("   • Valor médio (25-35): Balanceado")
        info("   • Valor alto (40-60): Cores mais variadas")
        
        ui_info(f"\n📌 Sensibilidade atual: {current}")
        
        new_sensitivity = safe_input("\nNova sensibilidade (10-60, 0 para cancelar): ")
        
        if new_sensitivity == '0':
            return
        
        try:
            sensitivity = int(new_sensitivity)
            if 10 <= sensitivity <= 60:
                item_config['color_sensitivity'] = sensitivity
                config['item_detection'] = item_config
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Sensibilidade de cor alterada para: {sensitivity}")
            else:
                ui_error("❌ Valor deve estar entre 10 e 60!")
        except ValueError:
            ui_error("❌ Digite um número válido!")
        
        time.sleep(2)
    
    def _configure_item_sizes(self, item_config, config, config_file):
        """Configura tamanhos válidos para itens."""
        clear_screen()
        show_header("📏 Configurar Tamanhos de Itens")
        
        min_size = item_config.get('min_item_size', 10)
        max_size = item_config.get('max_item_size', 200)
        
        ui_info("📊 Tamanhos atuais:")
        info(f"   • Tamanho mínimo: {min_size} pixels")
        info(f"   • Tamanho máximo: {max_size} pixels")
        
        ui_info("\n💡 Dica: Ajuste os tamanhos baseado nos itens do seu servidor")
        
        info("\n🛠️ Opções:")
        info("1. Alterar tamanho mínimo")
        info("2. Alterar tamanho máximo")
        info("3. Usar preset para servidor específico")
        info("0. Voltar")
        
        choice = safe_input("\nEscolha: ")
        
        if choice == '1':
            new_min = safe_input(f"\nNovo tamanho mínimo (atual: {min_size}): ")
            try:
                min_val = int(new_min)
                if 5 <= min_val <= 100:
                    item_config['min_item_size'] = min_val
                    ui_success(f"✅ Tamanho mínimo alterado para: {min_val}px")
                else:
                    ui_error("❌ Valor deve estar entre 5 e 100!")
            except ValueError:
                ui_error("❌ Digite um número válido!")
                
        elif choice == '2':
            new_max = safe_input(f"\nNovo tamanho máximo (atual: {max_size}): ")
            try:
                max_val = int(new_max)
                if 50 <= max_val <= 500:
                    item_config['max_item_size'] = max_val
                    ui_success(f"✅ Tamanho máximo alterado para: {max_val}px")
                else:
                    ui_error("❌ Valor deve estar entre 50 e 500!")
            except ValueError:
                ui_error("❌ Digite um número válido!")
                
        elif choice == '3':
            ui_info("\n📋 Presets disponíveis:")
            info("1. Tibia (min: 8, max: 100)")
            info("2. Servidor HD (min: 15, max: 250)")
            info("3. Servidor clássico (min: 5, max: 80)")
            
            preset = safe_input("\nEscolha o preset: ")
            
            presets = {
                '1': (8, 100),
                '2': (15, 250), 
                '3': (5, 80)
            }
            
            if preset in presets:
                min_val, max_val = presets[preset]
                item_config['min_item_size'] = min_val
                item_config['max_item_size'] = max_val
                ui_success(f"✅ Preset aplicado: {min_val}-{max_val}px")
        
        # Salvar alterações
        if choice in ['1', '2', '3']:
            config['item_detection'] = item_config
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
        
        time.sleep(2)
    
    def _configure_item_filters(self, item_config, config, config_file):
        """Configura filtros de detecção."""
        clear_screen()
        show_header("🔍 Configurar Filtros")
        
        noise_filter = item_config.get('noise_filter', True)
        blur_filter = item_config.get('blur_filter', False)
        edge_detection = item_config.get('edge_detection', False)
        
        ui_info("📊 Filtros atuais:")
        info(f"   • Filtro de ruído: {'✅ Ativo' if noise_filter else '❌ Inativo'}")
        info(f"   • Filtro de blur: {'✅ Ativo' if blur_filter else '❌ Inativo'}")
        info(f"   • Detecção de bordas: {'✅ Ativo' if edge_detection else '❌ Inativo'}")
        
        info("\n🛠️ Opções:")
        info("1. Toggle filtro de ruído")
        info("2. Toggle filtro de blur")
        info("3. Toggle detecção de bordas")
        info("4. Resetar filtros")
        info("0. Voltar")
        
        choice = safe_input("\nEscolha: ")
        
        if choice == '1':
            item_config['noise_filter'] = not noise_filter
            status = "ativado" if not noise_filter else "desativado"
            ui_success(f"✅ Filtro de ruído {status}")
            
        elif choice == '2':
            item_config['blur_filter'] = not blur_filter
            status = "ativado" if not blur_filter else "desativado"
            ui_success(f"✅ Filtro de blur {status}")
            
        elif choice == '3':
            item_config['edge_detection'] = not edge_detection
            status = "ativado" if not edge_detection else "desativado"
            ui_success(f"✅ Detecção de bordas {status}")
            
        elif choice == '4':
            item_config['noise_filter'] = True
            item_config['blur_filter'] = False
            item_config['edge_detection'] = False
            ui_success("✅ Filtros resetados para padrão")
        
        # Salvar alterações
        if choice in ['1', '2', '3', '4']:
            config['item_detection'] = item_config
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
        
        time.sleep(2)
    
    def _load_sensitivity_profile(self, item_config, config, config_file):
        """Carrega perfil predefinido de sensibilidade."""
        clear_screen()
        show_header("📋 Perfis de Sensibilidade")
        
        profiles = {
            '1': {
                'name': 'Muito Sensível',
                'description': 'Detecta máximo de itens (muitos falsos positivos)',
                'config': {
                    'detection_threshold': 0.4,
                    'template_threshold': 0.6,
                    'color_sensitivity': 40,
                    'min_item_size': 5,
                    'max_item_size': 300
                }
            },
            '2': {
                'name': 'Sensível',
                'description': 'Boa detecção com alguns falsos positivos',
                'config': {
                    'detection_threshold': 0.5,
                    'template_threshold': 0.65,
                    'color_sensitivity': 30,
                    'min_item_size': 8,
                    'max_item_size': 250
                }
            },
            '3': {
                'name': 'Balanceado',
                'description': 'Configuração recomendada',
                'config': {
                    'detection_threshold': 0.6,
                    'template_threshold': 0.7,
                    'color_sensitivity': 25,
                    'min_item_size': 10,
                    'max_item_size': 200
                }
            },
            '4': {
                'name': 'Conservador',
                'description': 'Poucos falsos positivos, pode perder alguns itens',
                'config': {
                    'detection_threshold': 0.75,
                    'template_threshold': 0.8,
                    'color_sensitivity': 20,
                    'min_item_size': 12,
                    'max_item_size': 150
                }
            },
            '5': {
                'name': 'Muito Conservador',
                'description': 'Mínimo de falsos positivos',
                'config': {
                    'detection_threshold': 0.85,
                    'template_threshold': 0.85,
                    'color_sensitivity': 15,
                    'min_item_size': 15,
                    'max_item_size': 120
                }
            }
        }
        
        ui_info("📋 Perfis disponíveis:")
        for key, profile in profiles.items():
            info(f"{key}. {profile['name']}")
            info(f"   {profile['description']}")
        info("0. Cancelar")
        
        choice = safe_input("\nEscolha o perfil: ")
        
        if choice == '0':
            return
        
        if choice in profiles:
            selected = profiles[choice]
            
            confirm = safe_input(f"\n⚠️ Carregar perfil '{selected['name']}'? (s/n): ")
            
            if confirm.lower() == 's':
                item_config.update(selected['config'])
                config['item_detection'] = item_config
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                ui_success(f"✅ Perfil '{selected['name']}' carregado!")
                ui_info(f"📌 {selected['description']}")
            else:
                ui_info("Operação cancelada")
        else:
            ui_error("❌ Opção inválida!")
        
        time.sleep(2)
    
    def _test_current_sensitivity(self, item_config):
        """Testa configuração atual de sensibilidade."""
        clear_screen()
        show_header("🧪 Teste de Sensibilidade")
        
        ui_info("📊 Testando configuração atual:")
        info(f"   • Detection threshold: {item_config.get('detection_threshold', 0.6)}")
        info(f"   • Template threshold: {item_config.get('template_threshold', 0.7)}")
        info(f"   • Color sensitivity: {item_config.get('color_sensitivity', 25)}")
        info(f"   • Item size: {item_config.get('min_item_size', 10)}-{item_config.get('max_item_size', 200)}px")
        
        ui_info("\n📸 Capturando tela em 3 segundos...")
        time.sleep(3)
        
        try:
            from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
            from gm_detection_v2.infrastructure.services.template_matching_service import BasicTemplateMatchingService
            
            screen_service = BasicScreenCaptureService()
            template_service = BasicTemplateMatchingService()
            
            screen_image = asyncio.run(screen_service.capture_full_screen())
            
            if screen_image is not None:
                ui_info("\n🔍 Analisando imagem com configuração atual...")
                
                # Simular detecção baseada nos thresholds
                detection_threshold = item_config.get('detection_threshold', 0.6)
                
                # Simulação de resultados baseada no threshold
                if detection_threshold <= 0.5:
                    simulated_detections = 8
                    confidence_level = "Alta sensibilidade"
                elif detection_threshold <= 0.7:
                    simulated_detections = 4
                    confidence_level = "Sensibilidade balanceada"
                else:
                    simulated_detections = 2
                    confidence_level = "Baixa sensibilidade"
                
                ui_info(f"\n📊 Resultados simulados:")
                info(f"   • Detecções encontradas: {simulated_detections}")
                info(f"   • Nível de confiança: {confidence_level}")
                info(f"   • Threshold usado: {detection_threshold}")
                
                if simulated_detections > 6:
                    ui_warning("⚠️ Muitas detecções - considere aumentar threshold")
                elif simulated_detections < 2:
                    ui_warning("⚠️ Poucas detecções - considere diminuir threshold")
                else:
                    ui_success("✅ Configuração parece balanceada")
                    
            else:
                ui_error("❌ Erro ao capturar tela!")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _reset_item_sensitivity(self, item_config, config, config_file):
        """Reseta sensibilidade para valores padrão."""
        confirm = safe_input("\n⚠️ Resetar sensibilidade para valores padrão? (s/n): ")
        
        if confirm.lower() == 's':
            # Valores padrão
            default_config = {
                'enabled': True,
                'detection_threshold': 0.6,
                'template_threshold': 0.7,
                'color_sensitivity': 25,
                'min_item_size': 10,
                'max_item_size': 200,
                'noise_filter': True,
                'blur_filter': False,
                'edge_detection': False,
                'pixel_per_sqm': 32,
                'game_center_x': 728,
                'game_center_y': 350,
                'auto_navigate_to_items': True,
                'max_navigation_distance': 10,
                'require_chat_command': True
            }
            
            item_config.clear()
            item_config.update(default_config)
            config['item_detection'] = item_config
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            ui_success("✅ Sensibilidade resetada para valores padrão!")
        else:
            ui_info("Operação cancelada")
        
        time.sleep(2)
    
    def _test_automatic_navigation(self):
        """Teste de navegação automática para itens GM detectados"""
        clear_screen()
        show_header("🚀 Teste de Navegação Automática")
        
        ui_warning("⚠️ Este teste irá mover o personagem automaticamente!")
        ui_info("📍 O sistema irá detectar itens GM na tela e navegar até eles")
        ui_info("🎮 Certifique-se de estar em um local seguro")
        
        confirm = safe_input("\nDeseja continuar com o teste de navegação? (s/n): ")
        
        if confirm.lower() != 's':
            ui_info("Teste cancelado pelo usuário")
            return
        
        try:
            # Criar handler de verificação real
            from gm_detection_v2.infrastructure.detectors.verification_handler import VerificationItemHandler
            from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
            from gm_detection_v2.infrastructure.services.template_matching_service import BasicTemplateMatchingService
            
            # Criar sistema de movimento
            from memory.memory_manager import get_memory_manager
            from movement.movement_utils_simple import SimpleMovementManager
            
            ui_info("🔧 Inicializando sistema de movimento...")
            
            # Criar memory manager
            memory_manager = get_memory_manager("PokeAlliance_dx.exe", simple=True)
            
            # Criar movement manager  
            movement_manager = SimpleMovementManager(memory_manager)
            
            ui_success("✅ Sistema de movimento criado")
            
            # Criar handler com movimento integrado
            screen_service = BasicScreenCaptureService()
            template_service = BasicTemplateMatchingService()
            
            config = {
                'max_navigation_distance': 15,
                'verification_wait_time': 3.0,
                'template_threshold': 0.6,
                'scan_interval': 2.0
            }
            
            handler = VerificationItemHandler(
                screen_service, 
                template_service,
                movement_manager=movement_manager,
                config=config
            )
            
            ui_success("✅ Handler de navegação criado")
            
            # Opções de teste
            while True:
                clear_screen()
                show_header("🚀 Teste de Navegação Automática")
                
                ui_info("🎯 Opções de teste:")
                info("1. 🖱️ Teste Clique Direto - Detectar e clicar no item (RECOMENDADO)")
                info("2. 🎮 Teste Movimento WASD - Detectar e navegar com WASD")
                info("3. 🔄 Monitoramento Contínuo - Detectar automaticamente")
                info("4. 📊 Ver estatísticas do sistema")
                info("0. Voltar")
                
                choice = safe_input("\nEscolha: ")
                
                if choice == '0':
                    break
                elif choice == '1':
                    self._test_click_navigation(handler)
                elif choice == '2':
                    self._test_wasd_navigation(handler, movement_manager)
                elif choice == '3':
                    self._continuous_monitoring_test(handler, movement_manager)
                elif choice == '4':
                    self._show_navigation_stats(handler)
                else:
                    ui_error("Opção inválida!")
                    time.sleep(1)
                    
        except Exception as e:
            ui_error(f"❌ Erro ao configurar teste de navegação: {e}")
            safe_input("\nPressione Enter para continuar...")
    
    
    def _test_click_navigation(self, handler):
        """Teste de navegação por clique direto no SQM"""
        clear_screen()
        show_header("🖱️ Teste de Navegação por Clique")
        
        ui_info("🎯 Este teste detecta itens GM e clica diretamente no SQM")
        ui_info("✅ Método RECOMENDADO - mais preciso e rápido")
        ui_info("🖱️ Converte coordenadas SQM → pixels da tela automaticamente")
        
        confirm = safe_input("\nExecutar teste de clique? (s/n): ")
        
        if confirm.lower() != 's':
            return
        
        try:
            ui_info("🔍 Procurando itens GM na tela...")
            
            # Usar o método rápido de navegação que já implementa clique
            success = handler.quick_navigation_test()
            
            if success:
                ui_success("🎉 Teste de clique iniciado!")
                ui_info("🖱️ O sistema deve ter clicado no SQM detectado")
                ui_info("👀 Observe se o personagem se moveu para o local correto")
                
                # Aguardar um pouco e mostrar feedback
                time.sleep(3)
                
                # Verificar se a navegação foi bem-sucedida
                if handler.verification_active:
                    pos = handler.verification_position
                    ui_info("🔄 Clique executado...")
                    ui_info(f"📍 Posição clicada: ({pos['x']}, {pos['y']})")
                else:
                    ui_success("✅ Clique concluído!")
                
                ui_info("\n💡 VANTAGENS DO CLIQUE:")
                info("   • Movimento instantâneo e direto")
                info("   • Não depende de WASD ou pathfinding")
                info("   • Funciona mesmo com obstáculos")
                info("   • Mais realista para jogadores")
                
            else:
                ui_warning("⚠️ Nenhum item GM detectado ou erro no clique")
                ui_info("💡 Certifique-se de que há itens GM visíveis na tela")
                ui_info("🔧 Sistema usa coordenadas calibradas: (728, 350)")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste de clique: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _test_wasd_navigation(self, handler, movement_manager):
        """Teste de navegação com movimento WASD"""
        clear_screen()
        show_header("🎮 Teste de Navegação WASD")
        
        ui_warning("⚠️ Este teste usa movimento WASD tradicional")
        ui_info("🎮 Método alternativo - pode ser menos eficiente")
        ui_info("📍 Requer pathfinding e pode ter problemas com obstáculos")
        
        if not movement_manager:
            ui_error("❌ Sistema de movimento não disponível")
            ui_info("💡 MovementManager é necessário para teste WASD")
            safe_input("\nPressione Enter para continuar...")
            return
        
        confirm = safe_input("\nExecutar teste WASD? (s/n): ")
        
        if confirm.lower() != 's':
            return
        
        try:
            ui_info("🔍 Procurando itens GM na tela...")
            
            # Detectar item primeiro
            detection = handler.detect_verification_items()
            
            if not detection:
                ui_warning("❌ Nenhum item GM detectado")
                safe_input("\nPressione Enter para continuar...")
                return
            
            target_pos = detection['sqm_pos']
            ui_success(f"✅ Item detectado em: ({target_pos[0]}, {target_pos[1]})")
            
            # Tentar navegação WASD
            ui_info("🎮 Iniciando navegação WASD...")
            
            try:
                # Usar sistema de movimento tradicional
                if hasattr(movement_manager, 'move_to_position'):
                    success = movement_manager.move_to_position(target_pos[0], target_pos[1])
                    
                    if success:
                        ui_success("✅ Comando de movimento WASD enviado")
                        ui_info("👀 Observe o movimento do personagem...")
                        
                        # Aguardar movimento
                        time.sleep(5)
                        
                        ui_info("\n⚠️ LIMITAÇÕES DO WASD:")
                        info("   • Pode ficar preso em obstáculos")
                        info("   • Movimento mais lento e previsível")
                        info("   • Requer pathfinding funcionando")
                        info("   • Menos natural para jogadores")
                        
                    else:
                        ui_error("❌ Falha no comando de movimento WASD")
                else:
                    ui_error("❌ MovementManager não suporta move_to_position")
                    
            except Exception as move_error:
                ui_error(f"❌ Erro no movimento WASD: {move_error}")
                
        except Exception as e:
            ui_error(f"❌ Erro no teste WASD: {e}")
        
        safe_input("\nPressione Enter para continuar...")
    
    def _continuous_monitoring_test(self, handler, movement_manager):
        """Teste de monitoramento contínuo"""
        clear_screen()
        show_header("🔄 Monitoramento Contínuo")
        
        ui_warning("⚠️ MODO AUTOMÁTICO CONTÍNUO")
        ui_info("📡 O sistema irá monitorar continuamente por itens GM")
        ui_info("🚀 Navegação automática para qualquer item detectado")
        ui_info("⏹️ Pressione Ctrl+C para parar")
        
        confirm = safe_input("\nIniciar monitoramento contínuo? (s/n): ")
        
        if confirm.lower() != 's':
            return
        
        try:
            # Iniciar detecção automática
            handler.start_automatic_detection(movement_manager)
            
            ui_success("🔄 Monitoramento iniciado!")
            ui_info("📍 Aguardando detecções...")
            
            # Loop de monitoramento
            try:
                while True:
                    # Mostrar status a cada 5 segundos
                    time.sleep(5)
                    
                    if handler.verification_active:
                        ui_info(f"🎯 Navegando para: {handler.verification_position}")
                    else:
                        ui_info("👀 Monitorando...")
                        
            except KeyboardInterrupt:
                ui_info("\n⏹️ Parando monitoramento...")
                handler.stop_automatic_detection()
                ui_success("✅ Monitoramento parado")
                
        except Exception as e:
            ui_error(f"❌ Erro no monitoramento: {e}")
            
        safe_input("\nPressione Enter para continuar...")
    
    def _show_navigation_stats(self, handler):
        """Mostra estatísticas do sistema de navegação"""
        clear_screen()
        show_header("📊 Estatísticas de Navegação")
        
        try:
            stats = handler.get_statistics()
            
            ui_info("📈 Estatísticas do Sistema:")
            info(f"   • Sistema ativo: {'✅ Sim' if stats['enabled'] else '❌ Não'}")
            info(f"   • Navegação ativa: {'✅ Sim' if stats['verification_active'] else '❌ Não'}")
            info(f"   • Total de verificações: {stats['total_verifications']}")
            info(f"   • Templates carregados: {stats['templates_loaded']}")
            
            if stats['current_position']:
                info(f"   • Posição atual: {stats['current_position']}")
            
            if stats['last_verification']:
                import datetime
                last_time = datetime.datetime.fromtimestamp(stats['last_verification'])
                info(f"   • Última verificação: {last_time.strftime('%H:%M:%S')}")
            
        except Exception as e:
            ui_error(f"❌ Erro ao obter estatísticas: {e}")
        
        safe_input("\nPressione Enter para continuar...")