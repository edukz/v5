"""
Menu de Heal
============

Interface de menu para configuração e controle do sistema de heal.
"""

import time
from typing import Optional
from bot_core.menu.base_menu import BaseMenu
from bot_core.controllers.heal_controller import HealController
from utils.display_utils import Colors, clear_screen, print_separator
from utils.safe_input import safe_input
import logging
from utils.logging_utils import setup_logger
from utils.ui_logger import error, header, info, separator, success

logger = setup_logger(__name__)

class HealMenu(BaseMenu):
    def __init__(self, heal_controller: Optional[HealController] = None):
        """
        Inicializa menu de heal.
        
        Args:
            heal_controller: Controlador de heal
        """
        self.heal_controller = heal_controller or HealController()
        super().__init__("🏥 Sistema de Heal")
    
    def _setup_options(self):
        """Configura as opções do menu de heal."""
        self.add_option('1', '⚙️  Configurar Região HP', self.configure_region)
        self.add_option('2', '🔄 Iniciar Monitoramento', self.start_monitoring)
        self.add_option('3', '⏹️  Parar Monitoramento', self.stop_monitoring)
        self.add_option('4', '💊 Forçar Heal', self.force_heal)
        self.add_option('5', '📊 Status Detalhado', self.show_detailed_status)
        self.add_option('6', '⚙️  Configurações', self.configure_settings)
        self.add_option('11', '🎮 Configurar Hotkeys', self.configure_hotkeys)
        self.add_option('7', '🧪 Testar Sistema', self.test_system)
        self.add_option('8', '📈 Verificar HP Atual', self.check_current_hp)
        self.add_option('9', '🔧 Configurar Tesseract', self.setup_tesseract)
        self.add_option('10', '⚡ Teste Rápido', self.quick_test)
        self.add_option('0', '⬅️  Voltar ao Menu Principal', self._exit)
    
    def _exit(self):
        """Sai do menu."""
        return False
    
    def display_header(self):
        """Exibe cabeçalho personalizado com status do heal."""
        clear_screen()
        info(f"\n{Colors.CYAN}{'=' * 60}{Colors.RESET}")
        info(f"{Colors.BOLD}             🏥 SISTEMA DE HEAL{Colors.RESET}")
        info(f"{Colors.CYAN}{'=' * 60}{Colors.RESET}")
        
        # Exibir status do heal
        self.display_heal_status()
    
    def display_heal_status(self):
        """Exibe status atual do heal."""
        try:
            status = self.heal_controller.get_heal_status()
            
            info(f"\n{Colors.CYAN}📊 Status do Sistema:{Colors.RESET}")
            
            # Status principal
            if status.get('is_running'):
                if status.get('is_healing'):
                    status_text = f"{Colors.RED}🔄 CURANDO{Colors.RESET}"
                else:
                    status_text = f"{Colors.GREEN}👀 MONITORANDO{Colors.RESET}"
            else:
                status_text = f"{Colors.YELLOW}⏹️ PARADO{Colors.RESET}"
            
            info(f"   Estado: {status_text}")
            
            # Região configurada
            region_status = "✅ Configurada" if status.get('region_configured') else "❌ Não configurada"
            region_color = Colors.GREEN if status.get('region_configured') else Colors.RED
            info(f"   Região HP: {region_color}{region_status}{Colors.RESET}")
            
            # Threshold
            threshold = status.get('heal_threshold', 0.3) * 100
            info(f"   Threshold: {Colors.CYAN}{threshold:.1f}%{Colors.RESET}")
            
            # Último heal
            last_heal = status.get('last_heal_time', 0)
            if last_heal > 0:
                last_heal_str = time.strftime("%H:%M:%S", time.localtime(last_heal))
                info(f"   Último heal: {Colors.BLUE}{last_heal_str}{Colors.RESET}")
            else:
                info(f"   Último heal: {Colors.GRAY}Nunca{Colors.RESET}")
            
        except Exception as e:
            info(f"{Colors.RED}Erro ao obter status: {e}{Colors.RESET}")
    
    def configure_region(self):
        """Configura região do HP."""
        info(f"\n{Colors.CYAN}⚙️ Configurando Região HP...{Colors.RESET}")
        info("Uma janela será aberta para seleção da região.")
        info("Siga as instruções na janela para selecionar onde está o HP.")
        
        input("\nPressione Enter para continuar...")
        
        try:
            success = self.heal_controller.configure_heal_region()
            if success:
                info(f"{Colors.GREEN}✅ Região configurada com sucesso!{Colors.RESET}")
            else:
                info(f"{Colors.RED}❌ Erro ao configurar região.{Colors.RESET}")
        except Exception as e:
            info(f"{Colors.RED}❌ Erro: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def start_monitoring(self):
        """Inicia monitoramento de HP."""
        info(f"\n{Colors.CYAN}🔄 Iniciando Monitoramento...{Colors.RESET}")
        
        try:
            success = self.heal_controller.start_heal_monitoring()
            if success:
                info(f"{Colors.GREEN}✅ Monitoramento iniciado!{Colors.RESET}")
                info(f"{Colors.BLUE}ℹ️ O sistema irá monitorar o HP automaticamente.{Colors.RESET}")
            else:
                info(f"{Colors.RED}❌ Erro ao iniciar monitoramento.{Colors.RESET}")
                info(f"{Colors.YELLOW}⚠️ Certifique-se de que a região HP está configurada.{Colors.RESET}")
        except Exception as e:
            info(f"{Colors.RED}❌ Erro: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def stop_monitoring(self):
        """Para monitoramento de HP."""
        info(f"\n{Colors.CYAN}⏹️ Parando Monitoramento...{Colors.RESET}")
        
        try:
            success = self.heal_controller.stop_heal_monitoring()
            if success:
                info(f"{Colors.GREEN}✅ Monitoramento parado!{Colors.RESET}")
            else:
                info(f"{Colors.RED}❌ Erro ao parar monitoramento.{Colors.RESET}")
        except Exception as e:
            info(f"{Colors.RED}❌ Erro: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def force_heal(self):
        """Força execução de heal."""
        info(f"\n{Colors.RED}💊 Forçando Heal...{Colors.RESET}")
        info(f"{Colors.YELLOW}⚠️ Isso irá executar a sequência de heal imediatamente.{Colors.RESET}")
        
        confirm = safe_input("Confirma? (s/N): ").strip().lower()
        if confirm != 's':
            info("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            success = self.heal_controller.force_heal()
            if success:
                info(f"{Colors.GREEN}✅ Heal forçado!{Colors.RESET}")
                info(f"{Colors.BLUE}ℹ️ Verifique os logs para acompanhar o progresso.{Colors.RESET}")
            else:
                info(f"{Colors.RED}❌ Erro ao forçar heal.{Colors.RESET}")
        except Exception as e:
            info(f"{Colors.RED}❌ Erro: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def show_detailed_status(self):
        """Mostra status detalhado do sistema."""
        clear_screen()
        info(f"{Colors.CYAN}📊 Status Detalhado do Sistema de Heal{Colors.RESET}")
        print_separator()
        
        try:
            status = self.heal_controller.get_heal_status()
            
            info(f"{Colors.BOLD}🔧 Configurações:{Colors.RESET}")
            info(f"   Threshold de Heal: {status.get('heal_threshold', 0)*100:.1f}%")
            info(f"   Intervalo de Verificação: {status.get('check_interval', 0):.1f}s")
            info(f"   Região Configurada: {'Sim' if status.get('region_configured') else 'Não'}")
            print()  # UI spacing - manter
            
            info(f"{Colors.BOLD}📈 Estado Atual:{Colors.RESET}")
            info(f"   Sistema Rodando: {'Sim' if status.get('is_running') else 'Não'}")
            info(f"   Curando: {'Sim' if status.get('is_healing') else 'Não'}")
            info(f"   Integrado com Batalha: {'Sim' if status.get('controller_integrated') else 'Não'}")
            print()  # UI spacing - manter
            
            info(f"{Colors.BOLD}⏰ Histórico:{Colors.RESET}")
            last_heal = status.get('last_heal_time', 0)
            if last_heal > 0:
                info(f"   Último Heal: {time.ctime(last_heal)}")
            else:
                info(f"   Último Heal: Nunca")
            
            last_check = status.get('last_hp_check', 0)
            if last_check > 0:
                info(f"   Última Verificação: {time.ctime(last_check)}")
            else:
                info(f"   Última Verificação: Nunca")
            
        except Exception as e:
            info(f"{Colors.RED}Erro ao obter status: {e}{Colors.RESET}")
        
        print_separator()
        input("Pressione Enter para voltar...")
    
    def configure_settings(self):
        """Menu de configurações."""
        while True:
            clear_screen()
            info(f"{Colors.CYAN}⚙️ Configurações do Heal{Colors.RESET}")
            print_separator()
            
            try:
                status = self.heal_controller.get_heal_status()
                threshold = status.get('heal_threshold', 0.3) * 100
                interval = status.get('check_interval', 2.0)
                
                info(f"Configurações Atuais:")
                info(f"1. Threshold de Heal: {threshold:.1f}%")
                info(f"2. Intervalo de Verificação: {interval:.1f}s")
                print()  # UI spacing - manter
                info("3. 💾 Salvar Configurações")
                info("0. ⬅️ Voltar")
                
            except Exception as e:
                info(f"{Colors.RED}Erro ao obter configurações: {e}{Colors.RESET}")
                input("Pressione Enter para voltar...")
                break
            
            print_separator()
            choice = safe_input("Escolha uma opção: ").strip()
            
            if choice == "1":
                self.configure_threshold()
            elif choice == "2":
                self.configure_interval()
            elif choice == "3":
                info(f"{Colors.GREEN}💾 Configurações salvas automaticamente.{Colors.RESET}")
                time.sleep(1)
            elif choice == "0":
                break
            else:
                info(f"{Colors.RED}Opção inválida!{Colors.RESET}")
                time.sleep(1)
    
    def configure_threshold(self):
        """Configura threshold de heal."""
        info(f"\n{Colors.CYAN}Configurar Threshold de Heal{Colors.RESET}")
        info("Threshold é a porcentagem de HP mínima antes de ativar o heal.")
        info("Valores recomendados: 20% a 50%")
        
        try:
            new_threshold = float(safe_input("Digite novo threshold (10-80): "))
            if 10 <= new_threshold <= 80:
                success = self.heal_controller.update_heal_settings(heal_threshold=new_threshold/100)
                if success:
                    info(f"{Colors.GREEN}✅ Threshold atualizado para {new_threshold}%{Colors.RESET}")
                else:
                    info(f"{Colors.RED}❌ Erro ao atualizar threshold.{Colors.RESET}")
            else:
                info(f"{Colors.RED}❌ Valor deve estar entre 10 e 80.{Colors.RESET}")
        except ValueError:
            info(f"{Colors.RED}❌ Valor inválido.{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def configure_interval(self):
        """Configura intervalo de verificação."""
        info(f"\n{Colors.CYAN}Configurar Intervalo de Verificação{Colors.RESET}")
        info("Intervalo é o tempo entre verificações de HP (em segundos).")
        info("Valores recomendados: 1.0s a 5.0s")
        
        try:
            new_interval = float(safe_input("Digite novo intervalo (0.5-10): "))
            if 0.5 <= new_interval <= 10:
                success = self.heal_controller.update_heal_settings(check_interval=new_interval)
                if success:
                    info(f"{Colors.GREEN}✅ Intervalo atualizado para {new_interval}s{Colors.RESET}")
                else:
                    info(f"{Colors.RED}❌ Erro ao atualizar intervalo.{Colors.RESET}")
            else:
                info(f"{Colors.RED}❌ Valor deve estar entre 0.5 e 10.{Colors.RESET}")
        except ValueError:
            info(f"{Colors.RED}❌ Valor inválido.{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def test_system(self):
        """Abre sistema de teste."""
        info(f"\n{Colors.CYAN}🧪 Abrindo Sistema de Teste...{Colors.RESET}")
        info("Uma janela será aberta com o testador completo do sistema.")
        
        input("\nPressione Enter para continuar...")
        
        try:
            success = self.heal_controller.test_heal_system()
            if success:
                info(f"{Colors.GREEN}✅ Testador aberto!{Colors.RESET}")
                info(f"{Colors.BLUE}ℹ️ Use o testador para verificar todos os componentes.{Colors.RESET}")
            else:
                info(f"{Colors.RED}❌ Erro ao abrir testador.{Colors.RESET}")
        except Exception as e:
            info(f"{Colors.RED}❌ Erro: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def check_current_hp(self):
        """Verifica HP atual via OCR."""
        info(f"\n{Colors.CYAN}📈 Verificando HP Atual...{Colors.RESET}")
        
        try:
            hp_data = self.heal_controller.get_current_hp()
            if hp_data:
                current_hp, max_hp = hp_data
                percentage = (current_hp / max_hp) * 100
                
                info(f"{Colors.GREEN}✅ HP Detectado:{Colors.RESET}")
                info(f"   HP Atual: {current_hp}")
                info(f"   HP Máximo: {max_hp}")
                info(f"   Porcentagem: {percentage:.1f}%")
                
                # Verificar se precisa heal
                is_needed = self.heal_controller.is_heal_needed()
                if is_needed is not None:
                    if is_needed:
                        info(f"   {Colors.RED}⚠️ HEAL NECESSÁRIO{Colors.RESET}")
                    else:
                        info(f"   {Colors.GREEN}✅ HP Adequado{Colors.RESET}")
                
            else:
                info(f"{Colors.RED}❌ Não foi possível detectar HP.{Colors.RESET}")
                info(f"{Colors.YELLOW}⚠️ Verifique se a região HP está configurada corretamente.{Colors.RESET}")
                
        except Exception as e:
            info(f"{Colors.RED}❌ Erro: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def setup_tesseract(self):
        """Executa configuração do Tesseract."""
        info(f"\n{Colors.CYAN}🔧 Configuração do Tesseract OCR{Colors.RESET}")
        print_separator()
        
        info("O Tesseract é necessário para ler os números de HP da tela.")
        info("Este processo tentará detectar e configurar automaticamente.")
        
        confirm = safe_input("\nDeseja continuar? (s/N): ").strip().lower()
        if confirm != 's':
            info("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Executar configurador em processo separado
            import subprocess
            import sys
            
            info(f"\n{Colors.BLUE}🔄 Executando configurador...{Colors.RESET}")
            
            # Executar script de configuração (modo rápido)
            result = subprocess.run([
                sys.executable, "heal/tesseract_setup.py", "--quick"
            ], capture_output=False, text=True)
            
            if result.returncode == 0:
                info(f"{Colors.GREEN}✅ Configuração concluída!{Colors.RESET}")
            else:
                info(f"{Colors.YELLOW}⚠️ Configuração finalizada com avisos.{Colors.RESET}")
                
        except Exception as e:
            info(f"{Colors.RED}❌ Erro na configuração: {e}{Colors.RESET}")
            info(f"\n{Colors.CYAN}💡 Configuração Manual:{Colors.RESET}")
            info("1. Baixe Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            info("2. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            info("3. Execute: python heal/tesseract_setup.py --quick")
        
        input("\nPressione Enter para continuar...")
    
    def quick_test(self):
        """Executa teste rápido do sistema."""
        info(f"\n{Colors.CYAN}⚡ Teste Rápido do Sistema de Heal{Colors.RESET}")
        print_separator()
        
        info("Este teste verificará se o sistema está funcionando corretamente.")
        info("Será testada a captura e detecção de HP com sua configuração atual.")
        
        input("\nPressione Enter para iniciar o teste...")
        
        try:
            info(f"\n{Colors.BLUE}🔄 Executando teste...{Colors.RESET}")
            
            # Executar teste diretamente
            success = self._run_quick_test()
            
            if success:
                info(f"\n{Colors.GREEN}✅ Teste passou! Sistema funcionando.{Colors.RESET}")
            else:
                info(f"\n{Colors.YELLOW}⚠️ Teste encontrou problemas.{Colors.RESET}")
                
        except Exception as e:
            info(f"{Colors.RED}❌ Erro no teste: {e}{Colors.RESET}")
            info(f"\n{Colors.CYAN}💡 Teste Manual:{Colors.RESET}")
            info("Verifique configuração do Tesseract")
        
        input("\nPressione Enter para continuar...")
    
    def _run_quick_test(self):
        """Executa teste rápido do sistema de heal."""
        try:
            info("🧪 TESTE DE DETECÇÃO DE HP")
            separator("-", 40)
            
            # 1. Verificar configuração
            try:
                import json
                with open("config/heal_config.json", "r") as f:
                    config = json.load(f)
                
                hp_region = config.get("hp_region")
                if not hp_region:
                    error(f"❌ Região HP não configurada")
                    return False
                    
                success(f"✅ Região configurada: {hp_region}")
                x, y, w, h = hp_region
                
            except Exception as e:
                error(f"❌ Erro ao carregar configuração: {e}")
                return False
            
            # 2. Testar captura e OCR
            try:
                info("\n🔄 Testando captura de HP...")
                
                # Usar o controlador existente
                hp_data = self.heal_controller.get_current_hp()
                
                if hp_data:
                    current_hp, max_hp = hp_data
                    percentage = (current_hp / max_hp) * 100
                    
                    info(f"\n🎉 SUCESSO!")
                    info(f"   HP Detectado: {current_hp}/{max_hp}")
                    info(f"   Porcentagem: {percentage:.1f}%")
                    
                    # Verificar se precisa heal
                    threshold = config.get('heal_threshold', 0.3) * 100
                    needs_heal = percentage <= threshold
                    heal_status = "SIM" if needs_heal else "NÃO"
                    info(f"   Precisa heal ({threshold:.0f}%): {heal_status}")
                    
                    return True
                    
                else:
                    info("\n❌ OCR não conseguiu detectar HP")
                    info("💡 Verifique:")
                    info("   - Se o Tesseract está instalado")
                    info("   - Se a região está correta")
                    info("   - Se o HP está bem visível")
                    return False
                    
            except Exception as e:
                error(f"❌ Erro no teste: {e}")
                
                # Verificar se é problema do Tesseract
                if "tesseract" in str(e).lower():
                    info("\n🔧 SOLUÇÃO:")
                    info("1. Menu → 9 (Configurar Tesseract)")
                    info("2. Ou execute: python heal/tesseract_setup.py --quick")
                    
                return False
                
        except Exception as e:
            error(f"❌ Erro geral: {e}")
            return False
    
    def configure_hotkeys(self):
        """Menu de configuração de hotkeys."""
        while True:
            clear_screen()
            info(f"{Colors.CYAN}🎮 Configuração de Hotkeys{Colors.RESET}")
            print_separator()
            
            try:
                # Carregar configurações atuais
                import json
                config_path = "config/heal_config.json"
                with open(config_path, 'r') as f:
                    config = json.load(f)
                
                info("Hotkeys Atuais:")
                info(f"1. Pokémon de Heal: {config.get('heal_pokemon_key', 'F1')}")
                info(f"2. Pokémon de Ataque: {config.get('attack_pokemon_key', 'F2')}")
                info(f"3. Skill de Heal: {config.get('heal_skill_key', 'Q')}")
                info(f"4. Reset Cooldown: {config.get('cooldown_reset_key', 'F5')}")
                print()  # UI spacing - manter
                info("5. 🧪 Testar Sequência")
                info("6. 🔄 Restaurar Padrões")
                info("0. ⬅️ Voltar")
                
            except Exception as e:
                info(f"{Colors.RED}Erro ao carregar configurações: {e}{Colors.RESET}")
                input("Pressione Enter para voltar...")
                break
            
            print_separator()
            choice = safe_input("Escolha uma opção: ").strip()
            
            if choice == "1":
                self._configure_single_hotkey("heal_pokemon_key", "Pokémon de Heal")
            elif choice == "2":
                self._configure_single_hotkey("attack_pokemon_key", "Pokémon de Ataque")
            elif choice == "3":
                self._configure_single_hotkey("heal_skill_key", "Skill de Heal")
            elif choice == "4":
                self._configure_single_hotkey("cooldown_reset_key", "Reset Cooldown")
            elif choice == "5":
                self._test_hotkeys()
            elif choice == "6":
                self._restore_default_hotkeys()
            elif choice == "0":
                break
            else:
                info(f"{Colors.RED}Opção inválida!{Colors.RESET}")
                time.sleep(1)
    
    def _configure_single_hotkey(self, config_key: str, display_name: str):
        """Configura uma hotkey específica."""
        info(f"\n{Colors.CYAN}Configurar {display_name}{Colors.RESET}")
        info("Digite a nova tecla (ex: F1, F2, Q, SPACE, etc.)")
        info("Teclas válidas: F1-F12, A-Z, 0-9, SPACE, CTRL+A, ALT+F, etc.")
        
        new_key = safe_input(f"Nova tecla para {display_name}: ").strip().upper()
        
        if not new_key:
            info("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Carregar configuração atual
            import json
            config_path = "config/heal_config.json"
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            # Verificar se a tecla já está em uso
            current_keys = {
                config.get('heal_pokemon_key', 'F1'),
                config.get('attack_pokemon_key', 'F2'),
                config.get('heal_skill_key', 'Q'),
                config.get('cooldown_reset_key', 'F5')
            }
            
            if new_key in current_keys and config.get(config_key) != new_key:
                info(f"{Colors.YELLOW}⚠️ Tecla '{new_key}' já está em uso por outra função.{Colors.RESET}")
                confirm = safe_input("Deseja continuar mesmo assim? (s/N): ").strip().lower()
                if confirm != 's':
                    input("\nPressione Enter para continuar...")
                    return
            
            # Atualizar configuração
            config[config_key] = new_key
            
            # Salvar
            with open(config_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            info(f"{Colors.GREEN}✅ {display_name} configurado para '{new_key}'!{Colors.RESET}")
            
        except Exception as e:
            info(f"{Colors.RED}❌ Erro ao salvar configuração: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def _test_hotkeys(self):
        """Mostra a sequência de hotkeys configuradas."""
        info(f"\n{Colors.CYAN}🧪 Teste da Sequência de Heal{Colors.RESET}")
        print_separator()
        
        try:
            import json
            config_path = "config/heal_config.json"
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            heal_pokemon = config.get('heal_pokemon_key', 'F1')
            heal_skill = config.get('heal_skill_key', 'Q')
            cooldown_reset = config.get('cooldown_reset_key', 'F5')
            attack_pokemon = config.get('attack_pokemon_key', 'F2')
            
            info("Sequência de Heal Configurada:")
            info(f"1. 🚫 Pausar cavebot")
            info(f"2. 🦾 Trocar para pokémon de heal ({Colors.BOLD}{heal_pokemon}{Colors.RESET})")
            info(f"3. 💊 Usar skill de heal ({Colors.BOLD}{heal_skill}{Colors.RESET})")
            info(f"4. ⚡ Reset cooldown ({Colors.BOLD}{cooldown_reset}{Colors.RESET})")
            info(f"5. 🦾 Trocar para pokémon de ataque ({Colors.BOLD}{attack_pokemon}{Colors.RESET})")
            info(f"6. ▶️ Resumir cavebot")
            
            info(f"\n{Colors.BLUE}💡 Esta sequência será executada automaticamente quando HP < {config.get('heal_threshold', 0.3)*100:.0f}%{Colors.RESET}")
            
        except Exception as e:
            info(f"{Colors.RED}❌ Erro ao carregar configurações: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def _restore_default_hotkeys(self):
        """Restaura hotkeys padrão."""
        info(f"\n{Colors.YELLOW}🔄 Restaurar Hotkeys Padrão{Colors.RESET}")
        info("Isso irá restaurar:")
        info("- Pokémon de Heal: F1")
        info("- Pokémon de Ataque: F2") 
        info("- Skill de Heal: Q")
        info("- Reset Cooldown: F5")
        
        confirm = safe_input("\nConfirma restauração? (s/N): ").strip().lower()
        if confirm != 's':
            info("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            import json
            config_path = "config/heal_config.json"
            
            # Carregar configuração atual
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            # Restaurar valores padrão
            config['heal_pokemon_key'] = "F1"
            config['attack_pokemon_key'] = "F2"
            config['heal_skill_key'] = "Q"
            config['cooldown_reset_key'] = "F5"
            
            # Salvar
            with open(config_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            info(f"{Colors.GREEN}✅ Hotkeys restauradas para valores padrão!{Colors.RESET}")
            
        except Exception as e:
            info(f"{Colors.RED}❌ Erro ao restaurar configurações: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")