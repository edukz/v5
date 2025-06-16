"""
Controller para funcionalidades de analytics e estatísticas.
"""
import os
import time
from typing import Dict, List, Any, Optional
from utils.unified_logging import get_logger
from utils.validation import Validator, ValidationError, ErrorHandler


class AnalyticsController:
    """Controller para gerenciar analytics e estatísticas."""
    
    def __init__(self):
        """Inicializa o controller de analytics."""
        self.logger = get_logger(__name__)
        
    def show_dashboard(self) -> bool:
        """
        Exibe o dashboard completo de analytics.
        
        Returns:
            bool: True se sucesso, False se erro
        """
        try:
            from analytics.integration import create_analytics_dashboard
            create_analytics_dashboard()
            return True
            
        except Exception as e:
            error_result = ErrorHandler.handle_unexpected_error(e, "exibir dashboard", self.logger)
            self.logger.error(error_result[1])
            return False
    
    def export_analytics_data(self) -> bool:
        """
        Exibe menu de exportação de dados analytics.
        
        Returns:
            bool: True se sucesso, False se erro
        """
        try:
            from analytics.integration import export_analytics_menu
            export_analytics_menu()
            return True
            
        except Exception as e:
            error_result = ErrorHandler.handle_unexpected_error(e, "exportar dados", self.logger)
            self.logger.error(error_result[1])
            return False
    
    def get_path_statistics(self) -> Optional[Dict[str, Any]]:
        """
        Obtém estatísticas detalhadas dos caminhos.
        
        Returns:
            Dict com estatísticas dos caminhos ou None se erro
        """
        try:
            from analytics.analytics_manager import AnalyticsManager
            
            manager = AnalyticsManager()
            stats = manager.get_path_statistics()
            
            if not stats:
                return {
                    'total_paths': 0,
                    'total_executions': 0,
                    'most_used': None,
                    'success_rate': 0.0,
                    'paths_details': []
                }
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Erro ao obter estatísticas de caminhos: {e}")
            return None
    
    def get_session_history(self) -> Optional[List[Dict[str, Any]]]:
        """
        Obtém histórico de sessões.
        
        Returns:
            Lista com histórico de sessões ou None se erro
        """
        try:
            from analytics.analytics_manager import AnalyticsManager
            
            manager = AnalyticsManager()
            history = manager.get_session_history()
            
            return history if history else []
            
        except Exception as e:
            self.logger.error(f"Erro ao obter histórico de sessões: {e}")
            return None
    
    def get_general_statistics(self) -> Optional[Dict[str, Any]]:
        """
        Obtém estatísticas gerais do sistema.
        
        Returns:
            Dict com estatísticas gerais ou None se erro
        """
        try:
            from analytics.analytics_manager import AnalyticsManager
            
            manager = AnalyticsManager()
            stats = manager.get_general_statistics()
            
            if not stats:
                return {
                    'total_sessions': 0,
                    'total_recordings': 0,
                    'total_playbacks': 0,
                    'average_session_duration': 0.0,
                    'success_rate': 0.0,
                    'last_activity': None
                }
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Erro ao obter estatísticas gerais: {e}")
            return None
    
    def display_path_statistics(self) -> None:
        """Exibe estatísticas detalhadas dos caminhos."""
        try:
            stats = self.get_path_statistics()
            if not stats:
                print("\n❌ Erro ao carregar estatísticas de caminhos.")
                return
            
            print("\n📈 ESTATÍSTICAS DE CAMINHOS")
            print("=" * 50)
            print(f"Total de caminhos: {stats.get('total_paths', 0)}")
            print(f"Total de execuções: {stats.get('total_executions', 0)}")
            print(f"Taxa de sucesso: {stats.get('success_rate', 0):.1f}%")
            
            most_used = stats.get('most_used')
            if most_used:
                print(f"Mais usado: {most_used}")
            
            paths_details = stats.get('paths_details', [])
            if paths_details:
                print("\n📊 Detalhes por caminho:")
                for detail in paths_details[:10]:  # Mostra top 10
                    name = detail.get('name', 'Desconhecido')
                    count = detail.get('executions', 0)
                    success = detail.get('success_rate', 0)
                    print(f"  • {name}: {count} execuções ({success:.1f}% sucesso)")
            
        except Exception as e:
            self.logger.error(f"Erro ao exibir estatísticas de caminhos: {e}")
            print(f"\n❌ Erro ao exibir estatísticas: {e}")
    
    def display_session_history(self) -> None:
        """Exibe histórico de sessões."""
        try:
            history = self.get_session_history()
            if not history:
                print("\n📉 Nenhum histórico de sessões encontrado.")
                return
            
            print("\n📉 HISTÓRICO DE SESSÕES")
            print("=" * 50)
            
            for i, session in enumerate(history[-10:], 1):  # Últimas 10 sessões
                session_id = session.get('session_id', f'session_{i}')
                start_time = session.get('start_time', 'N/A')
                duration = session.get('duration', 0)
                activities = session.get('activities', 0)
                
                print(f"\n🔹 Sessão {session_id}")
                print(f"   Início: {start_time}")
                print(f"   Duração: {duration:.1f}s")
                print(f"   Atividades: {activities}")
            
        except Exception as e:
            self.logger.error(f"Erro ao exibir histórico de sessões: {e}")
            print(f"\n❌ Erro ao exibir histórico: {e}")
    
    def display_general_dashboard(self) -> None:
        """Exibe dashboard geral."""
        try:
            stats = self.get_general_statistics()
            if not stats:
                print("\n❌ Erro ao carregar estatísticas gerais.")
                return
            
            print("\n📊 DASHBOARD GERAL")
            print("=" * 50)
            print(f"Total de sessões: {stats.get('total_sessions', 0)}")
            print(f"Total de gravações: {stats.get('total_recordings', 0)}")
            print(f"Total de reproduções: {stats.get('total_playbacks', 0)}")
            print(f"Duração média de sessão: {stats.get('average_session_duration', 0):.1f}s")
            print(f"Taxa de sucesso geral: {stats.get('success_rate', 0):.1f}%")
            
            last_activity = stats.get('last_activity')
            if last_activity:
                print(f"Última atividade: {last_activity}")
            
        except Exception as e:
            self.logger.error(f"Erro ao exibir dashboard geral: {e}")
            print(f"\n❌ Erro ao exibir dashboard: {e}")
    
    def export_report(self, format_type: str = 'json') -> bool:
        """
        Exporta relatório completo.
        
        Args:
            format_type: Tipo de formato (json, csv, txt)
            
        Returns:
            bool: True se sucesso, False se erro
        """
        try:
            # Validar formato
            try:
                format_type = Validator.validate_string(format_type, "Formato de exportação")
                format_type = Validator.validate_choice(
                    format_type.lower(), 
                    "Formato de exportação", 
                    ['json', 'csv', 'txt', 'menu']
                )
            except ValidationError as e:
                error_result = ErrorHandler.handle_validation_error(e, self.logger)
                self.logger.error(error_result[1])
                return False
            
            if format_type == 'menu':
                # Usa o menu de exportação existente
                return self.export_analytics_data()
            
            # Implementação básica de exportação
            from analytics.analytics_manager import AnalyticsManager
            import json
            
            manager = AnalyticsManager()
            
            # Coleta todos os dados
            general_stats = self.get_general_statistics()
            path_stats = self.get_path_statistics()
            session_history = self.get_session_history()
            
            report_data = {
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                'general_statistics': general_stats,
                'path_statistics': path_stats,
                'session_history': session_history
            }
            
            # Salva o relatório
            filename = f"analytics_report_{time.strftime('%Y%m%d_%H%M%S')}.{format_type}"
            filepath = os.path.join('analytics', 'data', filename)
            
            # Validar diretório de destino
            try:
                os.makedirs(os.path.dirname(filepath), exist_ok=True)
            except PermissionError as e:
                error_result = ErrorHandler.handle_file_error(e, "criar diretório", os.path.dirname(filepath), self.logger)
                self.logger.error(error_result[1])
                return False
            except Exception as e:
                error_result = ErrorHandler.handle_unexpected_error(e, "criar diretório de exportação", self.logger)
                self.logger.error(error_result[1])
                return False
            
            if format_type == 'json':
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(report_data, f, indent=2, ensure_ascii=False)
            else:
                # Para outros formatos, usa exportação básica
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(f"Relatório de Analytics - {report_data['timestamp']}\n")
                    f.write("=" * 50 + "\n\n")
                    f.write(str(report_data))
            
            self.logger.info(f"Relatório exportado com sucesso: {filepath}")
            print(f"✅ Relatório exportado: {filepath}")
            return True
            
        except PermissionError as e:
            error_result = ErrorHandler.handle_file_error(e, "salvar relatório", filepath, self.logger)
            self.logger.error(error_result[1])
            return False
        except Exception as e:
            error_result = ErrorHandler.handle_unexpected_error(e, "exportar relatório", self.logger)
            self.logger.error(error_result[1])
            return False
    
    def run_interactive_dashboard(self) -> bool:
        """
        Executa o dashboard interativo completo.
        
        Returns:
            bool: True se sucesso, False se erro
        """
        try:
            while True:
                # Mostra o dashboard principal
                success = self.show_dashboard()
                if not success:
                    print(f"\n❌ Erro ao exibir dashboard")
                    time.sleep(2)
                    continue
                
                print("\nOpções:")
                print("1. Exportar dados")
                print("0. Voltar ao menu principal")
                
                choice = input("\nDigite sua escolha: ").strip()
                
                try:
                    choice = Validator.validate_choice(choice, "Opção", ['0', '1'])
                    
                    if choice == '0':
                        self.logger.info("Dashboard encerrado com sucesso")
                        return True
                    elif choice == '1':
                        success = self.export_analytics_data()
                        if not success:
                            print(f"\n❌ Erro ao exportar dados")
                        input("\nPressione ENTER para continuar...")
                        
                except ValidationError:
                    print("\n❌ Opção inválida! Digite 0 ou 1.")
                    time.sleep(1)
                    
        except KeyboardInterrupt:
            self.logger.info("Dashboard interativo cancelado pelo usuário")
            return True
        except Exception as e:
            error_result = ErrorHandler.handle_unexpected_error(e, "executar dashboard interativo", self.logger)
            self.logger.error(error_result[1])
            return False