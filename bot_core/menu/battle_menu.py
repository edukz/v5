"""
Menu do Sistema de Batalha Automática
====================================

Interface visual completa para configuração e controle do sistema de batalha.
Oferece acesso a todas as funcionalidades através de menus intuitivos.

Funcionalidades:
- Captura de templates drag-and-slide
- Configuração de região de detecção
- Configuração de hotkeys e timings
- Controle do sistema (ativar/desativar)
- Status e estatísticas em tempo real
- Diagnóstico do sistema
"""

import time
from typing import Optional
from bot_core.menu.base_menu import BaseMenu
from bot_core.controllers.battle_controller import BattleController
from utils.safe_input import safe_input
from utils.ui_logger import (
    error, header, info,
    loading, menu_title, progress,
    separator, status_line, success,
    warning
)


class BattleMenu(BaseMenu):
    """Menu para configuração e controle do sistema de batalha."""
    
    def __init__(self):
        super().__init__("⚔️ SISTEMA DE BATALHA AUTOMÁTICA")
        self.controller = BattleController()
        self._last_status_update = 0
        self._status_cache = None
        
    def _setup_options(self):
        """Configura as opções do menu."""
        self.add_option('1', '📸 Capturar Templates', self._capture_templates)
        self.add_option('2', '🎯 Configurar Região de Detecção', self._configure_detection_region)
        self.add_option('3', '🎮 Configurar Hotkeys', self._configure_hotkeys)
        self.add_option('4', '⏱️ Configurar Timings', self._configure_timings)
        self.add_option('5', '🔧 Configurações Avançadas', self._advanced_settings)
        self.add_option('6', '▶️ Ativar Sistema', self._enable_system)
        self.add_option('7', '⏸️ Desativar Sistema', self._disable_system)
        self.add_option('8', '📊 Status e Estatísticas', self._show_status)
        self.add_option('9', '🏥 Diagnóstico do Sistema', self._run_diagnostic)
        self.add_option('t', '🧪 Modo Teste (30s)', self._test_mode)
        self.add_option('0', '↩️ Voltar', lambda: False)
    
    def display_header(self):
        """Exibe o cabeçalho do menu com status atual."""
        super().display_header()
        
        # Cache de status para performance
        current_time = time.time()
        if current_time - self._last_status_update > 2.0:  # Atualizar a cada 2s
            self._status_cache = self.controller.get_full_status()
            self._last_status_update = current_time
        
        if self._status_cache:
            self._display_status_summary(self._status_cache)
    
    def _display_status_summary(self, status):
        """Exibe resumo do status atual."""
        menu_title("STATUS ATUAL", "📊")
        
        # Estado principal
        state = status['current_state']
        enabled = "✅ ATIVADO" if status['enabled'] else "❌ DESATIVADO"
        status_line("Estado", f"{state} | {enabled}", "🔄")
        
        # Templates
        templates_count = status['controller_info']['templates_count']
        templates_status = "✅" if templates_count > 0 else "⚠️"
        status_line("Templates", f"{templates_status} {templates_count} disponíveis", "📸")
        
        # Região de detecção
        region = status['config']['detection_region']
        status_line("Região", f"{region[0]}x{region[1]} ({region[2]}x{region[3]})", "🎯")
        
        # Pokémon threshold
        threshold = status['config']['min_pokemon_threshold']
        status_line("Threshold", f"{threshold} Pokémon mínimos", "🐉")
        
        # Hotkeys
        attack_keys = ", ".join(status['config']['attack_keys'])
        support_keys = ", ".join(status['config']['support_keys'])
        status_line("Hotkeys", f"[{attack_keys}] + [{support_keys}]", "🎮")
        
        # Estatísticas se sistema estiver ativo
        if status['enabled']:
            stats = status['stats']
            battle_info = f"{stats['battles_completed']}/{stats['battles_started']} ({stats['success_rate']:.1f}%)"
            status_line("Batalhas", battle_info, "⚔️")
            
            # Detecção atual
            if 'current_detection' in status:
                detection = status['current_detection']
                info(f"👁️ Detecção: {detection['pokemon_count']} Pokémon (conf: {detection['confidence_avg']:.2f})")
        
        separator("-", 50)
    
    def _capture_templates(self):
        """Menu de captura de templates."""
        while True:
            self.clear_screen()
            info(f"📸 CAPTURA DE TEMPLATES POKÉMON")
            separator("=", 60)
            
            # Listar templates existentes
            templates = self.controller.list_templates()
            
            if templates:
                info("\n📂 Templates Existentes:")
                for i, template in enumerate(templates, 1):
                    # Ajuste de limiar mais realista para templates pequenos de Pokémon
                    quality_score = template.get('quality_score', 0)
                    if quality_score > 0.5:
                        quality_icon = "✅"
                    elif quality_score > 0.2:
                        quality_icon = "🟡"  # Qualidade mediana
                    else:
                        quality_icon = "⚠️"
                    size = template.get('dimensions', {})
                    size_str = f"{size.get('width', '?')}x{size.get('height', '?')}" if size else "?"
                    info(f"  {i:2d}. {quality_icon} {template['name']:<20} ({size_str})")
            else:
                info("\n⚠️ Nenhum template encontrado!")
                info("   Capture pelo menos um template antes de ativar o sistema.")
            
            info("\n📋 OPÇÕES:")
            info("  [1] 🆕 Capturar Novo Template (Drag-and-Slide)")
            info("  [2] 🗑️ Deletar Template")
            info("  [3] 📄 Detalhes do Template")
            info("  [0] ↩️ Voltar")
            
            choice = safe_input("\n👉 Escolha uma opção: ").strip()
            
            if choice == '1':
                self._capture_new_template()
            elif choice == '2' and templates:
                self._delete_template(templates)
            elif choice == '3' and templates:
                self._show_template_details(templates)
            elif choice == '0':
                break
            else:
                self.show_message("❌ Opção inválida!", 1.5)
    
    def _capture_new_template(self):
        """Inicia captura de novo template."""
        info("\n🎯 INICIALIZANDO CAPTURA DE TEMPLATE")
        separator("-", 40)
        info("📋 INSTRUÇÕES:")
        info("  1. Posicione Pokémon na tela do jogo")
        info("  2. Uma interface fullscreen será aberta")
        info("  3. Arraste sobre o Pokémon que deseja capturar")
        info("  4. Pressione ENTER para confirmar ou ESC para cancelar")
        info("  5. Digite um nome para o template")
        info("\n💡 DICAS:")
        info("  • Selecione apenas o Pokémon, evite background")
        info("  • Quanto melhor a seleção, melhor a detecção")
        info("  • Templates são gerados automaticamente em múltiplas escalas")
        
        if not self.confirm_action("\nIniciar captura de template?"):
            return
        
        info("\n🚀 Iniciando interface de captura...")
        info("   (Se a interface não aparecer, verifique se o jogo está visível)")
        
        try:
            template_path = self.controller.start_template_capture()
            
            if template_path:
                template_name = template_path.split('/')[-1].replace('.png', '')
                self.show_message(f"✅ Template '{template_name}' capturado com sucesso!", 3)
                
                # Perguntar se quer capturar outro
                if self.confirm_action("Capturar outro template?"):
                    self._capture_new_template()
            else:
                self.show_message("❌ Captura cancelada ou falhou", 2)
                
        except Exception as e:
            self.show_message(f"❌ Erro durante captura: {e}", 3)
    
    def _delete_template(self, templates):
        """Deleta um template existente."""
        info("\n🗑️ DELETAR TEMPLATE")
        separator("-", 30)
        
        try:
            index = int(safe_input("Digite o número do template para deletar: ")) - 1
            
            if 0 <= index < len(templates):
                template = templates[index]
                template_name = template['name']
                
                if self.confirm_action(f"Deletar template '{template_name}'?"):
                    if self.controller.delete_template(template_name):
                        self.show_message(f"✅ Template '{template_name}' deletado!", 2)
                    else:
                        self.show_message(f"❌ Erro ao deletar template '{template_name}'", 2)
            else:
                self.show_message("❌ Número inválido!", 1.5)
                
        except ValueError:
            self.show_message("❌ Digite um número válido!", 1.5)
    
    def _show_template_details(self, templates):
        """Mostra detalhes de um template."""
        info("\n📄 DETALHES DO TEMPLATE")
        separator("-", 35)
        
        try:
            index = int(safe_input("Digite o número do template: ")) - 1
            
            if 0 <= index < len(templates):
                template = templates[index]
                
                info(f"\n📸 Template: {template['name']}")
                info(f"📏 Dimensões: {template.get('dimensions', {}).get('width', '?')}x{template.get('dimensions', {}).get('height', '?')}")
                info(f"⭐ Qualidade: {template.get('quality_score', 0):.2f}")
                info(f"🎯 Threshold Recomendado: {template.get('recommended_threshold', 0.75):.2f}")
                info(f"🔍 Features Detectadas: {template.get('features_count', 0)}")
                info(f"📊 Contraste: {template.get('contrast', 0):.1f}")
                info(f"📅 Criado: {template.get('created_at', 'Desconhecido')}")
                
                input("\nPressione Enter para continuar...")
            else:
                self.show_message("❌ Número inválido!", 1.5)
                
        except ValueError:
            self.show_message("❌ Digite um número válido!", 1.5)
    
    def _configure_detection_region(self):
        """Configura região de detecção."""
        info("\n🎯 CONFIGURAR REGIÃO DE DETECÇÃO")
        separator("=", 50)
        
        current_region = self.controller.config.detection_region
        info(f"📍 Região atual: x={current_region[0]}, y={current_region[1]}, ")
        info(f"                 largura={current_region[2]}, altura={current_region[3]}")
        
        info("\n📋 OPÇÕES:")
        info("  [1] 🖱️ Selecionar Região Visualmente (Recomendado)")
        info("  [2] ⌨️ Inserir Coordenadas Manualmente")
        info("  [3] 📏 Testar Região Atual")
        info("  [0] ↩️ Voltar")
        
        choice = safe_input("\n👉 Escolha uma opção: ").strip()
        
        if choice == '1':
            self._select_region_visually()
        elif choice == '2':
            self._enter_region_manually()
        elif choice == '3':
            self._test_current_region()
        elif choice != '0':
            self.show_message("❌ Opção inválida!", 1.5)
    
    def _select_region_visually(self):
        """Seleção visual de região (similar ao drag-and-slide)."""
        info("\n🖱️ SELEÇÃO VISUAL DE REGIÃO")
        separator("-", 40)
        info("📋 INSTRUÇÕES:")
        info("  • Uma interface será aberta sobre a tela")
        info("  • Arraste para selecionar a área onde os Pokémon aparecem")
        info("  • Normalmente é a área ao redor do personagem")
        info("  • Evite áreas com interface do jogo")
        
        if not self.confirm_action("Iniciar seleção visual?"):
            return
        
        # Implementar seletor visual de região
        try:
            self._open_visual_selector()
        except Exception as e:
            error(f"❌ Erro no seletor visual: {e}")
            info(f"🔧 Usando entrada manual como alternativa...")
            time.sleep(2)
            self._enter_region_manually()
    
    def _enter_region_manually(self):
        """Entrada manual de coordenadas."""
        info("\n⌨️ ENTRADA MANUAL DE COORDENADAS")
        separator("-", 45)
        
        try:
            info("💡 Dica: Use ferramentas como Window Spy para encontrar coordenadas")
            
            x = int(safe_input("📍 X (posição horizontal): "))
            y = int(safe_input("📍 Y (posição vertical): "))
            width = int(safe_input("📏 Largura: "))
            height = int(safe_input("📏 Altura: "))
            
            if width <= 0 or height <= 0:
                self.show_message("❌ Largura e altura devem ser positivos!", 2)
                return
            
            region = (x, y, width, height)
            info(f"\n📍 Nova região: {region}")
            
            if self.confirm_action("Salvar esta região?"):
                if self.controller.update_detection_region(region):
                    self.show_message("✅ Região de detecção atualizada!", 2)
                else:
                    self.show_message("❌ Erro ao atualizar região!", 2)
                    
        except ValueError:
            self.show_message("❌ Digite números válidos!", 2)
    
    def _test_current_region(self):
        """Testa a região atual de detecção."""
        info("\n📏 TESTANDO REGIÃO ATUAL")
        separator("-", 35)
        info(f"🔄 Capturando região e testando detecção...")
        
        try:
            # Capturar imagem da região
            image = self.controller.battle_system.detector.capture_screen_region()
            
            if image is None:
                self.show_message("❌ Erro ao capturar região!", 2)
                return
            
            # Executar detecção
            result = self.controller.battle_system.detector.detect_pokemon_in_image(image)
            
            info(f"\n📊 RESULTADO:")
            info(f"  🐉 Pokémon detectados: {result.pokemon_count}")
            info(f"  ⭐ Confiança média: {result.confidence_avg:.2f}")
            info(f"  ⏱️ Tempo de processamento: {result.processing_time:.3f}s")
            info(f"  📏 Região testada: {result.region_used}")
            
            if result.detections:
                info(f"\n🔍 DETECÇÕES INDIVIDUAIS:")
                for i, detection in enumerate(result.detections[:5], 1):  # Mostrar até 5
                    info(f"    {i}. {detection['template_name']} (conf: {detection['confidence']:.2f})")
                
                if len(result.detections) > 5:
                    info(f"    ... e mais {len(result.detections) - 5} detecções")
            
            if result.pokemon_count >= self.controller.config.min_pokemon_threshold:
                info(f"\n✅ Região OK! Quantidade suficiente para batalha.")
            else:
                info(f"\n⚠️ Poucos Pokémon detectados. Threshold atual: {self.controller.config.min_pokemon_threshold}")
            
            input("\nPressione Enter para continuar...")
            
        except Exception as e:
            self.show_message(f"❌ Erro durante teste: {e}", 3)
    
    def _configure_hotkeys(self):
        """Configura hotkeys de ataque e suporte."""
        info("\n🎮 CONFIGURAR HOTKEYS")
        separator("=", 40)
        
        config = self.controller.config
        info(f"⚔️ Hotkeys de Ataque: {', '.join(config.attack_keys)}")
        info(f"🛡️ Hotkeys de Suporte: {', '.join(config.support_keys)}")
        
        info("\n📋 OPÇÕES:")
        info("  [1] ⚔️ Configurar Teclas de Ataque")
        info("  [2] 🛡️ Configurar Teclas de Suporte")
        info("  [3] 🧪 Testar Sequência Atual")
        info("  [0] ↩️ Voltar")
        
        choice = safe_input("\n👉 Escolha uma opção: ").strip()
        
        if choice == '1':
            self._configure_attack_keys()
        elif choice == '2':
            self._configure_support_keys()
        elif choice == '3':
            self._test_hotkey_sequence()
        elif choice != '0':
            self.show_message("❌ Opção inválida!", 1.5)
    
    def _configure_attack_keys(self):
        """Configura teclas de ataque."""
        info("\n⚔️ CONFIGURAR TECLAS DE ATAQUE")
        separator("-", 40)
        
        current_keys = self.controller.config.attack_keys
        info(f"🎯 Teclas atuais: {', '.join(current_keys)}")
        info("\n💡 Exemplos: F1, F2, F3, F4, F5 ou 1, 2, 3, Q, E")
        
        keys_input = safe_input("\n📝 Digite as teclas separadas por vírgula: ").strip()
        
        if not keys_input:
            self.show_message("❌ Entrada vazia!", 1.5)
            return
        
        try:
            # Processar entrada
            new_keys = [key.strip().upper() for key in keys_input.split(',')]
            new_keys = [key for key in new_keys if key]  # Remover vazios
            
            if not new_keys:
                self.show_message("❌ Nenhuma tecla válida!", 1.5)
                return
            
            info(f"\n🎯 Novas teclas: {', '.join(new_keys)}")
            
            if self.confirm_action("Salvar estas teclas?"):
                if self.controller.update_attack_keys(new_keys):
                    self.show_message("✅ Teclas de ataque atualizadas!", 2)
                else:
                    self.show_message("❌ Erro ao atualizar teclas!", 2)
                    
        except Exception as e:
            self.show_message(f"❌ Erro: {e}", 2)
    
    def _configure_support_keys(self):
        """Configura teclas de suporte."""
        info("\n🛡️ CONFIGURAR TECLAS DE SUPORTE")
        separator("-", 40)
        
        current_keys = self.controller.config.support_keys
        info(f"🎯 Teclas atuais: {', '.join(current_keys)}")
        info("\n💡 Exemplos: space, ctrl, shift, T, R")
        
        keys_input = safe_input("\n📝 Digite as teclas separadas por vírgula: ").strip()
        
        if not keys_input:
            self.show_message("❌ Entrada vazia!", 1.5)
            return
        
        try:
            # Processar entrada
            new_keys = [key.strip().lower() for key in keys_input.split(',')]
            new_keys = [key for key in new_keys if key]  # Remover vazios
            
            if not new_keys:
                self.show_message("❌ Nenhuma tecla válida!", 1.5)
                return
            
            info(f"\n🎯 Novas teclas: {', '.join(new_keys)}")
            
            if self.confirm_action("Salvar estas teclas?"):
                if self.controller.update_support_keys(new_keys):
                    self.show_message("✅ Teclas de suporte atualizadas!", 2)
                else:
                    self.show_message("❌ Erro ao atualizar teclas!", 2)
                    
        except Exception as e:
            self.show_message(f"❌ Erro: {e}", 2)
    
    def _test_hotkey_sequence(self):
        """Testa a sequência atual de hotkeys."""
        info("\n🧪 TESTAR SEQUÊNCIA DE HOTKEYS")
        separator("-", 40)
        
        config = self.controller.config
        info(f"⚔️ Ataques: {', '.join(config.attack_keys)}")
        info(f"🛡️ Suporte: {', '.join(config.support_keys)}")
        info(f"⏱️ Intervalo entre ataques: {config.attack_interval}s")
        info(f"🔄 Delay entre ciclos: {config.cycle_delay}s")
        
        info("\n⚠️ ATENÇÃO: As teclas serão enviadas para o jogo!")
        
        if not self.confirm_action("Executar teste de 10 segundos?"):
            return
        
        try:
            info("\n🚀 Iniciando teste em 3 segundos...")
            time.sleep(3)
            
            # Ativar sistema temporariamente
            hotkey_stats_before = self.controller.get_hotkey_stats()
            
            self.controller.battle_system.hotkey_system.start_execution()
            
            info(f"🎮 Executando sequência... (10 segundos)")
            time.sleep(10)
            
            self.controller.battle_system.hotkey_system.stop_execution()
            
            # Mostrar estatísticas
            hotkey_stats_after = self.controller.get_hotkey_stats()
            
            keys_sent = hotkey_stats_after.get('total_keys_sent', 0) - hotkey_stats_before.get('total_keys_sent', 0)
            
            info(f"\n📊 RESULTADO DO TESTE:")
            info(f"  🎯 Teclas enviadas: {keys_sent}")
            info(f"  ⏱️ Duração: 10.0s")
            info(f"  📈 Teclas por segundo: {keys_sent / 10.0:.1f}")
            
            self.show_message("✅ Teste concluído!", 2)
            
        except Exception as e:
            self.controller.battle_system.hotkey_system.stop_execution()
            self.show_message(f"❌ Erro durante teste: {e}", 3)
    
    def _configure_timings(self):
        """Configura timings do sistema."""
        info("\n⏱️ CONFIGURAR TIMINGS")
        separator("=", 35)
        
        config = self.controller.config
        info(f"⚔️ Intervalo entre ataques: {config.attack_interval}s")
        info(f"🔄 Delay entre ciclos: {config.cycle_delay}s")
        info(f"⏳ Duração máxima de batalha: {config.max_battle_duration}s")
        
        info("\n📋 OPÇÕES:")
        info("  [1] ⚔️ Configurar Intervalo entre Ataques")
        info("  [2] 🔄 Configurar Delay entre Ciclos")
        info("  [3] ⏳ Configurar Duração Máxima")
        info("  [0] ↩️ Voltar")
        
        choice = safe_input("\n👉 Escolha uma opção: ").strip()
        
        if choice == '1':
            self._configure_attack_interval()
        elif choice == '2':
            self._configure_cycle_delay()
        elif choice == '3':
            self._configure_max_duration()
        elif choice != '0':
            self.show_message("❌ Opção inválida!", 1.5)
    
    def _configure_attack_interval(self):
        """Configura intervalo entre ataques."""
        try:
            current = self.controller.config.attack_interval
            info(f"\n⚔️ Intervalo atual: {current}s")
            info("💡 Recomendado: 0.5s - 1.5s")
            
            new_interval = float(safe_input("📝 Novo intervalo (segundos): "))
            
            if new_interval <= 0:
                self.show_message("❌ Intervalo deve ser positivo!", 2)
                return
            
            if self.controller.update_timings(new_interval, self.controller.config.cycle_delay):
                self.show_message(f"✅ Intervalo atualizado para {new_interval}s", 2)
            else:
                self.show_message("❌ Erro ao atualizar intervalo!", 2)
                
        except ValueError:
            self.show_message("❌ Digite um número válido!", 2)
    
    def _configure_cycle_delay(self):
        """Configura delay entre ciclos."""
        try:
            current = self.controller.config.cycle_delay
            info(f"\n🔄 Delay atual: {current}s")
            info("💡 Recomendado: 1.0s - 3.0s")
            
            new_delay = float(safe_input("📝 Novo delay (segundos): "))
            
            if new_delay < 0:
                self.show_message("❌ Delay deve ser positivo!", 2)
                return
            
            if self.controller.update_timings(self.controller.config.attack_interval, new_delay):
                self.show_message(f"✅ Delay atualizado para {new_delay}s", 2)
            else:
                self.show_message("❌ Erro ao atualizar delay!", 2)
                
        except ValueError:
            self.show_message("❌ Digite um número válido!", 2)
    
    def _configure_max_duration(self):
        """Configura duração máxima de batalha."""
        try:
            current = self.controller.config.max_battle_duration
            info(f"\n⏳ Duração máxima atual: {current}s ({current/60:.1f} minutos)")
            info("💡 Recomendado: 300s (5 minutos)")
            
            new_duration = float(safe_input("📝 Nova duração máxima (segundos): "))
            
            if new_duration <= 0:
                self.show_message("❌ Duração deve ser positiva!", 2)
                return
            
            self.controller.config.max_battle_duration = new_duration
            self.controller.battle_system.update_config(self.controller.config)
            self.controller.save_config()
            
            self.show_message(f"✅ Duração máxima atualizada para {new_duration}s", 2)
            
        except ValueError:
            self.show_message("❌ Digite um número válido!", 2)
    
    def _advanced_settings(self):
        """Menu de configurações avançadas."""
        info("\n🔧 CONFIGURAÇÕES AVANÇADAS")
        separator("=", 45)
        
        config = self.controller.config
        
        info(f"🐉 Threshold mínimo de Pokémon: {config.min_pokemon_threshold}")
        info(f"🎯 Pausar movimento durante batalha: {'✅ Sim' if config.pause_movement else '❌ Não'}")
        info(f"📸 Captura automática após batalha: {'✅ Sim' if config.auto_capture_after_battle else '❌ Não'}")
        info(f"⏱️ Delay para retomar movimento: {config.resume_delay}s")
        
        info("\n📋 OPÇÕES:")
        info("  [1] 🐉 Configurar Threshold de Pokémon")
        info("  [2] ⚙️ Configurar Integração com Movimento")
        info("  [3] 🎮 Configurar Modo Background")
        info("  [0] ↩️ Voltar")
        
        choice = safe_input("\n👉 Escolha uma opção: ").strip()
        
        if choice == '1':
            self._configure_pokemon_threshold()
        elif choice == '2':
            self._configure_movement_integration()
        elif choice == '3':
            self._configure_background_mode()
        elif choice != '0':
            self.show_message("❌ Opção inválida!", 1.5)
    
    def _configure_pokemon_threshold(self):
        """Configura threshold de Pokémon."""
        try:
            current = self.controller.config.min_pokemon_threshold
            info(f"\n🐉 Threshold atual: {current} Pokémon")
            info("💡 Quando detectar esta quantidade ou mais, a batalha inicia")
            info("💡 Recomendado: 5-15 dependendo da área")
            
            new_threshold = int(safe_input("📝 Novo threshold: "))
            
            if new_threshold <= 0:
                self.show_message("❌ Threshold deve ser positivo!", 2)
                return
            
            if self.controller.update_pokemon_thresholds(new_threshold):
                self.show_message(f"✅ Threshold atualizado para {new_threshold}", 2)
            else:
                self.show_message("❌ Erro ao atualizar threshold!", 2)
                
        except ValueError:
            self.show_message("❌ Digite um número válido!", 2)
    
    def _configure_movement_integration(self):
        """Configura integração com movimento."""
        info("\n⚙️ INTEGRAÇÃO COM MOVIMENTO")
        separator("-", 35)
        
        config = self.controller.config
        
        info(f"🎯 Pausar movimento: {'✅ Ativado' if config.pause_movement else '❌ Desativado'}")
        info(f"📸 Captura automática: {'✅ Ativado' if config.auto_capture_after_battle else '❌ Desativado'}")
        info(f"⏱️ Delay para retomar: {config.resume_delay}s")
        
        info("\n📋 CONFIGURAR:")
        
        # Pausar movimento
        pause_choice = safe_input("Pausar movimento durante batalha? (s/n): ").strip().lower()
        pause_movement = pause_choice in ['s', 'sim', 'y', 'yes']
        
        # Captura automática
        capture_choice = safe_input("Captura automática após batalha? (s/n): ").strip().lower()
        auto_capture = capture_choice in ['s', 'sim', 'y', 'yes']
        
        # Delay
        try:
            resume_delay = float(safe_input(f"Delay para retomar movimento (atual: {config.resume_delay}s): ") or config.resume_delay)
        except ValueError:
            resume_delay = config.resume_delay
        
        if self.controller.update_integration_settings(pause_movement, auto_capture, resume_delay):
            self.show_message("✅ Configurações de integração atualizadas!", 2)
        else:
            self.show_message("❌ Erro ao atualizar configurações!", 2)
    
    def _configure_background_mode(self):
        """Configura modo background."""
        info("\n🎮 MODO BACKGROUND")
        separator("-", 25)
        info("💡 No modo background, as hotkeys funcionam mesmo")
        info("   quando o jogo não está em foco na tela.")
        
        info("\n📋 OPÇÕES:")
        info("  [1] ✅ Ativar Modo Background")
        info("  [2] ❌ Desativar Modo Background")
        info("  [0] ↩️ Voltar")
        
        choice = safe_input("\n👉 Escolha uma opção: ").strip()
        
        if choice == '1':
            window_title = safe_input("🪟 Título da janela do jogo (PokeAlliance): ").strip() or "PokeAlliance"
            if self.controller.enable_background_mode(window_title):
                self.show_message(f"✅ Modo background ativado para '{window_title}'", 2)
            else:
                self.show_message("❌ Erro ao ativar modo background!", 2)
        elif choice == '2':
            if self.controller.disable_background_mode():
                self.show_message("✅ Modo background desativado", 2)
            else:
                self.show_message("❌ Erro ao desativar modo background!", 2)
        elif choice != '0':
            self.show_message("❌ Opção inválida!", 1.5)
    
    def _enable_system(self):
        """Ativa o sistema de batalha."""
        if self.controller.is_enabled():
            self.show_message("⚠️ Sistema já está ativado!", 2)
            return
        
        # Verificar pré-requisitos
        templates = self.controller.list_templates()
        if not templates:
            self.show_message("❌ Capture pelo menos um template antes de ativar!", 3)
            return
        
        info("\n▶️ ATIVAR SISTEMA DE BATALHA")
        separator("-", 40)
        info(f"📸 Templates: {len(templates)} disponíveis")
        info(f"🎯 Região: {self.controller.config.detection_region}")
        info(f"🐉 Threshold: {self.controller.config.min_pokemon_threshold}")
        info(f"🎮 Hotkeys: {', '.join(self.controller.config.attack_keys)}")
        
        if not self.confirm_action("Ativar sistema de batalha?"):
            return
        
        if self.controller.enable_battle_system():
            self.show_message("✅ Sistema de batalha ATIVADO!", 3)
            self.show_message("🔄 O sistema está monitorando Pokémon...", 2)
        else:
            self.show_message("❌ Erro ao ativar sistema!", 2)
    
    def _disable_system(self):
        """Desativa o sistema de batalha."""
        if not self.controller.is_enabled():
            self.show_message("⚠️ Sistema já está desativado!", 2)
            return
        
        if self.confirm_action("Desativar sistema de batalha?"):
            if self.controller.disable_battle_system():
                self.show_message("✅ Sistema de batalha DESATIVADO!", 2)
            else:
                self.show_message("❌ Erro ao desativar sistema!", 2)
    
    def _show_status(self):
        """Mostra status detalhado e estatísticas."""
        while True:
            self.clear_screen()
            info(f"📊 STATUS E ESTATÍSTICAS")
            separator("=", 50)
            
            status = self.controller.get_full_status()
            
            # Status principal
            info(f"\n🔄 ESTADO ATUAL:")
            info(f"   Estado: {status['current_state']}")
            info(f"   Ativado: {'✅ Sim' if status['enabled'] else '❌ Não'}")
            info(f"   Executando: {'✅ Sim' if status['running'] else '❌ Não'}")
            
            if 'state_duration' in status:
                info(f"   Tempo no estado atual: {status['state_duration']:.1f}s")
            
            # Estatísticas de batalha
            stats = status['stats']
            info(f"\n⚔️ ESTATÍSTICAS DE BATALHA:")
            info(f"   Batalhas iniciadas: {stats['battles_started']}")
            info(f"   Batalhas completadas: {stats['battles_completed']}")
            info(f"   Batalhas falhadas: {stats['battles_failed']}")
            info(f"   Taxa de sucesso: {stats['success_rate']:.1f}%")
            info(f"   Duração média: {stats['avg_battle_duration']:.1f}s")
            info(f"   Tempo total de batalha: {stats['total_battle_time']:.1f}s")
            
            # Estatísticas de detecção
            if 'current_detection' in status:
                detection = status['current_detection']
                info(f"\n👁️ DETECÇÃO ATUAL:")
                info(f"   Pokémon detectados: {detection['pokemon_count']}")
                info(f"   Confiança média: {detection['confidence_avg']:.2f}")
                info(f"   Tempo de processamento: {detection['processing_time']:.3f}s")
            
            # Estatísticas gerais
            info(f"\n📈 ESTATÍSTICAS GERAIS:")
            info(f"   Uptime: {stats['uptime']:.1f}s")
            info(f"   Pokémon detectados (total): {stats['pokemon_detected']}")
            info(f"   Hotkeys enviadas (total): {stats['hotkeys_sent']}")
            info(f"   Erros: {stats['errors_count']}")
            
            # Sessão atual
            if 'current_session' in status:
                session = status['current_session']
                info(f"\n🎯 SESSÃO ATUAL:")
                info(f"   ID: {session['session_id']}")
                info(f"   Duração: {session['duration']:.1f}s")
                info(f"   Pokémon inicial: {session['pokemon_start']}")
            
            info("\n📋 OPÇÕES:")
            info("  [1] 🔄 Atualizar Status")
            info("  [2] 📝 Ver Sessões Recentes")
            info("  [3] 📊 Estatísticas de Detecção")
            info("  [4] 🎮 Estatísticas de Hotkeys")
            info("  [0] ↩️ Voltar")
            
            choice = safe_input("\n👉 Escolha uma opção: ").strip()
            
            if choice == '1':
                continue  # Atualizar loop
            elif choice == '2':
                self._show_recent_sessions()
            elif choice == '3':
                self._show_detection_stats()
            elif choice == '4':
                self._show_hotkey_stats()
            elif choice == '0':
                break
            else:
                self.show_message("❌ Opção inválida!", 1.5)
    
    def _show_recent_sessions(self):
        """Mostra sessões recentes."""
        sessions = self.controller.get_recent_sessions(10)
        
        info("\n📝 SESSÕES RECENTES (últimas 10)")
        separator("-", 60)
        
        if not sessions:
            info("   Nenhuma sessão encontrada.")
        else:
            for i, session in enumerate(sessions, 1):
                status_icon = "✅" if session['success'] else "❌"
                duration = session['duration']
                pokemon = f"{session['pokemon_start']}→{session['pokemon_end']}"
                
                info(f"  {i:2d}. {status_icon} {session['session_id']:<20} "
                      f"{duration:6.1f}s  Pokémon: {pokemon}")
                
                if session['error']:
                    info(f"      ❌ Erro: {session['error']}")
        
        input("\nPressione Enter para continuar...")
    
    def _show_detection_stats(self):
        """Mostra estatísticas detalhadas de detecção."""
        stats = self.controller.get_detection_stats()
        
        info("\n👁️ ESTATÍSTICAS DE DETECÇÃO")
        separator("-", 40)
        info(f"   Total de detecções: {stats.get('total_detections', 0)}")
        info(f"   Detecções com sucesso: {stats.get('successful_detections', 0)}")
        info(f"   Taxa de sucesso: {stats.get('success_rate', 0):.1f}%")
        info(f"   Tempo médio de processamento: {stats.get('avg_processing_time', 0):.3f}s")
        info(f"   Templates carregados: {stats.get('templates_loaded', 0)}")
        info(f"   Detectando ativamente: {'✅ Sim' if stats.get('is_detecting') else '❌ Não'}")
        
        input("\nPressione Enter para continuar...")
    
    def _show_hotkey_stats(self):
        """Mostra estatísticas detalhadas de hotkeys."""
        stats = self.controller.get_hotkey_stats()
        
        info("\n🎮 ESTATÍSTICAS DE HOTKEYS")
        separator("-", 35)
        info(f"   Executando: {'✅ Sim' if stats.get('is_running') else '❌ Não'}")
        info(f"   Pausado: {'✅ Sim' if stats.get('is_paused') else '❌ Não'}")
        info(f"   Sequência atual: {stats.get('current_sequence', 'Nenhuma')}")
        info(f"   Passo atual: {stats.get('current_step', 0)}/{stats.get('total_steps', 0)}")
        info(f"   Total de teclas enviadas: {stats.get('total_keys_sent', 0)}")
        info(f"   Sequências completadas: {stats.get('sequences_completed', 0)}")
        info(f"   Tempo de execução: {stats.get('runtime', 0):.1f}s")
        info(f"   Teclas por segundo: {stats.get('keys_per_second', 0):.1f}")
        
        input("\nPressione Enter para continuar...")
    
    def _run_diagnostic(self):
        """Executa diagnóstico completo do sistema."""
        info("\n🏥 DIAGNÓSTICO DO SISTEMA")
        separator("=", 45)
        info(f"🔄 Executando verificações...")
        
        diagnostic = self.controller.run_diagnostic()
        
        # Saúde geral
        health_icon = {"ok": "✅", "warning": "⚠️", "error": "❌"}.get(diagnostic['overall_health'], "❓")
        info(f"\n🏥 Saúde Geral: {health_icon} {diagnostic['overall_health'].upper()}")
        
        # Componentes
        info(f"\n🔧 COMPONENTES:")
        for name, info in diagnostic['components'].items():
            status_icon = {"ok": "✅", "warning": "⚠️", "error": "❌"}.get(info['status'], "❓")
            info(f"   {status_icon} {name.replace('_', ' ').title()}: {info.get('message', info['status'])}")
        
        # Recomendações
        if diagnostic.get('recommendations'):
            info(f"\n💡 RECOMENDAÇÕES:")
            for rec in diagnostic['recommendations']:
                info(f"   • {rec}")
        
        input("\nPressione Enter para continuar...")
    
    def _test_mode(self):
        """Ativa modo de teste por 30 segundos."""
        if self.controller.is_enabled():
            self.show_message("⚠️ Desative o sistema antes de testar!", 2)
            return
        
        templates = self.controller.list_templates()
        if not templates:
            self.show_message("❌ Capture templates antes de testar!", 2)
            return
        
        info("\n🧪 MODO TESTE (30 segundos)")
        separator("-", 35)
        warning(f"⚠️ O sistema será ativado temporariamente")
        info("   para testar detecção e hotkeys.")
        
        if not self.confirm_action("Iniciar teste?"):
            return
        
        try:
            info("\n🚀 Iniciando teste...")
            
            # Ativar sistema
            self.controller.enable_battle_system()
            
            # Testar por 30 segundos
            for i in range(30, 0, -1):
                status_line("Teste", f"🧪 Testando... {i:2d}s restantes", "⏱️")
                time.sleep(1)
            
            print()  # UI spacing - manter
            
            # Desativar sistema
            self.controller.disable_battle_system()
            
            # Mostrar resultados
            status = self.controller.get_full_status()
            stats = status['stats']
            
            info(f"📊 RESULTADO DO TESTE:")
            info(f"   Batalhas detectadas: {stats['battles_started']}")
            info(f"   Hotkeys enviadas: {stats['hotkeys_sent']}")
            info(f"   Pokémon detectados: {stats['pokemon_detected']}")
            info(f"   Erros: {stats['errors_count']}")
            
            success(f"✅ Teste concluído!")
            time.sleep(2)
            
        except Exception as e:
            self.controller.disable_battle_system()
            error(f"❌ Erro durante teste: {e}")
            time.sleep(3)
    
    def show_message(self, message: str, duration: float = 2.0):
        """Exibe uma mensagem temporária."""
        info(message)
        time.sleep(duration)
    
    def _open_visual_selector(self):
        """Abre seletor visual de região usando tkinter."""
        import threading
        if threading.current_thread() != threading.main_thread():
            warning(f"⚠️ Seletor visual deve ser executado na thread principal.")
            info("💡 Execute a partir do menu principal.")
            return
        
        # Verificar se tkinter está disponível
        try:
            import tkinter as tk
            from tkinter import messagebox
        except ImportError:
            error(f"❌ Interface gráfica não disponível.")
            info("💡 Use entrada manual de coordenadas.")
            return
        
        # Verificar se pyautogui está disponível  
        try:
            import pyautogui
        except ImportError:
            error(f"❌ pyautogui não disponível para captura de tela.")
            info("💡 Use entrada manual de coordenadas.")
            return
        
        try:
            # Capturar screenshot
            screenshot = pyautogui.screenshot()
            
            # Criar janela de seleção
            root = tk.Tk()
            root.title("Seletor de Região - Sistema de Batalha")
            root.attributes('-fullscreen', True)
            root.configure(bg='black')
            root.attributes('-alpha', 0.3)
            
            # Variáveis para seleção
            start_x = start_y = end_x = end_y = 0
            selecting = False
            selection_rect = None
            
            def start_selection(event):
                nonlocal start_x, start_y, selecting, selection_rect
                start_x = event.x_root
                start_y = event.y_root  
                selecting = True
                if selection_rect:
                    canvas.delete(selection_rect)
            
            def update_selection(event):
                nonlocal end_x, end_y, selection_rect
                if selecting:
                    end_x = event.x_root
                    end_y = event.y_root
                    
                    if selection_rect:
                        canvas.delete(selection_rect)
                    
                    x1, y1 = min(start_x, end_x), min(start_y, end_y)
                    x2, y2 = max(start_x, end_x), max(start_y, end_y)
                    
                    selection_rect = canvas.create_rectangle(
                        x1, y1, x2, y2, outline='red', width=3
                    )
            
            def end_selection(event):
                nonlocal selecting, end_x, end_y
                if selecting:
                    end_x = event.x_root
                    end_y = event.y_root
                    selecting = False
                    
                    # Calcular região
                    x = min(start_x, end_x)
                    y = min(start_y, end_y)
                    w = abs(end_x - start_x)
                    h = abs(end_y - start_y)
                    
                    if w > 20 and h > 20:
                        if messagebox.askyesno("Confirmar", f"Usar região {w}x{h} em ({x}, {y})?"):
                            # Salvar região no controlador
                            if self.controller.update_detection_region((x, y, w, h)):
                                messagebox.showinfo("Sucesso", "Região configurada!")
                            else:
                                messagebox.showerror("Erro", "Falha ao salvar região")
                        root.destroy()
                    else:
                        messagebox.showwarning("Aviso", "Região muito pequena!")
            
            def cancel_selection(event=None):
                root.destroy()
            
            # Canvas para desenho
            canvas = tk.Canvas(root, highlightthickness=0)
            canvas.pack(fill='both', expand=True)
            
            # Binds
            canvas.bind('<Button-1>', start_selection)
            canvas.bind('<B1-Motion>', update_selection)  
            canvas.bind('<ButtonRelease-1>', end_selection)
            canvas.bind('<Escape>', cancel_selection)
            root.bind('<Escape>', cancel_selection)
            
            # Instruções
            label = tk.Label(
                root, 
                text="Arraste para selecionar a região onde os Pokémon aparecem\\nESC para cancelar",
                fg='white', bg='black', font=('Arial', 14)
            )
            label.pack(pady=10)
            
            root.focus_set()
            root.mainloop()
            
        except Exception as e:
            error(f"❌ Erro no seletor visual: {e}")
            raise


def main():
    """Função de teste do menu."""
    menu = BattleMenu()
    menu.run()


if __name__ == "__main__":
    main()