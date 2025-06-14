"""
Testes unitários para FavoritesController.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from unittest.mock import Mock, patch, MagicMock, mock_open
import json
import tempfile
from datetime import datetime
from bot_core.controllers.favorites_controller import FavoritesController


class TestFavoritesController(unittest.TestCase):
    """Testes para o FavoritesController."""
    
    def setUp(self):
        """Configuração inicial para cada teste."""
        self.controller = FavoritesController()
        self.sample_favorites = {
            "favorites": {
                "1": {
                    "name": "Casa para Banco",
                    "path": "casa_banco.json",
                    "hotkey": "1",
                    "usage_count": 5,
                    "last_used": "2024-01-01 10:00:00"
                },
                "2": {
                    "name": "Hunting Spot",
                    "path": "hunting.json",
                    "hotkey": "2",
                    "usage_count": 10,
                    "last_used": "2024-01-02 15:30:00"
                }
            }
        }
    
    @patch('bot_core.controllers.favorites_controller.FavoritesManager')
    def test_list_favorites_empty(self, mock_manager_class):
        """Testa listagem de favoritos vazia."""
        mock_manager = Mock()
        mock_manager.list_favorites.return_value = []
        mock_manager_class.return_value = mock_manager
        
        controller = FavoritesController()
        favorites = controller.list_favorites()
        
        self.assertEqual(favorites, [])
        mock_manager.list_favorites.assert_called_once()
    
    @patch('bot_core.controllers.favorites_controller.FavoritesManager')
    def test_list_favorites_with_data(self, mock_manager_class):
        """Testa listagem de favoritos com dados."""
        mock_manager = Mock()
        mock_manager.list_favorites.return_value = [
            {'hotkey': '1', 'name': 'Fav1', 'path': 'path1.json'},
            {'hotkey': '2', 'name': 'Fav2', 'path': 'path2.json'}
        ]
        mock_manager_class.return_value = mock_manager
        
        controller = FavoritesController()
        favorites = controller.list_favorites()
        
        self.assertEqual(len(favorites), 2)
        self.assertEqual(favorites[0]['name'], 'Fav1')
    
    def test_add_favorite_success(self):
        """Testa adição bem-sucedida de favorito."""
        # Mock do favorites_manager já criado no controller
        with patch.object(self.controller.favorites_manager, 'add_favorite', return_value=True) as mock_add:
            with patch.object(self.controller, '_validate_hotkey', return_value=(True, "")):
                with patch('os.path.exists', return_value=True):  # Arquivo do caminho existe
                    result, message = self.controller.add_favorite('test.json', 'Test Path', '3')
                    
                    self.assertTrue(result)
                    # A mensagem real é "'Test Path' adicionado aos favoritos"
                    self.assertIn("adicionado aos favoritos", message)
                    # Verifica se add_favorite foi chamado
                    mock_add.assert_called_once()
    
    def test_remove_favorite_success(self):
        """Testa remoção bem-sucedida de favorito."""
        # Precisa ter um favorito para remover
        mock_favorite = {'name': 'Test', 'path': 'test.json', 'hotkey': '1'}
        
        # Mock list_favorites para retornar o favorito
        with patch.object(self.controller.favorites_manager, 'list_favorites', return_value=[mock_favorite]):
            # O FavoritesManager.remove_favorite retorna tupla (bool, str)
            with patch.object(self.controller.favorites_manager, 'remove_favorite', 
                            return_value=(True, "Favorito removido")) as mock_remove:
                # Testa remoção por nome 'Test' (remove_favorite busca por path ou name, não hotkey)
                result, message = self.controller.remove_favorite('Test')
                
                self.assertTrue(result)
                self.assertIn("removido dos favoritos", message)
                mock_remove.assert_called_once_with('test.json')
    
    def test_execute_favorite_success(self):
        """Testa execução bem-sucedida de favorito."""
        mock_favorite = {'name': 'Test', 'path': 'test.json', 'hotkey': '1'}
        
        # Mock list_favorites ao invés de favorites diretamente
        with patch.object(self.controller.favorites_manager, 'list_favorites', return_value=[mock_favorite]):
            with patch('os.path.exists', return_value=True):
                # Mock do PlaybackController (código real usa isso, não PathPlayer)
                mock_playback_controller = Mock()
                mock_playback_controller.play_path.return_value = (True, "Reprodução concluída")
                
                with patch('bot_core.controllers.playback_controller.PlaybackController', return_value=mock_playback_controller):
                    # Atualizar estatísticas de uso
                    with patch.object(self.controller.favorites_manager, 'increment_usage'):
                        result, message = self.controller.execute_favorite('1')
                        
                        self.assertTrue(result)
                        self.assertIn("executado", message)
    
    def test_execute_favorite_by_hotkey(self):
        """Testa execução de favorito por hotkey."""
        mock_favorite = {
            'hotkey': '1',
            'name': 'Test Favorite',
            'path': 'test.json'
        }
        
        # Mock list_favorites
        with patch.object(self.controller.favorites_manager, 'list_favorites', return_value=[mock_favorite]):
            with patch('os.path.exists', return_value=True):
                # Mock do PlaybackController
                mock_playback_controller = Mock()
                mock_playback_controller.play_path.return_value = (True, "Reprodução concluída")
                
                with patch('bot_core.controllers.playback_controller.PlaybackController', return_value=mock_playback_controller):
                    with patch.object(self.controller.favorites_manager, 'increment_usage') as mock_increment:
                        result, message = self.controller.execute_favorite('1')
                        
                        self.assertTrue(result)
                        self.assertIn("executado", message)
                        mock_increment.assert_called_once_with('test.json')
    
    def test_update_usage_statistics(self):
        """Testa obtenção de estatísticas de uso."""
        # Configura dados de teste
        with patch.object(self.controller, 'list_favorites', return_value=[
            {'name': 'Fav1', 'path': 'path1.json', 'hotkey': '1', 'usage_count': 10, 'file_exists': True},
            {'name': 'Fav2', 'path': 'path2.json', 'hotkey': '2', 'usage_count': 5, 'file_exists': False}
        ]):
            with patch.object(self.controller.favorites_manager, 'usage_stats', {'path1.json': 10, 'path2.json': 5}):
                stats = self.controller.get_usage_statistics()
                
                self.assertEqual(stats['total_favorites'], 2)
                self.assertEqual(stats['total_executions'], 15)
                self.assertEqual(stats['with_hotkeys'], 2)
                self.assertEqual(stats['missing_files'], 1)
    
    def test_get_usage_statistics_empty(self):
        """Testa obtenção de estatísticas sem favoritos."""
        with patch.object(self.controller, 'list_favorites', return_value=[]):
            stats = self.controller.get_usage_statistics()
            
            self.assertEqual(stats['total_favorites'], 0)
            self.assertEqual(stats['total_executions'], 0)
            self.assertIsNone(stats['most_used'])
            self.assertEqual(stats['with_hotkeys'], 0)
    
    def test_export_favorites_json(self):
        """Testa exportação de favoritos em JSON."""
        export_path = '/tmp/favorites_export.json'
        
        mock_favorites = [{'name': 'Fav1', 'path': 'path1.json'}]
        with patch.object(self.controller, 'list_favorites', return_value=mock_favorites):
            with patch('os.makedirs') as mock_makedirs:
                with patch('builtins.open', mock_open()) as mock_file:
                    result, message = self.controller.export_favorites(export_path)
                    
                    self.assertTrue(result)
                    self.assertIn("exportados", message)
                    mock_makedirs.assert_called_once()
    
    def test_export_favorites_with_empty_path(self):
        """Testa exportação quando path não tem diretório."""
        export_path = 'favorites_export.json'
        
        mock_favorites = [{'name': 'Fav1', 'path': 'path1.json'}]
        with patch.object(self.controller, 'list_favorites', return_value=mock_favorites):
            with patch('os.path.dirname', return_value=''):
                with patch('os.makedirs') as mock_makedirs:
                    with patch('builtins.open', mock_open()) as mock_file:
                        result, message = self.controller.export_favorites(export_path)
                        
                        self.assertTrue(result)
    
    def test_import_favorites_json_success(self):
        """Testa importação bem-sucedida de favoritos JSON."""
        import_data = {
            "favorites": [
                {
                    "name": "Imported Fav",
                    "path": "imported.json",
                    "hotkey": "3"
                }
            ]
        }
        
        with patch('os.path.exists', return_value=True):
            with patch('builtins.open', mock_open(read_data=json.dumps(import_data))):
                with patch.object(self.controller, 'add_favorite', return_value=(True, "ok")):
                    result, message = self.controller.import_favorites('/tmp/import.json')
                    
                    self.assertTrue(result)
                    self.assertIn("importados", message)
    
    def test_validate_hotkey_valid(self):
        """Testa validação de hotkey válida."""
        valid_hotkeys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0', 
                        'q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p', 'F1', 'F12']
        
        for hotkey in valid_hotkeys:
            result, msg = self.controller._validate_hotkey(hotkey)
            self.assertTrue(result, f"Hotkey '{hotkey}' deveria ser válida")
    
    def test_validate_hotkey_invalid(self):
        """Testa validação de hotkey inválida."""
        invalid_hotkeys = ['', '#', '@', 'ç', 'verylonghotkey']
        
        for hotkey in invalid_hotkeys:
            result, msg = self.controller._validate_hotkey(hotkey)
            self.assertFalse(result, f"Hotkey '{hotkey}' deveria ser inválida")
    
    def test_get_available_paths(self):
        """Testa obtenção de caminhos disponíveis."""
        # Mock dos caminhos totais
        all_paths = ['path1.json', 'path2.json', 'path3.json']
        # Mock dos favoritos
        favorites = [{'path': 'path1.json'}, {'path': 'path2.json'}]
        
        with patch('bot_core.controllers.path_controller.PathController') as mock_path_controller:
            mock_instance = Mock()
            mock_instance.list_paths.return_value = all_paths
            mock_path_controller.return_value = mock_instance
            
            with patch.object(self.controller.favorites_manager, 'list_favorites', return_value=favorites):
                available = self.controller.get_available_paths()
                
                self.assertEqual(len(available), 1)
                self.assertIn('path3.json', available)
    
    def test_list_favorites_with_usage_stats(self):
        """Testa listagem de favoritos com estatísticas de uso."""
        mock_favorites = [
            {'name': 'Fav1', 'path': 'path1.json', 'hotkey': '1'},
            {'name': 'Fav2', 'path': 'path2.json', 'hotkey': '2'}
        ]
        
        with patch.object(self.controller.favorites_manager, 'list_favorites', return_value=mock_favorites):
            with patch.object(self.controller.favorites_manager, 'usage_stats', {'path1.json': 5, 'path2.json': 10}):
                with patch('os.path.exists', return_value=True):
                    favorites = self.controller.list_favorites()
                    
                    self.assertEqual(len(favorites), 2)
                    self.assertEqual(favorites[0]['usage_count'], 5)
                    self.assertEqual(favorites[1]['usage_count'], 10)
                    self.assertTrue(favorites[0]['file_exists'])
    
    def test_import_favorites_invalid_format(self):
        """Testa importação com formato inválido."""
        import_data = {
            "invalid_key": "data"
        }
        
        with patch('os.path.exists', return_value=True):
            with patch('builtins.open', mock_open(read_data=json.dumps(import_data))):
                result, message = self.controller.import_favorites('/tmp/invalid.json')
                
                self.assertFalse(result)
                self.assertIn("inválido", message)


if __name__ == '__main__':
    unittest.main()