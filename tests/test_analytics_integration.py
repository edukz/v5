"""
Testes para o módulo integration do sistema de analytics.
"""

import pytest
import os
import sys
import tempfile
from unittest.mock import patch, MagicMock, call
from datetime import datetime, timedelta
import inspect

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analytics.integration import (
    track_path_execution,
    with_analytics_session,
    PathPlayerAnalyticsHook,
    create_analytics_dashboard,
    export_analytics_menu
)
from analytics.analytics_manager import AnalyticsManager
from analytics.storage import AnalyticsStorage


class TestTrackPathExecutionDecorator:
    """Testes para o decorator track_path_execution."""
    
    @pytest.fixture
    def mock_analytics_manager(self):
        """Mock do analytics_manager."""
        with patch('analytics.integration.analytics_manager') as mock:
            # Configurar mock do context manager
            mock_tracker = MagicMock()
            mock_context = MagicMock()
            mock_context.__enter__.return_value = mock_tracker
            mock_context.__exit__.return_value = None
            mock.track_path_execution.return_value = mock_context
            
            yield mock, mock_tracker
    
    def test_decorator_basic_function(self, mock_analytics_manager):
        """Testa decorator em função básica."""
        mock_manager, mock_tracker = mock_analytics_manager
        
        @track_path_execution("test_path.json")
        def simple_function():
            return "success"
        
        result = simple_function()
        
        assert result == "success"
        mock_manager.track_path_execution.assert_called_once_with("test_path.json", 0)
    
    def test_decorator_with_total_actions(self, mock_analytics_manager):
        """Testa decorator com total_actions."""
        mock_manager, mock_tracker = mock_analytics_manager
        
        @track_path_execution("test_path.json")
        def function_with_actions(total_actions=100):
            return total_actions
        
        result = function_with_actions(total_actions=50)
        
        assert result == 50
        mock_manager.track_path_execution.assert_called_once_with("test_path.json", 50)
    
    def test_decorator_passes_tracker(self, mock_analytics_manager):
        """Testa decorator passando tracker como parâmetro."""
        mock_manager, mock_tracker = mock_analytics_manager
        
        @track_path_execution("test_path.json")
        def function_with_tracker(analytics_tracker=None):
            return analytics_tracker
        
        result = function_with_tracker()
        
        assert result == mock_tracker
    
    def test_decorator_handles_exception(self, mock_analytics_manager):
        """Testa decorator com exceção."""
        mock_manager, mock_tracker = mock_analytics_manager
        
        @track_path_execution("error_path.json")
        def function_with_error():
            raise ValueError("Test error")
        
        with pytest.raises(ValueError):
            function_with_error()
        
        mock_manager.record_error.assert_called_once_with("Test error", "error_path.json")
    
    def test_decorator_preserves_function_metadata(self):
        """Testa se decorator preserva metadados da função."""
        @track_path_execution("test.json")
        def documented_function():
            """This is a documented function."""
            pass
        
        assert documented_function.__name__ == "documented_function"
        assert documented_function.__doc__ == "This is a documented function."


class TestWithAnalyticsSessionDecorator:
    """Testes para o decorator with_analytics_session."""
    
    @pytest.fixture
    def mock_analytics_manager(self):
        """Mock do analytics_manager."""
        with patch('analytics.integration.analytics_manager') as mock:
            mock.start_session.return_value = "session-123"
            yield mock
    
    def test_session_lifecycle(self, mock_analytics_manager):
        """Testa ciclo de vida da sessão."""
        @with_analytics_session
        def main_function():
            return "completed"
        
        result = main_function()
        
        assert result == "completed"
        mock_analytics_manager.start_session.assert_called_once()
        mock_analytics_manager.end_session.assert_called_once()
    
    def test_session_cleanup_on_exception(self, mock_analytics_manager):
        """Testa cleanup da sessão em caso de exceção."""
        @with_analytics_session
        def failing_function():
            raise RuntimeError("Test error")
        
        with pytest.raises(RuntimeError):
            failing_function()
        
        # Deve finalizar sessão mesmo com erro
        mock_analytics_manager.end_session.assert_called_once()
    
    @patch('analytics.integration.logger')
    def test_session_logging(self, mock_logger, mock_analytics_manager):
        """Testa logs da sessão."""
        @with_analytics_session
        def logged_function():
            pass
        
        logged_function()
        
        # Verificar logs
        assert mock_logger.info.call_count == 2
        mock_logger.info.assert_any_call("Sessão de analytics iniciada: session-123")
        mock_logger.info.assert_any_call("Sessão de analytics finalizada")


