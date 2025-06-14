"""
Testes para o módulo health_check - CRÍTICO para detecção de problemas.
"""

import pytest
import os
import sys
import json
import tempfile
from unittest.mock import patch, MagicMock, mock_open, PropertyMock
from datetime import datetime

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.health_check import HealthCheck, run_startup_checks


class TestHealthCheckInit:
    """Testes para inicialização do HealthCheck."""
    
    @patch('utils.health_check.HealthCheck.load_config')
    def test_initialization(self, mock_load_config):
        """Testa inicialização básica."""
        mock_config = {"test": "config"}
        mock_load_config.return_value = mock_config
        
        health = HealthCheck()
        
        assert health.memory_manager is None
        assert health.last_check is None
        assert health.last_position is None
        assert health.stuck_counter == 0
        assert health.config == mock_config
        mock_load_config.assert_called_once()
    
    def test_load_config_success(self):
        """Testa carregamento bem-sucedido de configuração."""
        test_config = {
            "module_name": "TestGame.exe",
            "pointer_chains": {"x": {}, "y": {}, "z": {}}
        }
        
        with patch('builtins.open', mock_open(read_data=json.dumps(test_config))):
            health = HealthCheck()
            config = health.load_config()
            
            assert config == test_config
    
    @patch('utils.health_check.logger')
    def test_load_config_failure(self, mock_logger):
        """Testa falha no carregamento de configuração."""
        with patch('builtins.open', side_effect=FileNotFoundError()):
            health = HealthCheck()
            config = health.load_config()
            
            assert config == {}
            mock_logger.error.assert_called()


class TestGameRunningCheck:
    """Testes para verificação de processo do jogo."""
    
    @patch('psutil.process_iter')
    def test_game_running_found(self, mock_process_iter):
        """Testa quando o jogo está rodando."""
        mock_proc = MagicMock()
        mock_proc.info = {'name': 'PokeAlliance_dx.exe'}
        mock_process_iter.return_value = [mock_proc]
        
        health = HealthCheck()
        result = health.check_game_running()
        
        assert result == True
    
    @patch('psutil.process_iter')
    def test_game_not_running(self, mock_process_iter):
        """Testa quando o jogo não está rodando."""
        mock_proc1 = MagicMock()
        mock_proc1.info = {'name': 'chrome.exe'}
        mock_proc2 = MagicMock()
        mock_proc2.info = {'name': 'notepad.exe'}
        mock_process_iter.return_value = [mock_proc1, mock_proc2]
        
        health = HealthCheck()
        result = health.check_game_running()
        
        assert result == False
    
    @patch('psutil.process_iter')
    def test_game_running_empty_process_list(self, mock_process_iter):
        """Testa com lista vazia de processos."""
        mock_process_iter.return_value = []
        
        health = HealthCheck()
        result = health.check_game_running()
        
        assert result == False


