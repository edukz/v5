"""
Testes para o módulo config_utils - CRÍTICO para funcionamento do bot.
"""
import pytest
import json
import os
import tempfile
import shutil
from unittest.mock import patch, mock_open, MagicMock

# Adicionar diretório raiz ao path
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.config_utils import ConfigManager, get_config, load_config, save_config, DEFAULT_CONFIG


class TestConfigManager:
    """Testes para a classe ConfigManager."""
    
    @pytest.fixture
    def temp_config_file(self):
        """Cria arquivo de configuração temporário."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"module_name": "TestGame.exe", "custom_key": "custom_value"}, f)
            temp_path = f.name
        
        yield temp_path
        
        # Cleanup
        if os.path.exists(temp_path):
            os.remove(temp_path)
        if os.path.exists(f"{temp_path}.bak"):
            os.remove(f"{temp_path}.bak")
    
    @pytest.fixture
    def temp_dir(self):
        """Cria diretório temporário."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir
    
    def test_init_with_existing_config(self, temp_config_file):
        """Testa inicialização com arquivo de config existente."""
        manager = ConfigManager(temp_config_file)
        
        assert manager.config_path == temp_config_file
        assert manager.get("module_name") == "TestGame.exe"
        assert manager.get("custom_key") == "custom_value"
        # Valores padrão devem ser mesclados
        assert manager.get("include_z") == True
        assert manager.get("playback_delay") == 0.2
    
    def test_init_with_missing_config(self, temp_dir):
        """Testa inicialização quando arquivo não existe."""
        config_path = os.path.join(temp_dir, "non_existent.json")
        
        manager = ConfigManager(config_path)
        
        # Deve usar valores padrão
        assert manager.get("module_name") == "PokeAlliance_dx.exe"
        assert manager.get("include_z") == True
        assert manager.get("playback_delay") == 0.2
    
    def test_init_with_corrupted_json(self, temp_dir):
        """Testa inicialização com JSON corrompido."""
        config_path = os.path.join(temp_dir, "corrupted.json")
        with open(config_path, 'w') as f:
            f.write("{ invalid json }")
        
        manager = ConfigManager(config_path)
        
        # Deve usar valores padrão sem quebrar
        assert manager.get("module_name") == "PokeAlliance_dx.exe"
        assert manager.config == DEFAULT_CONFIG
    
    def test_config_migration(self, temp_dir):
        """Testa migração automática de config.json da raiz."""
        # Simular config.json na raiz
        old_cwd = os.getcwd()
        os.chdir(temp_dir)
        
        try:
            # Criar config.json na raiz
            old_config = {"module_name": "OldLocation.exe"}
            with open("config.json", 'w') as f:
                json.dump(old_config, f)
            
            # Criar diretório config
            os.makedirs("config", exist_ok=True)
            
            # Inicializar ConfigManager
            manager = ConfigManager("config/config.json")
            
            # Verificar migração
            assert not os.path.exists("config.json")  # Arquivo movido
            assert os.path.exists("config/config.json")  # Novo local
            assert manager.get("module_name") == "OldLocation.exe"
            
        finally:
            os.chdir(old_cwd)
    
    def test_get_simple_key(self, temp_config_file):
        """Testa obtenção de chave simples."""
        manager = ConfigManager(temp_config_file)
        
        assert manager.get("module_name") == "TestGame.exe"
        assert manager.get("non_existent") is None
        assert manager.get("non_existent", "default") == "default"
    
    def test_get_nested_key(self, temp_config_file):
        """Testa obtenção de chave aninhada."""
        manager = ConfigManager(temp_config_file)
        
        # Adicionar configuração aninhada
        manager.config["nested"] = {"level1": {"level2": "value"}}
        
        assert manager.get("nested.level1.level2") == "value"
        assert manager.get("nested.level1.non_existent") is None
        assert manager.get("nested.non_existent.level2", "default") == "default"
    
    def test_set_simple_key(self, temp_config_file):
        """Testa definição de chave simples."""
        manager = ConfigManager(temp_config_file)
        
        manager.set("new_key", "new_value")
        assert manager.get("new_key") == "new_value"
        
        # Sobrescrever existente
        manager.set("module_name", "NewGame.exe")
        assert manager.get("module_name") == "NewGame.exe"
    
    def test_set_nested_key(self, temp_config_file):
        """Testa definição de chave aninhada."""
        manager = ConfigManager(temp_config_file)
        
        # Criar estrutura aninhada
        manager.set("level1.level2.level3", "deep_value")
        assert manager.get("level1.level2.level3") == "deep_value"
        
        # Adicionar em estrutura existente
        manager.set("level1.level2.another", "another_value")
        assert manager.get("level1.level2.another") == "another_value"
        assert manager.get("level1.level2.level3") == "deep_value"
    
    def test_save_config_success(self, temp_config_file):
        """Testa salvamento bem-sucedido de configuração."""
        manager = ConfigManager(temp_config_file)
        manager.set("test_save", True)
        
        result = manager.save_config()
        assert result == True
        
        # Verificar se foi salvo
        with open(temp_config_file, 'r') as f:
            saved_config = json.load(f)
        
        assert saved_config["test_save"] == True
        assert saved_config["module_name"] == "TestGame.exe"
        
        # Verificar backup
        assert os.path.exists(f"{temp_config_file}.bak")
    
    def test_save_config_failure(self, temp_config_file):
        """Testa falha no salvamento."""
        manager = ConfigManager(temp_config_file)
        
        # Simular erro de escrita
        with patch("builtins.open", side_effect=PermissionError("No permission")):
            result = manager.save_config()
            assert result == False
    
    def test_get_pointer_chains(self, temp_config_file):
        """Testa obtenção de cadeias de ponteiros."""
        manager = ConfigManager(temp_config_file)
        
        # Sem pointer_chains definido
        assert manager.get_pointer_chains() == {}
        
        # Com pointer_chains
        chains = {
            "x": {"base_offset": 0x123456, "offsets": [0x10, 0x20]},
            "y": {"base_offset": 0x123457, "offsets": [0x10, 0x24]}
        }
        manager.set("pointer_chains", chains)
        assert manager.get_pointer_chains() == chains
    
    def test_get_module_name(self, temp_config_file):
        """Testa obtenção do nome do módulo."""
        manager = ConfigManager(temp_config_file)
        assert manager.get_module_name() == "TestGame.exe"
        
        # Sem module_name definido
        manager.config.pop("module_name")
        assert manager.get_module_name() == "PokeAlliance_dx.exe"
    
    def test_get_hotkey(self, temp_config_file):
        """Testa obtenção de hotkeys."""
        manager = ConfigManager(temp_config_file)
        
        # Hotkey padrão
        assert manager.get_hotkey("start_stop") == "F8"
        
        # Hotkey customizada
        manager.set("hotkeys.custom", "F10")
        assert manager.get_hotkey("custom") == "F10"
        
        # Hotkey não existente
        assert manager.get_hotkey("non_existent") is None
        assert manager.get_hotkey("non_existent", "F12") == "F12"


