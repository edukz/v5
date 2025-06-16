"""
Menu principal do PokeTibia Bot.
Ponto de entrada para todas as funcionalidades.
"""
from datetime import datetime
from bot_core.menu.base_menu import BaseMenu
from bot_core.menu.recording_menu import RecordingMenu
from bot_core.menu.playback_menu import PlaybackMenu
from bot_core.menu.config_menu import ConfigMenu
from bot_core.menu.analytics_menu import AnalyticsMenu
from bot_core.menu.battle_menu import BattleMenu
from bot_core.menu.gm_detection_menu import GMDetectionMenu
from bot_core.menu.heal_menu import HealMenu
from utils.health_check import run_startup_checks


class MainMenu(BaseMenu):
    """Menu principal do bot."""
    
    def __init__(self):
        super().__init__("POKETIBIA BOT v2.0 - 🚀 Modular Edition")
        self.startup_checks_done = False
        self.is_main_menu = True  # Marcar como menu principal
    
    def _setup_options(self):
        """Configura as opções do menu principal."""
        self.add_option('1', '🔴 Gravar Novo Caminho', self._open_recording_menu, requires_game=True)
        self.add_option('2', '▶️ Executar Caminho', self._open_playback_menu, requires_game=True)
        self.add_option('3', '⚔️ Sistema de Batalha', self._open_battle_menu)
        self.add_option('4', '📊 Analytics & Estatísticas', self._open_analytics_menu)
        self.add_option('5', '⚙️ Configurações', self._open_config_menu)
        self.add_option('6', '🛡️ Detecção de GM', self._open_gm_detection_menu)
        self.add_option('7', '🏥 Sistema de Heal', self._open_heal_menu)
        self.add_option('8', '💊 Verificar Saúde do Sistema', self._run_health_check)
        self.add_option('0', '🚪 Sair', self._exit)
    
    def display_header(self):
        """Exibe o cabeçalho customizado do menu principal."""
        self.clear_screen()
        print("\n" + "=" * 60)
        print("             POKETIBIA BOT v2.0 - 🚀 Modular Edition")
        print("              Assistente Automatizado para PokeTibia")
        print(f"                    {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # Mostrar status do jogo
        game_running = self._check_game_running()
        status = "✅ Conectado" if game_running else "❌ Desconectado"
        print(f"\n  Status do Jogo: {status}")
        
        
        if not self.startup_checks_done:
            self._run_initial_checks()
    
    def _run_initial_checks(self):
        """Executa verificações iniciais na primeira vez."""
        print("\n  🔍 Executando verificações iniciais...")
        
        try:
            # Verificações rápidas sem verbose
            all_ok = run_startup_checks(verbose=False)
            
            if all_ok:
                print("  ✅ Sistema pronto para uso!")
            else:
                print("  ⚠️ Algumas verificações falharam. Use opção [7] para detalhes.")
                
        except Exception as e:
            self.logger.error(f"Erro nas verificações iniciais: {e}")
            print("  ❌ Erro nas verificações iniciais.")
        
        self.startup_checks_done = True
    
    def _open_recording_menu(self):
        """Abre o menu de gravação."""
        menu = RecordingMenu()
        menu.run()
    
    def _open_playback_menu(self):
        """Abre o menu de execução."""
        menu = PlaybackMenu()
        menu.run()
    
    def _open_battle_menu(self):
        """Abre o menu do sistema de batalha."""
        menu = BattleMenu()
        menu.run()
    
    def _open_analytics_menu(self):
        """Abre o menu de analytics."""
        menu = AnalyticsMenu()
        menu.run()
    
    def _open_config_menu(self):
        """Abre o menu de configurações."""
        menu = ConfigMenu()
        menu.run()
    
    def _open_gm_detection_menu(self):
        """Abre o menu de detecção de GM."""
        menu = GMDetectionMenu()
        menu.run()
    
    def _open_heal_menu(self):
        """Abre o menu de heal."""
        menu = HealMenu()
        menu.run()
    
    
    def _run_health_check(self):
        """Executa verificação completa do sistema."""
        print("\n🏥 VERIFICAÇÃO DE SAÚDE DO SISTEMA")
        print("-" * 40)
        
        try:
            all_ok = run_startup_checks(verbose=True)
            
            print("\n" + "-" * 40)
            if all_ok:
                print("✅ Sistema completamente saudável!")
            else:
                print("⚠️ Alguns problemas foram detectados.")
                print("   Verifique as mensagens acima para soluções.")
                
        except Exception as e:
            self.logger.error(f"Erro na verificação de saúde: {e}")
            print(f"\n❌ Erro durante verificação: {e}")
    
    
    def _exit(self):
        """Sai do programa."""
        try:
            if self.confirm_action("Tem certeza que deseja sair?"):
                print("\n👋 Obrigado por usar o PokeTibia Bot!")
                print("   Até a próxima!\n")
                self.logger.info("Bot finalizado pelo usuário")
                return False  # Retorna False para sair do loop
        except (KeyboardInterrupt, EOFError):
            print("\n\n👋 Saindo do bot...")
            self.logger.info("Bot finalizado por interrupção")
            return False  # Sair quando há interrupção
        return True  # Continua no menu apenas se explicitamente cancelado