class TestMemoryAddressValidation:
    """Testes para validação de endereços de memória."""
    
    @pytest.fixture
    def mock_memory_manager(self):
        """Mock do SimpleMemoryManager."""
        with patch('utils.health_check.SimpleMemoryManager') as mock:
            yield mock
    
    @pytest.fixture
    def mock_get_coordinates(self):
        """Mock da função get_coordinates_from_memory."""
        with patch('movement.movement_utils_simple.get_coordinates_from_memory') as mock:
            yield mock
    
    def test_validate_addresses_success(self, mock_memory_manager, mock_get_coordinates):
        """Testa validação bem-sucedida de endereços."""
        mock_get_coordinates.return_value = {"x": 5000, "y": 3000, "z": 7}
        
        health = HealthCheck()
        health.config = {"module_name": "TestGame.exe"}
        
        success, message = health.validate_memory_addresses()
        
        assert success == True
        assert "Coordenadas válidas" in message
        assert "X=5000" in message
    
    def test_validate_addresses_null_coordinates(self, mock_memory_manager, mock_get_coordinates):
        """Testa quando coordenadas são nulas."""
        mock_get_coordinates.return_value = {"x": None, "y": None, "z": None}
        
        health = HealthCheck()
        health.config = {"module_name": "TestGame.exe"}
        
        success, message = health.validate_memory_addresses()
        
        assert success == False
        assert "Não foi possível ler coordenadas" in message
    
    def test_validate_addresses_x_out_of_range(self, mock_memory_manager, mock_get_coordinates):
        """Testa coordenada X fora do range."""
        mock_get_coordinates.return_value = {"x": 15000, "y": 3000, "z": 7}
        
        health = HealthCheck()
        health.config = {"module_name": "TestGame.exe"}
        
        success, message = health.validate_memory_addresses()
        
        assert success == False
        assert "Coordenada X fora do range" in message
        assert "15000" in message
    
    def test_validate_addresses_y_out_of_range(self, mock_memory_manager, mock_get_coordinates):
        """Testa coordenada Y fora do range."""
        mock_get_coordinates.return_value = {"x": 5000, "y": -100, "z": 7}
        
        health = HealthCheck()
        health.config = {"module_name": "TestGame.exe"}
        
        success, message = health.validate_memory_addresses()
        
        assert success == False
        assert "Coordenada Y fora do range" in message
    
    def test_validate_addresses_z_out_of_range(self, mock_memory_manager, mock_get_coordinates):
        """Testa coordenada Z fora do range."""
        mock_get_coordinates.return_value = {"x": 5000, "y": 3000, "z": 20}
        
        health = HealthCheck()
        health.config = {"module_name": "TestGame.exe"}
        
        success, message = health.validate_memory_addresses()
        
        assert success == False
        assert "Coordenada Z fora do range" in message
        assert "20" in message
    
    def test_validate_addresses_exception(self, mock_memory_manager, mock_get_coordinates):
        """Testa tratamento de exceção."""
        mock_get_coordinates.side_effect = Exception("Memory read error")
        
        health = HealthCheck()
        health.config = {"module_name": "TestGame.exe"}
        
        success, message = health.validate_memory_addresses()
        
        assert success == False
        assert "Erro ao validar" in message
        assert "Memory read error" in message
    
    @patch('logging.getLogger')
    def test_validate_addresses_suppresses_logs(self, mock_get_logger, mock_memory_manager, mock_get_coordinates):
        """Testa que logs do memory manager são suprimidos."""
        mock_logger = MagicMock()
        mock_get_logger.return_value = mock_logger
        mock_get_coordinates.return_value = {"x": 5000, "y": 3000, "z": 7}
        
        health = HealthCheck()
        health.config = {"module_name": "TestGame.exe"}
        
        health.validate_memory_addresses()
        
        # Deve ter mudado o nível temporariamente
        # Import do módulo logging necessário
        import logging
        mock_logger.setLevel.assert_any_call(logging.WARNING)


class TestStuckDetection:
    """Testes para detecção de travamento."""
    
    def test_detect_stuck_first_position(self):
        """Testa primeira posição (não stuck)."""
        health = HealthCheck()
        current_pos = {"x": 100, "y": 200, "z": 7}
        
        is_stuck = health.detect_stuck(current_pos)
        
        assert is_stuck == False
        assert health.last_position == current_pos
        assert health.stuck_counter == 0
    
    def test_detect_stuck_position_changed(self):
        """Testa quando posição muda (não stuck)."""
        health = HealthCheck()
        health.last_position = {"x": 100, "y": 200, "z": 7}
        health.stuck_counter = 2
        
        new_pos = {"x": 101, "y": 200, "z": 7}
        is_stuck = health.detect_stuck(new_pos)
        
        assert is_stuck == False
        assert health.stuck_counter == 0  # Reset
        assert health.last_position == new_pos
    
    def test_detect_stuck_same_position(self):
        """Testa mesma posição múltiplas vezes."""
        health = HealthCheck()
        pos = {"x": 100, "y": 200, "z": 7}
        
        # Primeira vez
        assert health.detect_stuck(pos) == False
        assert health.stuck_counter == 0
        
        # Segunda vez - mesma posição
        assert health.detect_stuck(pos) == False
        assert health.stuck_counter == 1
        
        # Terceira vez - mesma posição
        assert health.detect_stuck(pos) == False
        assert health.stuck_counter == 2
        
        # Quarta vez - STUCK!
        assert health.detect_stuck(pos) == True
        assert health.stuck_counter == 3
    
    def test_detect_stuck_z_change_ignored(self):
        """Testa que mudança apenas em Z ainda conta como stuck."""
        health = HealthCheck()
        health.last_position = {"x": 100, "y": 200, "z": 7}
        
        # Mesma X,Y mas Z diferente
        new_pos = {"x": 100, "y": 200, "z": 8}
        is_stuck = health.detect_stuck(new_pos)
        
        assert is_stuck == False  # Primeira vez
        assert health.stuck_counter == 1  # Aumentou porque X,Y não mudaram