class TestGlobalFunctions:
    """Testes para funções globais do módulo."""
    
    @pytest.fixture
    def temp_config_file(self):
        """Cria arquivo de configuração temporário."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"module_name": "TestGame.exe", "custom_key": "custom_value"}, f)
            temp_path = f.name
        
        yield temp_path
        
        # Cleanup
        if os.path.exists(temp_path):
            os.remove(temp_path)
        if os.path.exists(f"{temp_path}.bak"):
            os.remove(f"{temp_path}.bak")
    
    @pytest.fixture
    def temp_dir(self):
        """Cria diretório temporário."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir
    
    def test_get_config_singleton(self, temp_config_file):
        """Testa que get_config retorna singleton."""
        config1 = get_config(temp_config_file)
        config2 = get_config(temp_config_file)
        
        assert config1 is config2
        
        # Mudando path deve criar nova instância
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({}, f)
            f.flush()
            temp_path = f.name
        
        try:
            config3 = get_config(temp_path)
            assert config3 is not config1
        finally:
            # Cleanup
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def test_load_config_function(self, temp_config_file):
        """Testa função load_config."""
        config = load_config(temp_config_file)
        
        assert isinstance(config, dict)
        assert config["module_name"] == "TestGame.exe"
        assert "include_z" in config  # Valor padrão mesclado
    
    def test_save_config_function(self, temp_dir):
        """Testa função save_config."""
        config_path = os.path.join(temp_dir, "test_save.json")
        config_data = {"test": True, "value": 123}
        
        result = save_config(config_data, config_path)
        assert result == True
        assert os.path.exists(config_path)
        
        # Verificar conteúdo
        with open(config_path, 'r') as f:
            saved = json.load(f)
        assert saved == config_data
    
    def test_save_config_with_backup(self, temp_dir):
        """Testa save_config com backup de arquivo existente."""
        config_path = os.path.join(temp_dir, "test_backup.json")
        
        # Criar arquivo original
        original = {"original": True}
        with open(config_path, 'w') as f:
            json.dump(original, f)
        
        # Salvar nova config
        new_config = {"new": True}
        result = save_config(new_config, config_path)
        
        assert result == True
        assert os.path.exists(f"{config_path}.bak")
        
        # Verificar backup
        with open(f"{config_path}.bak", 'r') as f:
            backup = json.load(f)
        assert backup == original


