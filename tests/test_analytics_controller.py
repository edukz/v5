"""
Testes unitários para AnalyticsController.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock, patch, MagicMock, call
import json
import os
import time
from bot_core.controllers.analytics_controller import AnalyticsController


class TestAnalyticsController(unittest.TestCase):
    """Testes para o AnalyticsController."""
    
    def setUp(self):
        """Configuração inicial para cada teste."""
        self.controller = AnalyticsController()
        self.sample_statistics = {
            'total_sessions': 10,
            'total_recordings': 25,
            'total_playbacks': 50,
            'average_session_duration': 300.5,
            'success_rate': 85.5,
            'last_activity': '2024-01-15 10:30:00'
        }
        self.sample_path_stats = {
            'total_paths': 5,
            'total_executions': 100,
            'most_used': 'hunting_spot.json',
            'success_rate': 90.0,
            'paths_details': [
                {'name': 'hunting_spot.json', 'executions': 50, 'success_rate': 95.0},
                {'name': 'bank_route.json', 'executions': 30, 'success_rate': 85.0}
            ]
        }
    
    def test_show_dashboard_success(self):
        """Testa exibição bem-sucedida do dashboard."""
        with patch('analytics.integration.create_analytics_dashboard') as mock_dashboard:
            mock_dashboard.return_value = None
            
            result = self.controller.show_dashboard()
            
            self.assertTrue(result)
            mock_dashboard.assert_called_once()
    
    def test_show_dashboard_failure(self):
        """Testa falha na exibição do dashboard."""
        with patch('analytics.integration.create_analytics_dashboard') as mock_dashboard:
            mock_dashboard.side_effect = Exception("Dashboard error")
            
            result = self.controller.show_dashboard()
            
            self.assertFalse(result)
    
    def test_export_analytics_data_success(self):
        """Testa exportação bem-sucedida de dados."""
        with patch('analytics.integration.export_analytics_menu') as mock_export:
            mock_export.return_value = None
            
            result = self.controller.export_analytics_data()
            
            self.assertTrue(result)
            mock_export.assert_called_once()
    
    def test_get_path_statistics_with_data(self):
        """Testa obtenção de estatísticas de caminhos com dados."""
        with patch('analytics.analytics_manager.AnalyticsManager') as mock_manager_class:
            mock_manager = Mock()
            mock_manager.get_path_statistics.return_value = self.sample_path_stats
            mock_manager_class.return_value = mock_manager
            
            stats = self.controller.get_path_statistics()
            
            self.assertEqual(stats['total_paths'], 5)
            self.assertEqual(stats['total_executions'], 100)
            self.assertEqual(stats['most_used'], 'hunting_spot.json')
    
    def test_get_path_statistics_empty(self):
        """Testa obtenção de estatísticas de caminhos sem dados."""
        with patch('analytics.analytics_manager.AnalyticsManager') as mock_manager_class:
            mock_manager = Mock()
            mock_manager.get_path_statistics.return_value = None
            mock_manager_class.return_value = mock_manager
            
            stats = self.controller.get_path_statistics()
            
            self.assertEqual(stats['total_paths'], 0)
            self.assertEqual(stats['total_executions'], 0)
            self.assertIsNone(stats['most_used'])
    
    def test_get_session_history_with_data(self):
        """Testa obtenção de histórico de sessões com dados."""
        mock_history = [
            {'session_id': 'session_1', 'start_time': '2024-01-01 10:00:00'},
            {'session_id': 'session_2', 'start_time': '2024-01-02 14:00:00'}
        ]
        
        with patch('analytics.analytics_manager.AnalyticsManager') as mock_manager_class:
            mock_manager = Mock()
            mock_manager.get_session_history.return_value = mock_history
            mock_manager_class.return_value = mock_manager
            
            history = self.controller.get_session_history()
            
            self.assertEqual(len(history), 2)
            self.assertEqual(history[0]['session_id'], 'session_1')
    
    def test_get_general_statistics_with_data(self):
        """Testa obtenção de estatísticas gerais com dados."""
        with patch('analytics.analytics_manager.AnalyticsManager') as mock_manager_class:
            mock_manager = Mock()
            mock_manager.get_general_statistics.return_value = self.sample_statistics
            mock_manager_class.return_value = mock_manager
            
            stats = self.controller.get_general_statistics()
            
            self.assertEqual(stats['total_sessions'], 10)
            self.assertEqual(stats['average_session_duration'], 300.5)
    
    def test_display_path_statistics_with_data(self):
        """Testa exibição de estatísticas de caminhos."""
        with patch.object(self.controller, 'get_path_statistics', 
                         return_value=self.sample_path_stats):
            with patch('builtins.print') as mock_print:
                self.controller.display_path_statistics()
                
                # Verifica se imprimiu informações esperadas
                print_calls = [str(call) for call in mock_print.call_args_list]
                self.assertTrue(any('Total de caminhos: 5' in str(c) for c in print_calls))
                self.assertTrue(any('hunting_spot.json' in str(c) for c in print_calls))
    
    def test_display_session_history_empty(self):
        """Testa exibição de histórico vazio."""
        with patch.object(self.controller, 'get_session_history', return_value=[]):
            with patch('builtins.print') as mock_print:
                self.controller.display_session_history()
                
                print_calls = [str(call) for call in mock_print.call_args_list]
                self.assertTrue(any('Nenhum histórico' in str(c) for c in print_calls))
    
    def test_display_general_dashboard(self):
        """Testa exibição do dashboard geral."""
        with patch.object(self.controller, 'get_general_statistics', 
                         return_value=self.sample_statistics):
            with patch('builtins.print') as mock_print:
                self.controller.display_general_dashboard()
                
                print_calls = [str(call) for call in mock_print.call_args_list]
                self.assertTrue(any('Total de sessões: 10' in str(c) for c in print_calls))
                self.assertTrue(any('85.5%' in str(c) for c in print_calls))
    
    def test_export_report_json(self):
        """Testa exportação de relatório em JSON."""
        with patch('os.makedirs') as mock_makedirs:
            with patch('builtins.open', create=True) as mock_open_file:
                mock_file = MagicMock()
                mock_open_file.return_value.__enter__.return_value = mock_file
                
                with patch.object(self.controller, 'get_general_statistics', 
                                 return_value=self.sample_statistics):
                    with patch.object(self.controller, 'get_path_statistics', 
                                     return_value=self.sample_path_stats):
                        with patch.object(self.controller, 'get_session_history', 
                                         return_value=[]):
                            with patch('json.dump') as mock_json_dump:
                                result = self.controller.export_report('json')
                                
                                self.assertTrue(result)
                                # Aceita múltiplas chamadas devido a exist_ok=True
                                self.assertTrue(mock_makedirs.called)
                                mock_json_dump.assert_called_once()
    
    def test_export_report_menu_type(self):
        """Testa exportação usando o menu."""
        with patch.object(self.controller, 'export_analytics_data', 
                         return_value=True):
            result = self.controller.export_report('menu')
            
            self.assertTrue(result)
    
    @patch('builtins.input', side_effect=['0'])
    def test_run_interactive_dashboard_exit(self, mock_input):
        """Testa saída normal do dashboard interativo."""
        with patch.object(self.controller, 'show_dashboard', return_value=True):
            result = self.controller.run_interactive_dashboard()
            
            self.assertTrue(result)
    
    @patch('builtins.input', side_effect=['1', '0'])
    def test_run_interactive_dashboard_export(self, mock_input):
        """Testa exportação no dashboard interativo."""
        with patch.object(self.controller, 'show_dashboard', return_value=True):
            with patch.object(self.controller, 'export_analytics_data'):
                with patch('builtins.input', side_effect=['1', '', '0']):
                    result = self.controller.run_interactive_dashboard()
                    
                    self.assertTrue(result)
    
    @patch('builtins.input', side_effect=KeyboardInterrupt())
    def test_run_interactive_dashboard_interrupt(self, mock_input):
        """Testa interrupção do dashboard interativo."""
        with patch.object(self.controller, 'show_dashboard', return_value=True):
            result = self.controller.run_interactive_dashboard()
            
            self.assertTrue(result)
    
    def test_error_handling_in_methods(self):
        """Testa tratamento de erros em vários métodos."""
        # Simula erro no AnalyticsManager
        with patch('analytics.analytics_manager.AnalyticsManager') as mock_manager:
            mock_manager.side_effect = Exception("Manager error")
            
            # Testa que métodos retornam None ou valores padrão em caso de erro
            self.assertIsNone(self.controller.get_path_statistics())
            self.assertIsNone(self.controller.get_session_history())
            self.assertIsNone(self.controller.get_general_statistics())


if __name__ == '__main__':
    unittest.main()