class TestPathPlayerAnalyticsHook:
    """Testes para PathPlayerAnalyticsHook."""
    
    @pytest.fixture
    def hook(self):
        """Cria hook para testes."""
        return PathPlayerAnalyticsHook("test_path.json", 100)
    
    @pytest.fixture
    def mock_analytics_manager(self):
        """Mock do analytics_manager."""
        with patch('analytics.integration.analytics_manager') as mock:
            mock_tracker = MagicMock()
            mock_context = MagicMock()
            mock_context.__enter__.return_value = mock_tracker
            mock.track_path_execution.return_value = mock_context
            yield mock, mock_tracker, mock_context
    
    def test_initialization(self, hook):
        """Testa inicialização do hook."""
        assert hook.path_name == "test_path.json"
        assert hook.total_actions == 100
        assert hook.tracker is None
        assert hook.actions_executed == 0
        assert hook.total_distance == 0.0
    
    def test_on_start(self, hook, mock_analytics_manager):
        """Testa início da execução."""
        mock_manager, mock_tracker, mock_context = mock_analytics_manager
        
        hook.on_start()
        
        assert hook.tracker == mock_tracker
        assert hook.context_manager == mock_context
        mock_manager.track_path_execution.assert_called_once_with(
            "test_path.json", 100
        )
    
    def test_on_action_executed(self, hook, mock_analytics_manager):
        """Testa execução de ação."""
        _, mock_tracker, _ = mock_analytics_manager
        hook.on_start()
        
        hook.on_action_executed("move", True)
        hook.on_action_executed("click", True)
        
        assert hook.actions_executed == 2
        assert mock_tracker.update.call_count == 2
        mock_tracker.update.assert_called_with(actions_executed=2)
    
    def test_on_move(self, hook, mock_analytics_manager):
        """Testa movimento."""
        _, mock_tracker, _ = mock_analytics_manager
        hook.on_start()
        
        hook.on_move((100, 100), (103, 105))
        
        # Distância Manhattan: |103-100| + |105-100| = 3 + 5 = 8
        assert hook.total_distance == 8.0
        mock_tracker.update.assert_called_with(distance=8.0)
    
    def test_on_obstacle_detected(self, hook, mock_analytics_manager):
        """Testa detecção de obstáculo."""
        _, mock_tracker, _ = mock_analytics_manager
        hook.on_start()
        
        hook.on_obstacle_detected()
        
        mock_tracker.add_obstacle.assert_called_once()
    
    def test_on_cache_operations(self, hook, mock_analytics_manager):
        """Testa operações de cache."""
        _, mock_tracker, _ = mock_analytics_manager
        hook.on_start()
        
        hook.on_cache_hit()
        hook.on_cache_hit()
        hook.on_cache_miss()
        
        assert mock_tracker.add_cache_hit.call_count == 2
        assert mock_tracker.add_cache_miss.call_count == 1
    
    def test_on_error(self, hook, mock_analytics_manager):
        """Testa tratamento de erro."""
        mock_manager, _, _ = mock_analytics_manager
        
        error = ValueError("Test error")
        hook.on_error(error)
        
        mock_manager.record_error.assert_called_once_with("Test error", "test_path.json")
    
    def test_on_complete_success(self, hook, mock_analytics_manager):
        """Testa conclusão bem-sucedida."""
        _, mock_tracker, mock_context = mock_analytics_manager
        hook.on_start()
        
        # Simular algumas ações
        hook.on_action_executed("move", True)
        hook.on_move((0, 0), (10, 10))
        
        hook.on_complete(success=True)
        
        # Verificar atualização final
        mock_tracker.update.assert_called_with(
            actions_executed=1,
            distance=20.0
        )
        
        # Verificar saída do context manager
        mock_context.__exit__.assert_called_once_with(None, None, None)
    
    def test_on_complete_failure(self, hook, mock_analytics_manager):
        """Testa conclusão com falha."""
        _, mock_tracker, mock_context = mock_analytics_manager
        mock_tracker.metric = MagicMock()
        hook.on_start()
        
        hook.on_complete(success=False)
        
        # Verificar que success foi marcado como False
        assert mock_tracker.metric.success == False