class TestEdgeCases:
    """Testes para casos extremos e condições de erro."""
    
    @pytest.fixture
    def temp_config_file(self):
        """Cria arquivo de configuração temporário."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"module_name": "TestGame.exe", "custom_key": "custom_value"}, f)
            temp_path = f.name
        
        yield temp_path
        
        # Cleanup
        if os.path.exists(temp_path):
            os.remove(temp_path)
        if os.path.exists(f"{temp_path}.bak"):
            os.remove(f"{temp_path}.bak")
    
    @pytest.fixture
    def temp_dir(self):
        """Cria diretório temporário."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir
    
    def test_empty_config_file(self, temp_dir):
        """Testa arquivo de config vazio."""
        config_path = os.path.join(temp_dir, "empty.json")
        open(config_path, 'w').close()  # Criar arquivo vazio
        
        manager = ConfigManager(config_path)
        # Deve usar defaults sem quebrar
        assert manager.config == DEFAULT_CONFIG
    
    def test_config_with_extra_fields(self, temp_dir):
        """Testa config com campos extras não definidos em DEFAULT_CONFIG."""
        config_path = os.path.join(temp_dir, "extra.json")
        extra_config = DEFAULT_CONFIG.copy()
        extra_config.update({
            "extra_field": "extra_value",
            "custom_settings": {"option1": True}
        })
        
        with open(config_path, 'w') as f:
            json.dump(extra_config, f)
        
        manager = ConfigManager(config_path)
        
        # Deve preservar campos extras
        assert manager.get("extra_field") == "extra_value"
        assert manager.get("custom_settings.option1") == True
        # E manter defaults
        assert manager.get("include_z") == True
    
    @patch('os.makedirs')
    def test_save_config_creates_directory(self, mock_makedirs, temp_dir):
        """Testa que save_config cria diretório se necessário."""
        config_path = os.path.join(temp_dir, "subdir", "config.json")
        
        save_config({"test": True}, config_path)
        
        mock_makedirs.assert_called_once_with(
            os.path.dirname(config_path), 
            exist_ok=True
        )
    
    def test_concurrent_access_safety(self, temp_config_file):
        """Testa segurança em acesso concorrente (básico)."""
        manager1 = ConfigManager(temp_config_file)
        manager2 = ConfigManager(temp_config_file)
        
        manager1.set("concurrent1", "value1")
        manager2.set("concurrent2", "value2")
        
        # Salvar ambos
        manager1.save_config()
        manager2.save_config()
        
        # Recarregar e verificar
        manager3 = ConfigManager(temp_config_file)
        # O último a salvar deve prevalecer
        assert manager3.get("concurrent2") == "value2"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])