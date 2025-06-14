"""
Testes para o sistema de favoritos do PokeTibia Bot.
"""
import sys
import os
# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import json
import tempfile
from datetime import datetime
from favorites.favorites_manager import FavoritesManager


class TestFavoritesManager:
    """Testes para o FavoritesManager."""
    
    @pytest.fixture
    def temp_favorites_file(self):
        """Cria um arquivo temporário para testes."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
        yield temp_path
        # Cleanup
        if os.path.exists(temp_path):
            os.unlink(temp_path)
    
    @pytest.fixture
    def favorites_manager(self, temp_favorites_file):
        """Cria uma instância do FavoritesManager para testes."""
        return FavoritesManager(temp_favorites_file)
    
    @pytest.fixture
    def mock_paths(self, tmp_path):
        """Cria diretório paths mockado com alguns arquivos."""
        paths_dir = tmp_path / "paths"
        paths_dir.mkdir()
        
        # Cria alguns arquivos de path para teste
        (paths_dir / "hause.json").write_text('[]')
        (paths_dir / "TC.json").write_text('[]')
        (paths_dir / "test_path.json").write_text('[]')
        
        # Muda temporariamente o diretório de trabalho
        original_cwd = os.getcwd()
        os.chdir(tmp_path)
        yield paths_dir
        os.chdir(original_cwd)
    
    def test_init_creates_file(self, favorites_manager, temp_favorites_file):
        """Testa se o arquivo de favoritos é criado na inicialização."""
        assert os.path.exists(temp_favorites_file)
        
        with open(temp_favorites_file, 'r') as f:
            data = json.load(f)
            assert 'favorites' in data
            assert 'usage_stats' in data
            assert data['favorites'] == []
    
    def test_add_favorite_success(self, favorites_manager, mock_paths):
        """Testa adição bem-sucedida de favorito."""
        success, msg = favorites_manager.add_favorite('hause.json', 'Casa', '1')
        
        assert success is True
        assert 'adicionado aos favoritos' in msg
        assert len(favorites_manager.favorites) == 1
        
        fav = favorites_manager.favorites[0]
        assert fav['path'] == 'hause.json'
        assert fav['alias'] == 'Casa'
        assert fav['hotkey'] == '1'
    
    def test_add_favorite_without_alias(self, favorites_manager, mock_paths):
        """Testa adição de favorito sem alias (usa nome do arquivo)."""
        success, msg = favorites_manager.add_favorite('TC.json')
        
        assert success is True
        assert favorites_manager.favorites[0]['alias'] == 'TC'
    
    def test_add_favorite_path_not_found(self, favorites_manager):
        """Testa adição de favorito com caminho inexistente."""
        success, msg = favorites_manager.add_favorite('nao_existe.json')
        
        assert success is False
        assert 'não encontrado' in msg
    
    def test_add_duplicate_favorite(self, favorites_manager, mock_paths):
        """Testa tentativa de adicionar favorito duplicado."""
        favorites_manager.add_favorite('hause.json', 'Casa')
        success, msg = favorites_manager.add_favorite('hause.json', 'Casa Duplicada')
        
        assert success is False
        assert 'já está nos favoritos' in msg
    
    def test_hotkey_validation(self, favorites_manager, mock_paths):
        """Testa validação de hotkeys."""
        # Hotkey inválida (letra)
        success, msg = favorites_manager.add_favorite('hause.json', hotkey='a')
        assert success is False
        assert 'deve ser um número entre 1 e 9' in msg
        
        # Hotkey inválida (0)
        success, msg = favorites_manager.add_favorite('hause.json', hotkey='0')
        assert success is False
        
        # Hotkey inválida (10)
        success, msg = favorites_manager.add_favorite('hause.json', hotkey='10')
        assert success is False
        
        # Hotkey válida
        success, msg = favorites_manager.add_favorite('hause.json', hotkey='5')
        assert success is True
    
    def test_hotkey_conflict(self, favorites_manager, mock_paths):
        """Testa detecção de conflito de hotkeys."""
        favorites_manager.add_favorite('hause.json', 'Casa', '1')
        success, msg = favorites_manager.add_favorite('TC.json', 'TC', '1')
        
        assert success is False
        assert 'já está em uso' in msg
    
    def test_remove_favorite(self, favorites_manager, mock_paths):
        """Testa remoção de favorito."""
        favorites_manager.add_favorite('hause.json', 'Casa', '1')
        
        # Remove por path
        success, msg = favorites_manager.remove_favorite('hause.json')
        assert success is True
        assert len(favorites_manager.favorites) == 0
        
        # Tenta remover inexistente
        success, msg = favorites_manager.remove_favorite('nao_existe.json')
        assert success is False
    
    def test_remove_by_alias_and_hotkey(self, favorites_manager, mock_paths):
        """Testa remoção por alias e hotkey."""
        favorites_manager.add_favorite('hause.json', 'Casa', '1')
        favorites_manager.add_favorite('TC.json', 'Centro', '2')
        
        # Remove por alias
        success, msg = favorites_manager.remove_favorite('Casa')
        assert success is True
        assert len(favorites_manager.favorites) == 1
        
        # Remove por hotkey
        success, msg = favorites_manager.remove_favorite('2')
        assert success is True
        assert len(favorites_manager.favorites) == 0
    
    def test_get_favorite_by_hotkey(self, favorites_manager, mock_paths):
        """Testa busca de favorito por hotkey."""
        favorites_manager.add_favorite('hause.json', 'Casa', '1')
        
        fav = favorites_manager.get_favorite_by_hotkey('1')
        assert fav is not None
        assert fav['path'] == 'hause.json'
        
        fav = favorites_manager.get_favorite_by_hotkey('2')
        assert fav is None
    
    def test_list_favorites_sort_by_usage(self, favorites_manager, mock_paths):
        """Testa listagem ordenada por uso."""
        favorites_manager.add_favorite('hause.json', 'Casa')
        favorites_manager.add_favorite('TC.json', 'Centro')
        
        # Simula uso
        favorites_manager.increment_usage('TC.json')
        favorites_manager.increment_usage('TC.json')
        favorites_manager.increment_usage('hause.json')
        
        favs = favorites_manager.list_favorites(sort_by='usage')
        assert favs[0]['path'] == 'TC.json'  # Mais usado
        assert favs[1]['path'] == 'hause.json'
    
    def test_list_favorites_sort_by_name(self, favorites_manager, mock_paths):
        """Testa listagem ordenada por nome."""
        favorites_manager.add_favorite('TC.json', 'Centro')
        favorites_manager.add_favorite('hause.json', 'Casa')
        
        favs = favorites_manager.list_favorites(sort_by='name')
        assert favs[0]['alias'] == 'Casa'
        assert favs[1]['alias'] == 'Centro'
    
    def test_update_hotkey(self, favorites_manager, mock_paths):
        """Testa atualização de hotkey."""
        favorites_manager.add_favorite('hause.json', 'Casa', '1')
        
        # Atualiza para nova hotkey
        success, msg = favorites_manager.update_hotkey('Casa', '9')
        assert success is True
        assert favorites_manager.favorites[0]['hotkey'] == '9'
        
        # Remove hotkey
        success, msg = favorites_manager.update_hotkey('Casa', None)
        assert success is True
        assert favorites_manager.favorites[0]['hotkey'] is None
    
    def test_get_available_hotkeys(self, favorites_manager, mock_paths):
        """Testa obtenção de hotkeys disponíveis."""
        # Todas disponíveis inicialmente
        available = favorites_manager.get_available_hotkeys()
        assert len(available) == 9
        assert '1' in available
        assert '9' in available
        
        # Usa algumas
        favorites_manager.add_favorite('hause.json', 'Casa', '1')
        favorites_manager.add_favorite('TC.json', 'Centro', '5')
        
        available = favorites_manager.get_available_hotkeys()
        assert len(available) == 7
        assert '1' not in available
        assert '5' not in available
        assert '2' in available
    
    def test_persistence(self, temp_favorites_file, mock_paths):
        """Testa persistência dos dados."""
        # Primeira instância
        fm1 = FavoritesManager(temp_favorites_file)
        fm1.add_favorite('hause.json', 'Casa', '1')
        fm1.increment_usage('hause.json')
        
        # Segunda instância (deve carregar os dados)
        fm2 = FavoritesManager(temp_favorites_file)
        assert len(fm2.favorites) == 1
        assert fm2.favorites[0]['alias'] == 'Casa'
        assert fm2.usage_stats['hause.json'] == 1