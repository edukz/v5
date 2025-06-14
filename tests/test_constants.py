"""
Testes para o módulo constants - Verifica integridade das constantes do sistema.
"""
import pytest
import os
import sys

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import constants


class TestDirectoryConstants:
    """Testes para constantes de diretórios."""
    
    def test_directory_constants_are_strings(self):
        """Verifica que todas as constantes de diretório são strings."""
        assert isinstance(constants.PATHS_DIR, str)
        assert isinstance(constants.SAVED_STATES_DIR, str)
        assert isinstance(constants.CONFIG_DIR, str)
        assert isinstance(constants.LOGS_DIR, str)
    
    def test_directory_constants_values(self):
        """Verifica valores específicos dos diretórios."""
        assert constants.PATHS_DIR == "paths"
        assert constants.SAVED_STATES_DIR == "saved_states"
        assert constants.CONFIG_DIR == "config"
        assert constants.LOGS_DIR == "logs"
    
    def test_no_absolute_paths(self):
        """Garante que não há caminhos absolutos hardcoded."""
        dirs = [constants.PATHS_DIR, constants.SAVED_STATES_DIR, 
                constants.CONFIG_DIR, constants.LOGS_DIR]
        
        for dir_path in dirs:
            assert not os.path.isabs(dir_path), f"{dir_path} não deve ser caminho absoluto"
            assert not dir_path.startswith("/"), f"{dir_path} não deve começar com /"
            assert not dir_path.startswith("\\"), f"{dir_path} não deve começar com \\"
            assert ":" not in dir_path, f"{dir_path} não deve conter drive letter"


class TestFileConstants:
    """Testes para constantes de arquivos."""
    
    def test_file_constants_are_strings(self):
        """Verifica que constantes de arquivo são strings."""
        assert isinstance(constants.DEFAULT_CONFIG_FILE, str)
        assert isinstance(constants.DEFAULT_LOG_FILE, str)
    
    def test_file_extensions(self):
        """Verifica extensões corretas dos arquivos."""
        assert constants.DEFAULT_CONFIG_FILE.endswith(".json")
        assert constants.DEFAULT_LOG_FILE.endswith(".log")
    
    def test_config_file_in_config_dir(self):
        """Verifica que arquivo de config está no diretório correto."""
        assert constants.DEFAULT_CONFIG_FILE.startswith(constants.CONFIG_DIR)


class TestGameConstants:
    """Testes para constantes relacionadas ao jogo."""
    
    def test_game_process_name(self):
        """Verifica nome do processo do jogo."""
        assert isinstance(constants.GAME_PROCESS_NAME, str)
        assert constants.GAME_PROCESS_NAME.endswith(".exe")
        assert len(constants.GAME_PROCESS_NAME) > 4  # Mais que apenas ".exe"


class TestHotkeys:
    """Testes para teclas de atalho."""
    
    def test_hotkeys_is_dict(self):
        """Verifica que HOTKEYS é um dicionário."""
        assert isinstance(constants.HOTKEYS, dict)
        assert len(constants.HOTKEYS) > 0
    
    def test_required_hotkeys_exist(self):
        """Verifica que hotkeys essenciais existem."""
        required = ["START_STOP", "PAUSE_RESUME", "STOP"]
        for key in required:
            assert key in constants.HOTKEYS, f"Hotkey {key} é obrigatória"
    
    def test_hotkey_values_are_valid(self):
        """Verifica que valores de hotkeys são válidos."""
        for name, key in constants.HOTKEYS.items():
            assert isinstance(key, str), f"Hotkey {name} deve ser string"
            assert len(key) > 0, f"Hotkey {name} não pode ser vazia"
            
            # Verificar formato comum (F1-F12, ESC, letras/números)
            valid_formats = (
                key.startswith("F") and key[1:].isdigit(),  # F1-F12
                key == "ESC",
                key.isalnum(),  # Letras ou números
                key in ["SPACE", "ENTER", "TAB", "SHIFT", "CTRL", "ALT"]
            )
            assert any(valid_formats), f"Hotkey {name}={key} tem formato inválido"
    
    def test_no_duplicate_hotkeys(self):
        """Verifica que não há hotkeys duplicadas."""
        values = list(constants.HOTKEYS.values())
        assert len(values) == len(set(values)), "Hotkeys não devem ter valores duplicados"


class TestActionTypes:
    """Testes para tipos de ação."""
    
    def test_action_types_is_dict(self):
        """Verifica estrutura de ACTION_TYPES."""
        assert isinstance(constants.ACTION_TYPES, dict)
        assert len(constants.ACTION_TYPES) >= 3  # move, click, wait
    
    def test_required_actions_exist(self):
        """Verifica ações obrigatórias."""
        required = ["MOVE", "CLICK", "WAIT"]
        for action in required:
            assert action in constants.ACTION_TYPES, f"Ação {action} é obrigatória"
    
    def test_action_values_lowercase(self):
        """Verifica que valores são lowercase para consistência."""
        for name, value in constants.ACTION_TYPES.items():
            assert value.islower(), f"Valor de {name} deve ser lowercase"


class TestMouseButtons:
    """Testes para botões do mouse."""
    
    def test_mouse_buttons_structure(self):
        """Verifica estrutura de MOUSE_BUTTONS."""
        assert isinstance(constants.MOUSE_BUTTONS, dict)
        assert len(constants.MOUSE_BUTTONS) >= 3  # left, right, middle
    
    def test_standard_buttons_exist(self):
        """Verifica botões padrão."""
        required = ["LEFT", "RIGHT", "MIDDLE"]
        for button in required:
            assert button in constants.MOUSE_BUTTONS
            assert constants.MOUSE_BUTTONS[button].islower()