class TestFullSystemCheck:
    """Testes para verificação completa do sistema."""
    
    @pytest.fixture
    def mock_dependencies(self):
        """Mock de todas as dependências."""
        with patch.multiple('utils.health_check.HealthCheck',
                          check_game_running=MagicMock(return_value=True),
                          validate_memory_addresses=MagicMock(return_value=(True, "OK"))):
            with patch('os.path.exists') as mock_exists:
                yield mock_exists
    
    def test_full_check_all_ok(self, mock_dependencies):
        """Testa quando tudo está OK."""
        mock_dependencies.return_value = True  # Todos os arquivos existem
        
        health = HealthCheck()
        health.config = {"pointer_chains": {"x": {}, "y": {}, "z": {}}}
        
        ok, results = health.full_system_check()
        
        assert ok == True
        assert results["overall_status"] == True
        assert "timestamp" in results
        assert len(results["checks"]) > 0
    
    def test_full_check_game_not_running(self, mock_dependencies):
        """Testa quando jogo não está rodando."""
        mock_dependencies.return_value = True
        
        with patch.object(HealthCheck, 'check_game_running', return_value=False):
            health = HealthCheck()
            health.config = {"pointer_chains": {"x": {}, "y": {}, "z": {}}}
            
            ok, results = health.full_system_check()
            
            assert ok == False
            assert results["checks"]["game_running"]["status"] == False
    
    def test_full_check_missing_files(self, mock_dependencies):
        """Testa quando arquivos estão faltando."""
        # config existe, mas paths não
        mock_dependencies.side_effect = lambda x: x == "config/config.json"
        
        health = HealthCheck()
        health.config = {"pointer_chains": {"x": {}, "y": {}, "z": {}}}
        
        ok, results = health.full_system_check()
        
        assert ok == False
        assert results["checks"]["file_paths/"]["status"] == False
        assert results["checks"]["file_saved_states/"]["status"] == False
    
    def test_full_check_invalid_config(self, mock_dependencies):
        """Testa quando configuração é inválida."""
        mock_dependencies.return_value = True
        
        health = HealthCheck()
        health.config = {}  # Sem pointer_chains
        
        ok, results = health.full_system_check()
        
        assert ok == False
        assert results["checks"]["configuration"]["status"] == False
        assert "incompleta" in results["checks"]["configuration"]["message"]
    
    def test_full_check_memory_validation_skipped(self):
        """Testa que validação de memória é pulada se jogo não está rodando."""
        with patch.object(HealthCheck, 'check_game_running', return_value=False):
            health = HealthCheck()
            health.config = {"pointer_chains": {}}
            
            ok, results = health.full_system_check()
            
            # Não deve ter check de memory_addresses
            assert "memory_addresses" not in results["checks"]


class TestStatusReport:
    """Testes para relatório de status."""
    
    @patch('builtins.print')
    def test_print_status_report_all_ok(self, mock_print):
        """Testa impressão quando tudo OK."""
        with patch.object(HealthCheck, 'full_system_check') as mock_check:
            mock_check.return_value = (True, {
                "timestamp": "2024-01-01T10:00:00",
                "checks": {
                    "game_running": {"status": True, "message": "Game is running"},
                    "memory_addresses": {"status": True, "message": "Memory OK"}
                },
                "overall_status": True
            })
            
            health = HealthCheck()
            health.print_status_report()
            
            # Verificar que imprimiu informações corretas
            print_calls = [call[0][0] for call in mock_print.call_args_list]
            assert any("HEALTH CHECK" in str(call) for call in print_calls)
            assert any("✅" in str(call) for call in print_calls)
            assert any("SISTEMA OK" in str(call) for call in print_calls)
    
    @patch('builtins.print')
    def test_print_status_report_with_errors(self, mock_print):
        """Testa impressão com erros."""
        with patch.object(HealthCheck, 'full_system_check') as mock_check:
            mock_check.return_value = (False, {
                "timestamp": "2024-01-01T10:00:00",
                "checks": {
                    "game_running": {"status": False, "message": "Game not found"},
                    "memory_addresses": {"status": True, "message": "Memory OK"}
                },
                "overall_status": False
            })
            
            health = HealthCheck()
            health.print_status_report()
            
            print_calls = [call[0][0] for call in mock_print.call_args_list]
            assert any("❌" in str(call) for call in print_calls)
            assert any("PROBLEMAS DETECTADOS" in str(call) for call in print_calls)
            assert any("resolva os problemas" in str(call).lower() for call in print_calls)


