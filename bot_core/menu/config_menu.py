"""
Menu de configurações.
"""
import time
from bot_core.menu.base_menu import BaseMenu
from bot_core.controllers.config_controller import ConfigController


class ConfigMenu(BaseMenu):
    """Menu de configurações do bot."""
    
    def __init__(self):
        super().__init__("CONFIGURAÇÕES")
        self.controller = ConfigController()
    
    def _setup_options(self):
        """Configura as opções do menu."""
        self.add_option('1', '📍 Configurar Coordenadas', self._config_coords)
        self.add_option('2', '⚙️ Ver Configuração Atual', self._view_config)
        self.add_option('3', '📋 Ver Perfis Salvos', self._view_profiles) 
        self.add_option('4', '🔍 Detecção Automática', self._auto_detection)
        self.add_option('5', '⌨️ Entrada Manual', self._manual_entry)
        self.add_option('6', '🎮 Gerenciar Perfis', self._manage_profiles)
        self.add_option('0', '🔙 Voltar', lambda: False)
    
    def _config_coords(self):
        """Menu completo de configuração de coordenadas."""
        try:
            self.controller.run_coordinate_config_menu()
        except Exception as e:
            print(f"\n❌ Erro no menu de configuração: {e}")
            time.sleep(2)
    
    def _view_config(self):
        """Visualiza configuração atual."""
        try:
            self.controller.display_current_config()
            try:
                input("\nPressione ENTER para continuar...")
            except (KeyboardInterrupt, EOFError):
                pass
        except Exception as e:
            print(f"\n❌ Erro ao exibir configuração: {e}")
            time.sleep(2)
    
    def _view_profiles(self):
        """Visualiza perfis salvos."""
        try:
            self.controller.display_saved_profiles()
            try:
                input("\nPressione ENTER para continuar...")
            except (KeyboardInterrupt, EOFError):
                pass
        except Exception as e:
            print(f"\n❌ Erro ao exibir perfis: {e}")
            time.sleep(2)
    
    def _auto_detection(self):
        """Executa detecção automática."""
        try:
            self.controller.run_auto_detection()
            try:
                input("\nPressione ENTER para continuar...")
            except (KeyboardInterrupt, EOFError):
                pass
        except Exception as e:
            print(f"\n❌ Erro na detecção automática: {e}")
            time.sleep(2)
    
    def _manual_entry(self):
        """Entrada manual de endereços."""
        try:
            self.controller.configure_manual_addresses()
            try:
                input("\nPressione ENTER para continuar...")
            except (KeyboardInterrupt, EOFError):
                pass
        except Exception as e:
            print(f"\n❌ Erro na entrada manual: {e}")
            time.sleep(2)
    
    def _manage_profiles(self):
        """Gerencia perfis salvos."""
        try:
            self.controller.manage_profiles()
        except Exception as e:
            print(f"\n❌ Erro no gerenciamento de perfis: {e}")
            time.sleep(2)