class TestTimeouts:
    """Testes para timeouts e delays."""
    
    def test_timeouts_structure(self):
        """Verifica estrutura de DEFAULT_TIMEOUTS."""
        assert isinstance(constants.DEFAULT_TIMEOUTS, dict)
        assert len(constants.DEFAULT_TIMEOUTS) > 0
    
    def test_timeout_values_are_numeric(self):
        """Verifica que todos os timeouts são numéricos."""
        for name, value in constants.DEFAULT_TIMEOUTS.items():
            assert isinstance(value, (int, float)), f"{name} deve ser numérico"
            assert value > 0, f"{name} deve ser positivo"
    
    def test_reasonable_timeout_values(self):
        """Verifica que timeouts têm valores razoáveis."""
        for name, value in constants.DEFAULT_TIMEOUTS.items():
            assert 0.001 <= value <= 10, f"{name}={value} está fora do range razoável"
    
    def test_timeout_relationships(self):
        """Verifica relações lógicas entre timeouts."""
        # PLAYBACK_TIMEOUT deve ser maior que PLAYBACK_DELAY
        assert constants.DEFAULT_TIMEOUTS["PLAYBACK_TIMEOUT"] > \
               constants.DEFAULT_TIMEOUTS["PLAYBACK_DELAY"]


class TestLimits:
    """Testes para limites do sistema."""
    
    def test_limits_structure(self):
        """Verifica estrutura de LIMITS."""
        assert isinstance(constants.LIMITS, dict)
        assert len(constants.LIMITS) > 0
    
    def test_limit_values_are_positive(self):
        """Verifica que limites são positivos."""
        for name, value in constants.LIMITS.items():
            assert isinstance(value, (int, float)), f"{name} deve ser numérico"
            assert value > 0, f"{name} deve ser positivo"
    
    def test_reasonable_limits(self):
        """Verifica limites razoáveis para evitar problemas."""
        # Recursão não deve ser muito profunda
        assert 1 <= constants.LIMITS["MAX_RECURSION_DEPTH"] <= 20
        
        # Retry não deve ser excessivo
        assert 1 <= constants.LIMITS["MAX_RETRY_ATTEMPTS"] <= 10
        
        # Cache não deve ser muito grande (memória)
        assert 10 <= constants.LIMITS["CACHE_MAX_SIZE"] <= 10000
        
        # TTL do cache em segundos
        assert 0.1 <= constants.LIMITS["CACHE_TTL"] <= 3600


class TestMessages:
    """Testes para mensagens do sistema."""
    
    def test_messages_structure(self):
        """Verifica estrutura de MESSAGES."""
        assert isinstance(constants.MESSAGES, dict)
        assert len(constants.MESSAGES) > 0
    
    def test_message_values_are_strings(self):
        """Verifica que todas as mensagens são strings."""
        for name, message in constants.MESSAGES.items():
            assert isinstance(message, str), f"{name} deve ser string"
            assert len(message) > 0, f"{name} não pode ser vazia"
    
    def test_message_placeholders(self):
        """Verifica placeholders em mensagens."""
        # PRESS_PAUSE tem placeholder
        assert "{}" in constants.MESSAGES["PRESS_PAUSE"]
    
    def test_no_hardcoded_keys_in_messages(self):
        """Verifica que mensagens não hardcodam teclas (exceto F7)."""
        # F7 é exceção porque está em PRESS_TURBO
        for name, message in constants.MESSAGES.items():
            if name != "PRESS_TURBO":
                # Não deve ter F1-F12 hardcoded
                for i in range(1, 13):
                    assert f"F{i}" not in message or name == "PRESS_TURBO", \
                           f"{name} não deve hardcodar tecla F{i}"


class TestConstantsIntegrity:
    """Testes de integridade geral das constantes."""
    
    def test_no_mutable_defaults(self):
        """Verifica que não há mutáveis como valores default."""
        # Isso é importante para evitar bugs sutis
        all_constants = [
            constants.HOTKEYS,
            constants.ACTION_TYPES,
            constants.MOUSE_BUTTONS,
            constants.DEFAULT_TIMEOUTS,
            constants.LIMITS,
            constants.MESSAGES
        ]
        
        for const_dict in all_constants:
            for key, value in const_dict.items():
                # Valores devem ser imutáveis (str, int, float, tuple)
                assert isinstance(value, (str, int, float, tuple)), \
                       f"{key} tem tipo mutável: {type(value)}"
    
    def test_constants_are_uppercase(self):
        """Verifica que nomes de constantes seguem convenção UPPER_CASE."""
        module_attrs = dir(constants)
        
        for attr in module_attrs:
            if not attr.startswith("_"):  # Ignorar atributos privados
                value = getattr(constants, attr)
                # Se é uma constante (não é função/classe)
                if not callable(value) and not isinstance(value, type):
                    assert attr.isupper(), f"Constante {attr} deve ser UPPER_CASE"
    
    def test_fallback_mouse_pos_is_tuple(self):
        """Verifica FALLBACK_MOUSE_POS."""
        assert isinstance(constants.FALLBACK_MOUSE_POS, tuple)
        assert len(constants.FALLBACK_MOUSE_POS) == 2
        assert all(isinstance(coord, int) for coord in constants.FALLBACK_MOUSE_POS)
        assert all(coord >= 0 for coord in constants.FALLBACK_MOUSE_POS)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])