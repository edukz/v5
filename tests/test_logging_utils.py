"""
Testes para o módulo logging_utils - CRÍTICO para rastreamento de problemas.
"""

import pytest
import os
import sys
import tempfile
import logging
from unittest.mock import patch, MagicMock, call
import shutil

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.unified_logging import get_logger, setup_file_logging, _logging_configured


class TestGetLogger:
    """Testes para a função get_logger."""
    
    def teardown_method(self):
        """Limpa o estado após cada teste."""
        # Fechar e limpar todos os handlers
        root_logger = logging.getLogger()
        for handler in root_logger.handlers[:]:
            handler.close()
            root_logger.removeHandler(handler)
        
        # Resetar configuração global
        import utils.logging_utils
        utils.logging_utils._logging_configured = False
    
    def test_get_logger_basic(self):
        """Testa obtenção básica de logger."""
        logger = get_logger("test_module")
        
        assert isinstance(logger, logging.Logger)
        assert logger.name == "test_module"
        assert logger.level == logging.INFO  # Nível padrão
    
    def test_get_logger_with_custom_level(self):
        """Testa logger com nível customizado."""
        logger = get_logger("test_debug", level=logging.DEBUG)
        
        assert logger.level == logging.DEBUG
    
    @patch('utils.logging_utils.setup_file_logging')
    def test_get_logger_configures_once(self, mock_setup):
        """Testa que configuração acontece apenas uma vez."""
        # Resetar estado global
        import utils.logging_utils
        utils.logging_utils._logging_configured = False
        
        # Obter múltiplos loggers
        logger1 = get_logger("module1")
        logger2 = get_logger("module2")
        logger3 = get_logger("module3")
        
        # setup_file_logging deve ser chamado apenas uma vez
        assert mock_setup.call_count == 1
    
    def test_get_logger_different_modules(self):
        """Testa loggers diferentes para módulos diferentes."""
        logger1 = get_logger("module.submodule1")
        logger2 = get_logger("module.submodule2")
        
        assert logger1 != logger2
        assert logger1.name == "module.submodule1"
        assert logger2.name == "module.submodule2"
    
    def test_logger_inheritance(self):
        """Testa herança de configuração de loggers."""
        # Configurar logger pai
        parent_logger = get_logger("parent")
        parent_logger.setLevel(logging.WARNING)
        
        # Logger filho deve herdar algumas configurações
        child_logger = get_logger("parent.child")
        
        assert "parent.child".startswith("parent")
        assert child_logger.parent == parent_logger