class TestAutoRecovery:
    """Testes para recuperação automática."""
    
    @patch('os.makedirs')
    @patch('os.path.exists')
    @patch('utils.health_check.logger')
    def test_auto_recovery_creates_directories(self, mock_logger, mock_exists, mock_makedirs):
        """Testa criação de diretórios faltantes."""
        mock_exists.return_value = False
        
        with patch.object(HealthCheck, 'full_system_check', return_value=(True, {})):
            health = HealthCheck()
            result = health.auto_recovery_attempt()
            
            # Deve tentar criar os 3 diretórios
            assert mock_makedirs.call_count == 3
            mock_makedirs.assert_any_call("paths")
            mock_makedirs.assert_any_call("saved_states")
            mock_makedirs.assert_any_call("logs")
            
            assert result == True
    
    @patch('os.makedirs')
    @patch('os.path.exists')
    @patch('utils.health_check.logger')
    def test_auto_recovery_handles_mkdir_error(self, mock_logger, mock_exists, mock_makedirs):
        """Testa tratamento de erro ao criar diretório."""
        mock_exists.return_value = False
        mock_makedirs.side_effect = PermissionError("No permission")
        
        with patch.object(HealthCheck, 'full_system_check', return_value=(False, {})):
            health = HealthCheck()
            result = health.auto_recovery_attempt()
            
            # Deve logar erros
            assert mock_logger.error.call_count >= 3
            assert result == False
    
    @patch('utils.health_check.SimpleMemoryManager')
    def test_auto_recovery_reinitializes_memory(self, mock_memory_manager):
        """Testa reinicialização do memory manager."""
        with patch.object(HealthCheck, 'full_system_check', return_value=(True, {})):
            with patch('os.path.exists', return_value=True):
                health = HealthCheck()
                health.config = {"module_name": "TestGame.exe"}
                
                result = health.auto_recovery_attempt()
                
                # Deve tentar criar novo memory manager
                # O nome padrão usado é do GAME_PROCESS_NAME
                mock_memory_manager.assert_called_with("PokeAlliance_dx.exe")
    
    def test_auto_recovery_reloads_config(self):
        """Testa recarregamento de configuração."""
        with patch.object(HealthCheck, 'load_config') as mock_load:
            with patch.object(HealthCheck, 'full_system_check', return_value=(True, {})):
                with patch('os.path.exists', return_value=True):
                    mock_load.return_value = {"new": "config"}
                    
                    health = HealthCheck()
                    health.config = {"old": "config"}
                    
                    health.auto_recovery_attempt()
                    
                    # Config deve ser recarregada
                    assert health.config == {"new": "config"}


class TestRunStartupChecks:
    """Testes para função run_startup_checks."""
    
    @patch('utils.health_check.HealthCheck')
    def test_startup_checks_success(self, mock_health_class):
        """Testa verificação bem-sucedida na inicialização."""
        mock_health = MagicMock()
        mock_health.full_system_check.return_value = (True, {})
        mock_health_class.return_value = mock_health
        
        result = run_startup_checks(verbose=False)
        
        assert result == True
        mock_health.full_system_check.assert_called_once()
    
    @patch('utils.health_check.HealthCheck')
    @patch('builtins.print')
    def test_startup_checks_with_recovery(self, mock_print, mock_health_class):
        """Testa inicialização com recuperação necessária."""
        mock_health = MagicMock()
        mock_health.full_system_check.side_effect = [(False, {}), (True, {})]
        mock_health.auto_recovery_attempt.return_value = True
        mock_health_class.return_value = mock_health
        
        result = run_startup_checks(verbose=True)
        
        assert result == True
        mock_health.auto_recovery_attempt.assert_called_once()
        
        # Verificar mensagens
        print_calls = [call[0][0] for call in mock_print.call_args_list]
        assert any("recuperação" in str(call).lower() for call in print_calls)
    
    @patch('utils.health_check.HealthCheck')
    @patch('builtins.print')
    def test_startup_checks_recovery_fails(self, mock_print, mock_health_class):
        """Testa quando recuperação falha."""
        mock_health = MagicMock()
        mock_health.full_system_check.return_value = (False, {})
        mock_health.auto_recovery_attempt.return_value = False
        mock_health_class.return_value = mock_health
        
        result = run_startup_checks(verbose=True)
        
        assert result == False
        
        print_calls = [call[0][0] for call in mock_print.call_args_list]
        assert any("falhou" in str(call).lower() for call in print_calls)
    
    @patch('utils.health_check.HealthCheck')
    def test_startup_checks_verbose_mode(self, mock_health_class):
        """Testa modo verbose."""
        mock_health = MagicMock()
        mock_health.full_system_check.return_value = (True, {})
        mock_health_class.return_value = mock_health
        
        # Com verbose
        run_startup_checks(verbose=True)
        mock_health.print_status_report.assert_called_once()
        
        # Sem verbose
        mock_health.reset_mock()
        run_startup_checks(verbose=False)
        mock_health.print_status_report.assert_not_called()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])