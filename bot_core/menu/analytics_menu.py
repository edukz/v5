"""
Menu de analytics e estatísticas.
"""
import time
from bot_core.menu.base_menu import BaseMenu
from bot_core.controllers.analytics_controller import AnalyticsController


class AnalyticsMenu(BaseMenu):
    """Menu de analytics e estatísticas."""
    
    def __init__(self):
        super().__init__("ANALYTICS & ESTATÍSTICAS")
        self.controller = AnalyticsController()
    
    def _setup_options(self):
        """Configura as opções do menu."""
        self.add_option('1', '📊 Dashboard Completo', self._show_dashboard)
        self.add_option('2', '📈 Estatísticas de Caminhos', self._path_stats)
        self.add_option('3', '📉 Histórico de Sessões', self._session_history)
        self.add_option('4', '📋 Dashboard Personalizado', self._custom_dashboard)
        self.add_option('5', '💾 Exportar Relatório', self._export_report)
        self.add_option('0', '🔙 Voltar', lambda: False)
    
    def _show_dashboard(self):
        """Mostra dashboard completo usando o analytics original."""
        try:
            self.controller.run_interactive_dashboard()
        except KeyboardInterrupt:
            print("\n\n🔄 Operação cancelada.")
        except Exception as e:
            print(f"\n❌ Erro ao exibir dashboard: {e}")
            time.sleep(2)
    
    def _path_stats(self):
        """Estatísticas de caminhos."""
        try:
            self.controller.display_path_statistics()
            try:
                input("\nPressione ENTER para continuar...")
            except (KeyboardInterrupt, EOFError):
                pass
        except Exception as e:
            print(f"\n❌ Erro ao exibir estatísticas: {e}")
            time.sleep(2)
    
    def _session_history(self):
        """Histórico de sessões."""
        try:
            self.controller.display_session_history()
            try:
                input("\nPressione ENTER para continuar...")
            except (KeyboardInterrupt, EOFError):
                pass
        except Exception as e:
            print(f"\n❌ Erro ao exibir histórico: {e}")
            time.sleep(2)
    
    def _custom_dashboard(self):
        """Dashboard personalizado com estatísticas gerais."""
        try:
            self.controller.display_general_dashboard()
            try:
                input("\nPressione ENTER para continuar...")
            except (KeyboardInterrupt, EOFError):
                pass
        except Exception as e:
            print(f"\n❌ Erro ao exibir dashboard: {e}")
            time.sleep(2)
    
    def _export_report(self):
        """Exporta relatório."""
        try:
            print("\n💾 EXPORTAR RELATÓRIO")
            print("=" * 30)
            print("1. Menu de exportação completo")
            print("2. Exportar JSON simples")
            print("3. Exportar texto simples")
            print("0. Cancelar")
            
            try:
                choice = input("\nEscolha o tipo de exportação: ").strip()
            except (KeyboardInterrupt, EOFError):
                return
            
            if choice == '0':
                return
            elif choice == '1':
                self.controller.export_analytics_data()
            elif choice == '2':
                self.controller.export_report('json')
            elif choice == '3':
                self.controller.export_report('txt')
            else:
                print("\n❌ Opção inválida!")
                time.sleep(1)
                return
            
            try:
                input("\nPressione ENTER para continuar...")
            except (KeyboardInterrupt, EOFError):
                pass
            
        except Exception as e:
            print(f"\n❌ Erro ao exportar relatório: {e}")
            time.sleep(2)