class TestCreateAnalyticsDashboard:
    """Testes para create_analytics_dashboard."""
    
    @patch('analytics.integration.analytics_manager')
    @patch('builtins.print')
    def test_dashboard_display(self, mock_print, mock_manager):
        """Testa exibição do dashboard."""
        # Dados mock
        mock_data = {
            'global': {
                'total_sessions': '10',
                'total_paths': '50',
                'total_time': '2h 30m',
                'success_rate': '95.5%',
                'total_distance': '1234.5km'
            },
            'top_paths': [
                {
                    'name': 'path1.json',
                    'executions': '20',
                    'success_rate': '100%',
                    'avg_duration': '45s'
                }
            ],
            'recent_sessions': [
                {
                    'start': '2024-01-20T10:30:00',
                    'duration': '30m',
                    'paths': '5',
                    'errors': '0'
                }
            ]
        }
        mock_manager.get_dashboard_data.return_value = mock_data
        
        create_analytics_dashboard()
        
        # Verificar que dados foram exibidos
        mock_manager.get_dashboard_data.assert_called_once()
        assert mock_print.call_count > 10  # Várias linhas impressas
        
        # Verificar conteúdo específico
        print_calls = [call[0][0] for call in mock_print.call_args_list]
        assert any("ANALYTICS DASHBOARD" in str(call) for call in print_calls)
        assert any("path1.json" in str(call) for call in print_calls)
    
    @patch('analytics.integration.analytics_manager')
    @patch('builtins.print')
    def test_dashboard_empty_data(self, mock_print, mock_manager):
        """Testa dashboard com dados vazios."""
        mock_data = {
            'global': {
                'total_sessions': '0',
                'total_paths': '0',
                'total_time': '0s',
                'success_rate': '0%',
                'total_distance': '0km'
            },
            'top_paths': [],
            'recent_sessions': []
        }
        mock_manager.get_dashboard_data.return_value = mock_data
        
        create_analytics_dashboard()
        
        # Deve exibir sem erros mesmo com dados vazios
        mock_manager.get_dashboard_data.assert_called_once()


class TestExportAnalyticsMenu:
    """Testes para export_analytics_menu."""
    
    @patch('analytics.integration.analytics_manager')
    @patch('builtins.input')
    @patch('builtins.print')
    def test_export_csv(self, mock_print, mock_input, mock_manager):
        """Testa exportação para CSV."""
        mock_input.return_value = '1'
        mock_manager.export_analytics.return_value = 'analytics_export.csv'
        
        export_analytics_menu()
        
        mock_manager.export_analytics.assert_called_once_with('csv')
        
        # Verificar mensagem de sucesso
        print_calls = [call[0][0] for call in mock_print.call_args_list]
        assert any("analytics_export.csv" in str(call) for call in print_calls)
    
    @patch('analytics.integration.analytics_manager')
    @patch('builtins.input')
    @patch('builtins.print')
    def test_export_json(self, mock_print, mock_input, mock_manager):
        """Testa exportação para JSON."""
        mock_input.return_value = '2'
        mock_manager.export_analytics.return_value = 'analytics_export.json'
        
        export_analytics_menu()
        
        mock_manager.export_analytics.assert_called_once_with('json')
    
    @patch('builtins.input')
    @patch('builtins.print')
    def test_cancel_export(self, mock_print, mock_input):
        """Testa cancelamento da exportação."""
        mock_input.return_value = '0'
        
        export_analytics_menu()
        
        # Não deve ter erros
        print_calls = [call[0][0] for call in mock_print.call_args_list]
        assert any("EXPORTAR ANALYTICS" in str(call) for call in print_calls)
    
    @patch('analytics.integration.analytics_manager')
    @patch('builtins.input')
    @patch('builtins.print')
    def test_export_error_handling(self, mock_print, mock_input, mock_manager):
        """Testa tratamento de erro na exportação."""
        mock_input.return_value = '1'
        mock_manager.export_analytics.side_effect = Exception("Export failed")
        
        export_analytics_menu()
        
        # Verificar mensagem de erro
        print_calls = [call[0][0] for call in mock_print.call_args_list]
        assert any("Export failed" in str(call) for call in print_calls)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])