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
        self.add_option('7', '🧪 Testar Sistema', self.test_system)
        self.add_option('8', '📈 Verificar HP Atual', self.check_current_hp)
        self.add_option('9', '🔧 Configurar Tesseract', self.setup_tesseract)
        self.add_option('0', '⬅️  Voltar ao Menu Principal', self._exit)
    
    def _exit(self):
        """Sai do menu."""
        return False
    
    def display_header(self):
        """Exibe cabeçalho personalizado com status do heal."""
        clear_screen()
        print(f"\n{Colors.CYAN}=" * 60 + Colors.RESET)
        print(f"{Colors.BOLD}             🏥 SISTEMA DE HEAL{Colors.RESET}")
        print(f"{Colors.CYAN}=" * 60 + Colors.RESET)
        
        # Exibir status do heal
        self.display_heal_status()
    
    def display_heal_status(self):
        """Exibe status atual do heal."""
        try:
            status = self.heal_controller.get_heal_status()
            
            print(f"\n{Colors.CYAN}📊 Status do Sistema:{Colors.RESET}")
            
            # Status principal
            if status.get('is_running'):
                if status.get('is_healing'):
                    status_text = f"{Colors.RED}🔄 CURANDO{Colors.RESET}"
                else:
                    status_text = f"{Colors.GREEN}👀 MONITORANDO{Colors.RESET}"
            else:
                status_text = f"{Colors.YELLOW}⏹️ PARADO{Colors.RESET}"
            
            print(f"   Estado: {status_text}")
            
            # Região configurada
            region_status = "✅ Configurada" if status.get('region_configured') else "❌ Não configurada"
            region_color = Colors.GREEN if status.get('region_configured') else Colors.RED
            print(f"   Região HP: {region_color}{region_status}{Colors.RESET}")
            
            # Threshold
            threshold = status.get('heal_threshold', 0.3) * 100
            print(f"   Threshold: {Colors.CYAN}{threshold:.1f}%{Colors.RESET}")
            
            # Último heal
            last_heal = status.get('last_heal_time', 0)
            if last_heal > 0:
                last_heal_str = time.strftime("%H:%M:%S", time.localtime(last_heal))
                print(f"   Último heal: {Colors.BLUE}{last_heal_str}{Colors.RESET}")
            else:
                print(f"   Último heal: {Colors.GRAY}Nunca{Colors.RESET}")
            
        except Exception as e:
            print(f"{Colors.RED}Erro ao obter status: {e}{Colors.RESET}")
    
    def configure_region(self):
        """Configura região do HP."""
        print(f"\n{Colors.CYAN}⚙️ Configurando Região HP...{Colors.RESET}")
        print("Uma janela será aberta para seleção da região.")
        print("Siga as instruções na janela para selecionar onde está o HP.")
        
        input("\nPressione Enter para continuar...")
    
    def setup_tesseract(self):
        """Executa configuração do Tesseract."""
        print(f"\n{Colors.CYAN}🔧 Configuração do Tesseract OCR{Colors.RESET}")
        print_separator()
        
        print("O Tesseract é necessário para ler os números de HP da tela.")
        print("Este processo tentará detectar e configurar automaticamente.")
        
        confirm = safe_input("\nDeseja continuar? (s/N): ").strip().lower()
        if confirm != 's':
            print("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Executar configurador em processo separado
            import subprocess
            import sys
            
            print(f"\n{Colors.BLUE}🔄 Executando configurador...{Colors.RESET}")
            
            # Executar script de configuração
            result = subprocess.run([
                sys.executable, "heal/quick_tesseract_fix.py"
            ], capture_output=False, text=True)
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}✅ Configuração concluída!{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}⚠️ Configuração finalizada com avisos.{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}❌ Erro na configuração: {e}{Colors.RESET}")
            print(f"\n{Colors.CYAN}💡 Configuração Manual:{Colors.RESET}")
            print("1. Baixe Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            print("2. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            print("3. Execute: python heal/quick_tesseract_fix.py")
        
        input("\nPressione Enter para continuar...")
        
        try:
            success = self.heal_controller.configure_heal_region()
            if success:
                print(f"{Colors.GREEN}✅ Região configurada com sucesso!{Colors.RESET}")
            else:
                print(f"{Colors.RED}❌ Erro ao configurar região.{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}❌ Erro: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def setup_tesseract(self):
        """Executa configuração do Tesseract."""
        print(f"\n{Colors.CYAN}🔧 Configuração do Tesseract OCR{Colors.RESET}")
        print_separator()
        
        print("O Tesseract é necessário para ler os números de HP da tela.")
        print("Este processo tentará detectar e configurar automaticamente.")
        
        confirm = safe_input("\nDeseja continuar? (s/N): ").strip().lower()
        if confirm != 's':
            print("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Executar configurador em processo separado
            import subprocess
            import sys
            
            print(f"\n{Colors.BLUE}🔄 Executando configurador...{Colors.RESET}")
            
            # Executar script de configuração
            result = subprocess.run([
                sys.executable, "heal/quick_tesseract_fix.py"
            ], capture_output=False, text=True)
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}✅ Configuração concluída!{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}⚠️ Configuração finalizada com avisos.{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}❌ Erro na configuração: {e}{Colors.RESET}")
            print(f"\n{Colors.CYAN}💡 Configuração Manual:{Colors.RESET}")
            print("1. Baixe Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            print("2. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            print("3. Execute: python heal/quick_tesseract_fix.py")
        
        input("\nPressione Enter para continuar...")
    
    def start_monitoring(self):
        """Inicia monitoramento de HP."""
        print(f"\n{Colors.CYAN}🔄 Iniciando Monitoramento...{Colors.RESET}")
        
        try:
            success = self.heal_controller.start_heal_monitoring()
            if success:
                print(f"{Colors.GREEN}✅ Monitoramento iniciado!{Colors.RESET}")
                print(f"{Colors.BLUE}ℹ️ O sistema irá monitorar o HP automaticamente.{Colors.RESET}")
            else:
                print(f"{Colors.RED}❌ Erro ao iniciar monitoramento.{Colors.RESET}")
                print(f"{Colors.YELLOW}⚠️ Certifique-se de que a região HP está configurada.{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}❌ Erro: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def setup_tesseract(self):
        """Executa configuração do Tesseract."""
        print(f"\n{Colors.CYAN}🔧 Configuração do Tesseract OCR{Colors.RESET}")
        print_separator()
        
        print("O Tesseract é necessário para ler os números de HP da tela.")
        print("Este processo tentará detectar e configurar automaticamente.")
        
        confirm = safe_input("\nDeseja continuar? (s/N): ").strip().lower()
        if confirm != 's':
            print("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Executar configurador em processo separado
            import subprocess
            import sys
            
            print(f"\n{Colors.BLUE}🔄 Executando configurador...{Colors.RESET}")
            
            # Executar script de configuração
            result = subprocess.run([
                sys.executable, "heal/quick_tesseract_fix.py"
            ], capture_output=False, text=True)
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}✅ Configuração concluída!{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}⚠️ Configuração finalizada com avisos.{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}❌ Erro na configuração: {e}{Colors.RESET}")
            print(f"\n{Colors.CYAN}💡 Configuração Manual:{Colors.RESET}")
            print("1. Baixe Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            print("2. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            print("3. Execute: python heal/quick_tesseract_fix.py")
        
        input("\nPressione Enter para continuar...")
    
    def stop_monitoring(self):
        """Para monitoramento de HP."""
        print(f"\n{Colors.CYAN}⏹️ Parando Monitoramento...{Colors.RESET}")
        
        try:
            success = self.heal_controller.stop_heal_monitoring()
            if success:
                print(f"{Colors.GREEN}✅ Monitoramento parado!{Colors.RESET}")
            else:
                print(f"{Colors.RED}❌ Erro ao parar monitoramento.{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}❌ Erro: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def setup_tesseract(self):
        """Executa configuração do Tesseract."""
        print(f"\n{Colors.CYAN}🔧 Configuração do Tesseract OCR{Colors.RESET}")
        print_separator()
        
        print("O Tesseract é necessário para ler os números de HP da tela.")
        print("Este processo tentará detectar e configurar automaticamente.")
        
        confirm = safe_input("\nDeseja continuar? (s/N): ").strip().lower()
        if confirm != 's':
            print("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Executar configurador em processo separado
            import subprocess
            import sys
            
            print(f"\n{Colors.BLUE}🔄 Executando configurador...{Colors.RESET}")
            
            # Executar script de configuração
            result = subprocess.run([
                sys.executable, "heal/quick_tesseract_fix.py"
            ], capture_output=False, text=True)
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}✅ Configuração concluída!{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}⚠️ Configuração finalizada com avisos.{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}❌ Erro na configuração: {e}{Colors.RESET}")
            print(f"\n{Colors.CYAN}💡 Configuração Manual:{Colors.RESET}")
            print("1. Baixe Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            print("2. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            print("3. Execute: python heal/quick_tesseract_fix.py")
        
        input("\nPressione Enter para continuar...")
    
    def force_heal(self):
        """Força execução de heal."""
        print(f"\n{Colors.RED}💊 Forçando Heal...{Colors.RESET}")
        print(f"{Colors.YELLOW}⚠️ Isso irá executar a sequência de heal imediatamente.{Colors.RESET}")
        
        confirm = safe_input("Confirma? (s/N): ").strip().lower()
        if confirm != 's':
            print("Operação cancelada.")
            input("\nPressione Enter para continuar...")
    
    def setup_tesseract(self):
        """Executa configuração do Tesseract."""
        print(f"\n{Colors.CYAN}🔧 Configuração do Tesseract OCR{Colors.RESET}")
        print_separator()
        
        print("O Tesseract é necessário para ler os números de HP da tela.")
        print("Este processo tentará detectar e configurar automaticamente.")
        
        confirm = safe_input("\nDeseja continuar? (s/N): ").strip().lower()
        if confirm != 's':
            print("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Executar configurador em processo separado
            import subprocess
            import sys
            
            print(f"\n{Colors.BLUE}🔄 Executando configurador...{Colors.RESET}")
            
            # Executar script de configuração
            result = subprocess.run([
                sys.executable, "heal/quick_tesseract_fix.py"
            ], capture_output=False, text=True)
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}✅ Configuração concluída!{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}⚠️ Configuração finalizada com avisos.{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}❌ Erro na configuração: {e}{Colors.RESET}")
            print(f"\n{Colors.CYAN}💡 Configuração Manual:{Colors.RESET}")
            print("1. Baixe Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            print("2. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            print("3. Execute: python heal/quick_tesseract_fix.py")
        
        input("\nPressione Enter para continuar...")
            return
        
        try:
            success = self.heal_controller.force_heal()
            if success:
                print(f"{Colors.GREEN}✅ Heal forçado!{Colors.RESET}")
                print(f"{Colors.BLUE}ℹ️ Verifique os logs para acompanhar o progresso.{Colors.RESET}")
            else:
                print(f"{Colors.RED}❌ Erro ao forçar heal.{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}❌ Erro: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def setup_tesseract(self):
        """Executa configuração do Tesseract."""
        print(f"\n{Colors.CYAN}🔧 Configuração do Tesseract OCR{Colors.RESET}")
        print_separator()
        
        print("O Tesseract é necessário para ler os números de HP da tela.")
        print("Este processo tentará detectar e configurar automaticamente.")
        
        confirm = safe_input("\nDeseja continuar? (s/N): ").strip().lower()
        if confirm != 's':
            print("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Executar configurador em processo separado
            import subprocess
            import sys
            
            print(f"\n{Colors.BLUE}🔄 Executando configurador...{Colors.RESET}")
            
            # Executar script de configuração
            result = subprocess.run([
                sys.executable, "heal/quick_tesseract_fix.py"
            ], capture_output=False, text=True)
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}✅ Configuração concluída!{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}⚠️ Configuração finalizada com avisos.{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}❌ Erro na configuração: {e}{Colors.RESET}")
            print(f"\n{Colors.CYAN}💡 Configuração Manual:{Colors.RESET}")
            print("1. Baixe Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            print("2. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            print("3. Execute: python heal/quick_tesseract_fix.py")
        
        input("\nPressione Enter para continuar...")
    
    def show_detailed_status(self):
        """Mostra status detalhado do sistema."""
        clear_screen()
        print(f"{Colors.CYAN}📊 Status Detalhado do Sistema de Heal{Colors.RESET}")
        print_separator()
        
        try:
            status = self.heal_controller.get_heal_status()
            
            print(f"{Colors.BOLD}🔧 Configurações:{Colors.RESET}")
            print(f"   Threshold de Heal: {status.get('heal_threshold', 0)*100:.1f}%")
            print(f"   Intervalo de Verificação: {status.get('check_interval', 0):.1f}s")
            print(f"   Região Configurada: {'Sim' if status.get('region_configured') else 'Não'}")
            print()
            
            print(f"{Colors.BOLD}📈 Estado Atual:{Colors.RESET}")
            print(f"   Sistema Rodando: {'Sim' if status.get('is_running') else 'Não'}")
            print(f"   Curando: {'Sim' if status.get('is_healing') else 'Não'}")
            print(f"   Integrado com Batalha: {'Sim' if status.get('controller_integrated') else 'Não'}")
            print()
            
            print(f"{Colors.BOLD}⏰ Histórico:{Colors.RESET}")
            last_heal = status.get('last_heal_time', 0)
            if last_heal > 0:
                print(f"   Último Heal: {time.ctime(last_heal)}")
            else:
                print(f"   Último Heal: Nunca")
            
            last_check = status.get('last_hp_check', 0)
            if last_check > 0:
                print(f"   Última Verificação: {time.ctime(last_check)}")
            else:
                print(f"   Última Verificação: Nunca")
            
        except Exception as e:
            print(f"{Colors.RED}Erro ao obter status: {e}{Colors.RESET}")
        
        print_separator()
        input("Pressione Enter para voltar...")
    
    def configure_settings(self):
        """Menu de configurações."""
        while True:
            clear_screen()
            print(f"{Colors.CYAN}⚙️ Configurações do Heal{Colors.RESET}")
            print_separator()
            
            try:
                status = self.heal_controller.get_heal_status()
                threshold = status.get('heal_threshold', 0.3) * 100
                interval = status.get('check_interval', 2.0)
                
                print(f"Configurações Atuais:")
                print(f"1. Threshold de Heal: {threshold:.1f}%")
                print(f"2. Intervalo de Verificação: {interval:.1f}s")
                print()
                print("3. 💾 Salvar Configurações")
                print("0. ⬅️ Voltar")
                
            except Exception as e:
                print(f"{Colors.RED}Erro ao obter configurações: {e}{Colors.RESET}")
                input("Pressione Enter para voltar...")
                break
            
            print_separator()
            choice = safe_input("Escolha uma opção: ").strip()
            
            if choice == "1":
                self.configure_threshold()
            elif choice == "2":
                self.configure_interval()
            elif choice == "3":
                print(f"{Colors.GREEN}💾 Configurações salvas automaticamente.{Colors.RESET}")
                time.sleep(1)
            elif choice == "0":
                break
            else:
                print(f"{Colors.RED}Opção inválida!{Colors.RESET}")
                time.sleep(1)
    
    def configure_threshold(self):
        """Configura threshold de heal."""
        print(f"\n{Colors.CYAN}Configurar Threshold de Heal{Colors.RESET}")
        print("Threshold é a porcentagem de HP mínima antes de ativar o heal.")
        print("Valores recomendados: 20% a 50%")
        
        try:
            new_threshold = float(safe_input("Digite novo threshold (10-80): "))
            if 10 <= new_threshold <= 80:
                success = self.heal_controller.update_heal_settings(heal_threshold=new_threshold/100)
                if success:
                    print(f"{Colors.GREEN}✅ Threshold atualizado para {new_threshold}%{Colors.RESET}")
                else:
                    print(f"{Colors.RED}❌ Erro ao atualizar threshold.{Colors.RESET}")
            else:
                print(f"{Colors.RED}❌ Valor deve estar entre 10 e 80.{Colors.RESET}")
        except ValueError:
            print(f"{Colors.RED}❌ Valor inválido.{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def setup_tesseract(self):
        """Executa configuração do Tesseract."""
        print(f"\n{Colors.CYAN}🔧 Configuração do Tesseract OCR{Colors.RESET}")
        print_separator()
        
        print("O Tesseract é necessário para ler os números de HP da tela.")
        print("Este processo tentará detectar e configurar automaticamente.")
        
        confirm = safe_input("\nDeseja continuar? (s/N): ").strip().lower()
        if confirm != 's':
            print("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Executar configurador em processo separado
            import subprocess
            import sys
            
            print(f"\n{Colors.BLUE}🔄 Executando configurador...{Colors.RESET}")
            
            # Executar script de configuração
            result = subprocess.run([
                sys.executable, "heal/quick_tesseract_fix.py"
            ], capture_output=False, text=True)
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}✅ Configuração concluída!{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}⚠️ Configuração finalizada com avisos.{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}❌ Erro na configuração: {e}{Colors.RESET}")
            print(f"\n{Colors.CYAN}💡 Configuração Manual:{Colors.RESET}")
            print("1. Baixe Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            print("2. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            print("3. Execute: python heal/quick_tesseract_fix.py")
        
        input("\nPressione Enter para continuar...")
    
    def configure_interval(self):
        """Configura intervalo de verificação."""
        print(f"\n{Colors.CYAN}Configurar Intervalo de Verificação{Colors.RESET}")
        print("Intervalo é o tempo entre verificações de HP (em segundos).")
        print("Valores recomendados: 1.0s a 5.0s")
        
        try:
            new_interval = float(safe_input("Digite novo intervalo (0.5-10): "))
            if 0.5 <= new_interval <= 10:
                success = self.heal_controller.update_heal_settings(check_interval=new_interval)
                if success:
                    print(f"{Colors.GREEN}✅ Intervalo atualizado para {new_interval}s{Colors.RESET}")
                else:
                    print(f"{Colors.RED}❌ Erro ao atualizar intervalo.{Colors.RESET}")
            else:
                print(f"{Colors.RED}❌ Valor deve estar entre 0.5 e 10.{Colors.RESET}")
        except ValueError:
            print(f"{Colors.RED}❌ Valor inválido.{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def setup_tesseract(self):
        """Executa configuração do Tesseract."""
        print(f"\n{Colors.CYAN}🔧 Configuração do Tesseract OCR{Colors.RESET}")
        print_separator()
        
        print("O Tesseract é necessário para ler os números de HP da tela.")
        print("Este processo tentará detectar e configurar automaticamente.")
        
        confirm = safe_input("\nDeseja continuar? (s/N): ").strip().lower()
        if confirm != 's':
            print("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Executar configurador em processo separado
            import subprocess
            import sys
            
            print(f"\n{Colors.BLUE}🔄 Executando configurador...{Colors.RESET}")
            
            # Executar script de configuração
            result = subprocess.run([
                sys.executable, "heal/quick_tesseract_fix.py"
            ], capture_output=False, text=True)
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}✅ Configuração concluída!{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}⚠️ Configuração finalizada com avisos.{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}❌ Erro na configuração: {e}{Colors.RESET}")
            print(f"\n{Colors.CYAN}💡 Configuração Manual:{Colors.RESET}")
            print("1. Baixe Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            print("2. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            print("3. Execute: python heal/quick_tesseract_fix.py")
        
        input("\nPressione Enter para continuar...")
    
    def test_system(self):
        """Abre sistema de teste."""
        print(f"\n{Colors.CYAN}🧪 Abrindo Sistema de Teste...{Colors.RESET}")
        print("Uma janela será aberta com o testador completo do sistema.")
        
        input("\nPressione Enter para continuar...")
    
    def setup_tesseract(self):
        """Executa configuração do Tesseract."""
        print(f"\n{Colors.CYAN}🔧 Configuração do Tesseract OCR{Colors.RESET}")
        print_separator()
        
        print("O Tesseract é necessário para ler os números de HP da tela.")
        print("Este processo tentará detectar e configurar automaticamente.")
        
        confirm = safe_input("\nDeseja continuar? (s/N): ").strip().lower()
        if confirm != 's':
            print("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Executar configurador em processo separado
            import subprocess
            import sys
            
            print(f"\n{Colors.BLUE}🔄 Executando configurador...{Colors.RESET}")
            
            # Executar script de configuração
            result = subprocess.run([
                sys.executable, "heal/quick_tesseract_fix.py"
            ], capture_output=False, text=True)
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}✅ Configuração concluída!{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}⚠️ Configuração finalizada com avisos.{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}❌ Erro na configuração: {e}{Colors.RESET}")
            print(f"\n{Colors.CYAN}💡 Configuração Manual:{Colors.RESET}")
            print("1. Baixe Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            print("2. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            print("3. Execute: python heal/quick_tesseract_fix.py")
        
        input("\nPressione Enter para continuar...")
        
        try:
            success = self.heal_controller.test_heal_system()
            if success:
                print(f"{Colors.GREEN}✅ Testador aberto!{Colors.RESET}")
                print(f"{Colors.BLUE}ℹ️ Use o testador para verificar todos os componentes.{Colors.RESET}")
            else:
                print(f"{Colors.RED}❌ Erro ao abrir testador.{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}❌ Erro: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def setup_tesseract(self):
        """Executa configuração do Tesseract."""
        print(f"\n{Colors.CYAN}🔧 Configuração do Tesseract OCR{Colors.RESET}")
        print_separator()
        
        print("O Tesseract é necessário para ler os números de HP da tela.")
        print("Este processo tentará detectar e configurar automaticamente.")
        
        confirm = safe_input("\nDeseja continuar? (s/N): ").strip().lower()
        if confirm != 's':
            print("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Executar configurador em processo separado
            import subprocess
            import sys
            
            print(f"\n{Colors.BLUE}🔄 Executando configurador...{Colors.RESET}")
            
            # Executar script de configuração
            result = subprocess.run([
                sys.executable, "heal/quick_tesseract_fix.py"
            ], capture_output=False, text=True)
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}✅ Configuração concluída!{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}⚠️ Configuração finalizada com avisos.{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}❌ Erro na configuração: {e}{Colors.RESET}")
            print(f"\n{Colors.CYAN}💡 Configuração Manual:{Colors.RESET}")
            print("1. Baixe Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            print("2. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            print("3. Execute: python heal/quick_tesseract_fix.py")
        
        input("\nPressione Enter para continuar...")
    
    def check_current_hp(self):
        """Verifica HP atual via OCR."""
        print(f"\n{Colors.CYAN}📈 Verificando HP Atual...{Colors.RESET}")
        
        try:
            hp_data = self.heal_controller.get_current_hp()
            if hp_data:
                current_hp, max_hp = hp_data
                percentage = (current_hp / max_hp) * 100
                
                print(f"{Colors.GREEN}✅ HP Detectado:{Colors.RESET}")
                print(f"   HP Atual: {current_hp}")
                print(f"   HP Máximo: {max_hp}")
                print(f"   Porcentagem: {percentage:.1f}%")
                
                # Verificar se precisa heal
                is_needed = self.heal_controller.is_heal_needed()
                if is_needed is not None:
                    if is_needed:
                        print(f"   {Colors.RED}⚠️ HEAL NECESSÁRIO{Colors.RESET}")
                    else:
                        print(f"   {Colors.GREEN}✅ HP Adequado{Colors.RESET}")
                
            else:
                print(f"{Colors.RED}❌ Não foi possível detectar HP.{Colors.RESET}")
                print(f"{Colors.YELLOW}⚠️ Verifique se a região HP está configurada corretamente.{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}❌ Erro: {e}{Colors.RESET}")
        
        input("\nPressione Enter para continuar...")
    
    def setup_tesseract(self):
        """Executa configuração do Tesseract."""
        print(f"\n{Colors.CYAN}🔧 Configuração do Tesseract OCR{Colors.RESET}")
        print_separator()
        
        print("O Tesseract é necessário para ler os números de HP da tela.")
        print("Este processo tentará detectar e configurar automaticamente.")
        
        confirm = safe_input("\nDeseja continuar? (s/N): ").strip().lower()
        if confirm != 's':
            print("Operação cancelada.")
            input("\nPressione Enter para continuar...")
            return
        
        try:
            # Executar configurador em processo separado
            import subprocess
            import sys
            
            print(f"\n{Colors.BLUE}🔄 Executando configurador...{Colors.RESET}")
            
            # Executar script de configuração
            result = subprocess.run([
                sys.executable, "heal/quick_tesseract_fix.py"
            ], capture_output=False, text=True)
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}✅ Configuração concluída!{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}⚠️ Configuração finalizada com avisos.{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}❌ Erro na configuração: {e}{Colors.RESET}")
            print(f"\n{Colors.CYAN}💡 Configuração Manual:{Colors.RESET}")
            print("1. Baixe Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            print("2. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            print("3. Execute: python heal/quick_tesseract_fix.py")
        
        input("\nPressione Enter para continuar...")