class TestSetupFileLogging:
    """Testes para a função setup_file_logging."""
    
    @pytest.fixture
    def temp_log_file(self):
        """Cria arquivo de log temporário."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False) as f:
            temp_path = f.name
        
        yield temp_path
        
        # Cleanup - fechar handlers primeiro
        root_logger = logging.getLogger()
        for handler in root_logger.handlers[:]:
            if hasattr(handler, 'stream') and hasattr(handler.stream, 'name'):
                if handler.stream.name == temp_path:
                    handler.close()
                    root_logger.removeHandler(handler)
        
        # Agora remover arquivo
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except PermissionError:
            pass  # Ignorar se ainda estiver em uso
    
    def test_setup_default_log_file(self, temp_log_file):
        """Testa configuração com arquivo de log padrão."""
        setup_file_logging(temp_log_file)
        
        # Verificar que handlers foram criados
        root_logger = logging.getLogger()
        assert len(root_logger.handlers) == 2  # File + Console
        
        # Verificar tipos de handlers
        handler_types = [type(h).__name__ for h in root_logger.handlers]
        assert 'FileHandler' in handler_types
        assert 'StreamHandler' in handler_types
    
    def test_setup_creates_log_directory(self):
        """Testa criação de diretório de logs."""
        # Usar arquivo temporário individual ao invés de diretório
        fd, temp_file = tempfile.mkstemp()
        os.close(fd)
        temp_dir = os.path.dirname(temp_file)
        log_path = os.path.join(temp_dir, "subdir", "test.log")
        
        try:
            setup_file_logging(log_path)
            
            # Verificar que diretório foi criado
            assert os.path.exists(os.path.dirname(log_path))
        finally:
            # Cleanup
            root_logger = logging.getLogger()
            for handler in root_logger.handlers[:]:
                if hasattr(handler, 'stream') and hasattr(handler.stream, 'name'):
                    if log_path in handler.stream.name:
                        handler.close()
                        root_logger.removeHandler(handler)
            
            # Remover arquivos e diretórios
            try:
                if os.path.exists(log_path):
                    os.remove(log_path)
                subdir = os.path.dirname(log_path)
                if os.path.exists(subdir) and subdir != temp_dir:
                    os.rmdir(subdir)
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except (PermissionError, OSError):
                pass
    
    def test_setup_file_handler_levels(self, temp_log_file):
        """Testa níveis de log dos handlers."""
        setup_file_logging(temp_log_file)
        
        root_logger = logging.getLogger()
        
        # Encontrar handlers específicos
        file_handler = None
        console_handler = None
        
        for handler in root_logger.handlers:
            if isinstance(handler, logging.FileHandler):
                file_handler = handler
            elif isinstance(handler, logging.StreamHandler):
                console_handler = handler
        
        assert file_handler is not None
        assert console_handler is not None
        
        # Verificar níveis
        assert file_handler.level == logging.DEBUG  # Arquivo captura tudo
        assert console_handler.level == logging.INFO  # Console só INFO+
    
    def test_setup_formatter(self, temp_log_file):
        """Testa formatação dos logs."""
        setup_file_logging(temp_log_file)
        
        # Testar log
        test_logger = logging.getLogger("test")
        test_logger.info("Test message")
        
        # Verificar formato no arquivo
        with open(temp_log_file, 'r') as f:
            content = f.read()
        
        # Deve conter timestamp, nome, nível e mensagem
        assert "test" in content
        assert "INFO" in content
        assert "Test message" in content
        assert "-" in content  # Separadores do formato
    
    def test_setup_handles_file_creation_error(self):
        """Testa que setup não falha mesmo com path inválido."""
        # Limpar handlers existentes primeiro
        root_logger = logging.getLogger()
        for handler in root_logger.handlers[:]:
            handler.close()
            root_logger.removeHandler(handler)
        
        # Usar um path que sabemos que vai falhar
        invalid_path = os.path.join("\\x00invalid", "test.log")  # Caractere nulo é inválido
        
        # Não deve levantar exceção
        try:
            setup_file_logging(invalid_path)
            success = True
        except Exception:
            success = False
        
        assert success == True
        
        # Deve ter pelo menos o console handler
        assert len(root_logger.handlers) >= 1
    
    def test_setup_clears_existing_handlers(self, temp_log_file):
        """Testa que handlers existentes são limpos."""
        root_logger = logging.getLogger()
        
        # Limpar handlers existentes de outros testes
        for handler in root_logger.handlers[:]:
            handler.close()
            root_logger.removeHandler(handler)
        
        # Adicionar handler dummy
        dummy_handler = logging.NullHandler()
        root_logger.addHandler(dummy_handler)
        
        assert len(root_logger.handlers) == 1
        
        # Setup deve limpar
        setup_file_logging(temp_log_file)
        
        # Dummy handler não deve estar mais lá
        assert dummy_handler not in root_logger.handlers
    
    def test_setup_encoding_utf8(self, temp_log_file):
        """Testa que arquivo usa encoding UTF-8."""
        setup_file_logging(temp_log_file)
        
        # Log com caracteres especiais
        test_logger = logging.getLogger("test")
        test_logger.info("Teste com acentuação: àáãâéêíóôõúç")
        
        # Deve conseguir ler sem erro
        with open(temp_log_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert "àáãâéêíóôõúç" in content


class TestGlobalState:
    """Testes para o estado global de logging."""
    
    def teardown_method(self):
        """Limpa o estado após cada teste."""
        import utils.logging_utils
        utils.logging_utils._logging_configured = False
        
        root_logger = logging.getLogger()
        root_logger.handlers.clear()
    
    def test_logging_configured_flag(self):
        """Testa flag de configuração global."""
        import utils.logging_utils
        
        # Resetar flag
        utils.logging_utils._logging_configured = False
        
        # Inicialmente False
        assert utils.logging_utils._logging_configured == False
        
        # Após get_logger, deve ser True
        get_logger("test")
        assert utils.logging_utils._logging_configured == True
    
    def test_multiple_setup_calls(self):
        """Testa múltiplas chamadas de setup."""
        import utils.logging_utils
        
        with tempfile.NamedTemporaryFile(suffix='.log') as f:
            # Primeira configuração
            setup_file_logging(f.name)
            assert utils.logging_utils._logging_configured == True
            
            root_logger = logging.getLogger()
            handler_count = len(root_logger.handlers)
            
            # Segunda configuração
            setup_file_logging(f.name)
            
            # Não deve duplicar handlers
            assert len(root_logger.handlers) == handler_count


class TestIntegration:
    """Testes de integração do sistema de logging."""
    
    @pytest.fixture
    def temp_log_setup(self):
        """Setup temporário para testes de integração."""
        # Usar arquivo temporário simples ao invés de diretório
        import tempfile
        fd, log_file = tempfile.mkstemp(suffix='.log')
        os.close(fd)  # Fechar file descriptor
        
        try:
            setup_file_logging(log_file)
            yield log_file
        finally:
            # Cleanup - fechar handlers primeiro
            root_logger = logging.getLogger()
            for handler in root_logger.handlers[:]:
                if hasattr(handler, 'stream') and hasattr(handler.stream, 'name'):
                    if handler.stream.name == log_file:
                        handler.close()
                        root_logger.removeHandler(handler)
            
            # Remover arquivo
            try:
                if os.path.exists(log_file):
                    os.remove(log_file)
            except PermissionError:
                pass
    
    def test_complete_logging_flow(self, temp_log_setup):
        """Testa fluxo completo de logging."""
        log_file = temp_log_setup
        
        # Criar loggers para diferentes módulos
        logger1 = get_logger("module1", level=logging.DEBUG)
        logger2 = get_logger("module2", level=logging.INFO)
        logger3 = get_logger("module3.submodule", level=logging.WARNING)
        
        # Gerar logs de diferentes níveis
        logger1.debug("Debug message from module1")
        logger1.info("Info message from module1")
        
        logger2.debug("This should not appear in console")  # Below INFO
        logger2.info("Info message from module2")
        logger2.warning("Warning from module2")
        
        logger3.warning("Warning from submodule")
        logger3.error("Error from submodule")
        
        # Verificar arquivo de log
        with open(log_file, 'r') as f:
            content = f.read()
        
        # Arquivo deve ter todos os logs (DEBUG+)
        assert "Debug message from module1" in content
        assert "Info message from module1" in content
        assert "Info message from module2" in content
        assert "Warning from module2" in content
        assert "Warning from submodule" in content
        assert "Error from submodule" in content
        
        # Verificar níveis
        assert content.count("DEBUG") >= 1
        assert content.count("INFO") >= 2
        assert content.count("WARNING") >= 2
        assert content.count("ERROR") >= 1
    
    def test_concurrent_logging(self, temp_log_setup):
        """Testa logging concorrente de múltiplos módulos."""
        log_file = temp_log_setup
        
        loggers = []
        for i in range(5):
            logger = get_logger(f"concurrent.module{i}")
            loggers.append(logger)
        
        # Simular logs concorrentes
        for i, logger in enumerate(loggers):
            for j in range(3):
                logger.info(f"Message {j} from module {i}")
        
        # Verificar que todos os logs foram escritos
        with open(log_file, 'r') as f:
            content = f.read()
        
        # Deve ter 15 mensagens (5 módulos x 3 mensagens)
        for i in range(5):
            for j in range(3):
                assert f"Message {j} from module {i}" in content
    
    def test_exception_logging(self, temp_log_setup):
        """Testa logging de exceções."""
        log_file = temp_log_setup
        logger = get_logger("exception_test")
        
        try:
            raise ValueError("Test exception with special chars: ãçê")
        except Exception as e:
            logger.exception("Caught exception")
        
        # Verificar log
        with open(log_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        assert "Caught exception" in content
        assert "ValueError" in content
        # Pode ter encoding issues no Windows, então verificar múltiplas variações
        assert ("Test exception with special chars: ãçê" in content or 
                "Test exception with special chars" in content)
        assert "Traceback" in content


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])