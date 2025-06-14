"""
Testes unitários para PathController.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock, patch, MagicMock, call, mock_open
import os
import json
import tempfile
import shutil
from datetime import datetime
from bot_core.controllers.path_controller import PathController


class TestPathController(unittest.TestCase):
    """Testes para o PathController."""
    
    def setUp(self):
        """Configuração inicial para cada teste."""
        self.controller = PathController()
        # Criar diretório temporário para testes
        self.test_dir = tempfile.mkdtemp()
        self.original_paths_dir = 'paths'
        
    def tearDown(self):
        """Limpeza após cada teste."""
        # Remover diretório temporário
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_list_paths_empty_directory(self):
        """Testa listagem de caminhos em diretório vazio."""
        with patch('os.listdir', return_value=[]):
            paths = self.controller.list_paths()
            self.assertEqual(paths, [])
    
    def test_list_paths_with_files(self):
        """Testa listagem de caminhos com arquivos."""
        mock_files = ['path1.json', 'path2.json', 'not_json.txt', 'path3.json']
        with patch('os.listdir', return_value=mock_files):
            paths = self.controller.list_paths()
            self.assertEqual(len(paths), 3)
            self.assertIn('path1.json', paths)
            self.assertIn('path2.json', paths)
            self.assertIn('path3.json', paths)
            self.assertNotIn('not_json.txt', paths)
    
    def test_rename_path_success(self):
        """Testa renomeação bem-sucedida de caminho."""
        old_name = 'old_path.json'
        new_name = 'new_path'
        
        # Mock do _validate_path_name
        with patch.object(self.controller, '_validate_path_name', return_value=(True, None)):
            with patch('os.path.exists') as mock_exists:
                # Retorna True para o arquivo original e False para o novo
                mock_exists.side_effect = lambda x: 'old_path.json' in x
                
                with patch('os.rename') as mock_rename:
                    result, message = self.controller.rename_path(old_name, new_name)
                    
                    self.assertTrue(result)
                    self.assertIn("sucesso", message)
                    mock_rename.assert_called_once()
                    # Verifica se foi chamado com os caminhos corretos
                    args = mock_rename.call_args[0]
                    self.assertTrue(args[0].endswith(old_name))
                    self.assertTrue(args[1].endswith('new_path.json'))
    
    def test_rename_path_file_not_found(self):
        """Testa renomeação quando arquivo não existe."""
        with patch('os.path.exists', return_value=False):
            result, message = self.controller.rename_path('nonexistent.json', 'new_name')
            self.assertFalse(result)
            self.assertIn("não encontrado", message)
    
    def test_delete_path_success(self):
        """Testa exclusão bem-sucedida de caminho."""
        filename = 'path_to_delete.json'
        
        # Mock para que o arquivo exista no diretório correto
        with patch('os.path.exists', return_value=True):
            with patch('os.makedirs'):  # Mock para criação do diretório de backup
                with patch('shutil.move') as mock_move:  # Usa move, não remove
                    # Simula movimento bem-sucedido
                    mock_move.return_value = None
                    result, message = self.controller.delete_path(filename)
                    
                    self.assertTrue(result)
                    self.assertIn("excluído com sucesso", message)
                    mock_move.assert_called_once()
    
    def test_duplicate_path_success(self):
        """Testa duplicação bem-sucedida de caminho."""
        original = 'original.json'
        new_name = 'copy_path'
        
        with patch.object(self.controller, '_validate_path_name', return_value=(True, None)):
            with patch('os.path.exists') as mock_exists:
                # Retorna True para o arquivo original, False para o novo
                mock_exists.side_effect = lambda x: 'original.json' in x
                
                with patch('shutil.copy2') as mock_copy:
                    result, message = self.controller.duplicate_path(original, new_name)
                    
                    self.assertTrue(result)
                    self.assertIn("sucesso", message)
                    mock_copy.assert_called_once()
    
    def test_import_path_success(self):
        """Testa importação bem-sucedida de caminho."""
        source_path = '/tmp/import_path.json'
        # Lista válida de ações
        mock_data = [{'type': 'move', 'x': 100, 'y': 200}]
        
        # Primeiro exists para o arquivo fonte, segundo para verificar se destino não existe
        with patch('os.path.exists') as mock_exists:
            mock_exists.side_effect = [True, False]  # fonte existe, destino não
            
            # Mock da abertura e leitura do arquivo
            mock_file = mock_open(read_data=json.dumps(mock_data))
            with patch('builtins.open', mock_file):
                # Mock do json.load para retornar os dados corretos
                with patch('json.load', return_value=mock_data):
                    with patch('os.path.basename', return_value='import_path.json'):
                        with patch('shutil.copy2') as mock_copy:
                            mock_copy.return_value = None
                            result, message = self.controller.import_path(source_path)
                            
                            self.assertTrue(result)
                            self.assertIn("Caminho importado", message)
                            self.assertIn("com sucesso", message)
                            mock_copy.assert_called_once()
    
    def test_export_path_success(self):
        """Testa exportação bem-sucedida de caminho."""
        filename = 'export_me.json'
        destination = '/tmp/export_dir'
        
        with patch('os.path.exists', return_value=True):
            with patch('os.makedirs'):
                with patch('shutil.copy2') as mock_copy:
                    result, message = self.controller.export_path(filename, destination)
                    
                    self.assertTrue(result)
                    self.assertIn("exportado", message)
                    mock_copy.assert_called_once()
    
    def test_validate_path_file_valid(self):
        """Testa validação de arquivo de caminho válido."""
        filename = 'valid_path.json'
        valid_data = [
            {'type': 'move', 'x': 100, 'y': 200},
            {'type': 'click', 'x': 150, 'y': 250},
            {'type': 'wait', 'ms': 1000}
        ]
        
        with patch('os.path.exists', return_value=True):
            with patch('builtins.open', mock_open(read_data=json.dumps(valid_data))):
                with patch('json.load', return_value=valid_data):
                    is_valid, message, stats = self.controller.validate_path_file(filename)
                    
                    self.assertTrue(is_valid)
                    self.assertEqual(message, "Arquivo válido")
                    self.assertIsNotNone(stats)
                    self.assertEqual(stats['total_actions'], 3)
                    self.assertEqual(stats['move_actions'], 1)
                    self.assertEqual(stats['click_actions'], 1)
                    self.assertEqual(stats['wait_actions'], 1)
    
    def test_get_path_statistics_empty_directory(self):
        """Testa estatísticas com diretório vazio."""
        with patch('os.listdir', return_value=[]):
            stats = self.controller.get_path_statistics()
            
            self.assertEqual(stats['total_paths'], 0)
            self.assertEqual(len(stats['details']), 0)
    
    def test_get_path_statistics_with_files(self):
        """Testa estatísticas com arquivos."""
        mock_files = ['path1.json', 'path2.json']
        
        # Mock dos detalhes de cada arquivo com todos os campos necessários
        mock_details = {
            'name': 'path1.json',
            'total_actions': 10,
            'file_size_kb': 1.5,
            'file_size_bytes': 1536,
            'modified_str': '2024-01-01 10:00:00',
            'modified_time': datetime(2024, 1, 1, 10, 0, 0)
        }
        
        with patch.object(self.controller, 'list_paths', return_value=mock_files):
            with patch.object(self.controller, 'get_path_details', return_value=mock_details):
                stats = self.controller.get_path_statistics()
                
                # Verifica campos que sabemos que existem
                self.assertIn('total_paths', stats)
                self.assertEqual(stats['total_paths'], 2)
                self.assertIn('details', stats)
                self.assertIn('total_actions', stats)
    
    def test_display_path_details(self):
        """Testa obtenção de detalhes do caminho."""
        filename = 'display_me.json'
        # Usando 'type' ao invés de 'action' para corresponder ao código real
        mock_data = [
            {'type': 'move', 'x': 100, 'y': 200},
            {'type': 'click', 'x': 150, 'y': 250},
            {'type': 'wait', 'ms': 1000}
        ]
        
        with patch('os.path.exists', return_value=True):
            with patch('os.path.getsize', return_value=1024):
                with patch('os.path.getmtime', return_value=1234567890):
                    with patch('builtins.open', create=True) as mock_open:
                        mock_file = MagicMock()
                        mock_file.read.return_value = json.dumps(mock_data)
                        mock_open.return_value.__enter__.return_value = mock_file
                        
                        with patch('json.load', return_value=mock_data):
                            details = self.controller.get_path_details(filename)
                            
                            self.assertIsNotNone(details)
                            self.assertEqual(details['name'], filename)
                            self.assertEqual(details['total_actions'], 3)
                            self.assertEqual(details['moves'], 1)
                            self.assertEqual(details['clicks'], 1)
                            self.assertEqual(details['waits'], 1)
    
    def test_optimize_path_not_implemented(self):
        """Testa que otimização não está implementada."""
        # O método optimize_path não existe no PathController
        # Este teste verifica que o método não existe
        self.assertFalse(hasattr(self.controller, 'optimize_path'))
    
    def test_list_paths_sorted(self):
        """Testa se a listagem retorna arquivos ordenados."""
        mock_files = ['zebra.json', 'alpha.json', 'beta.json']
        with patch('os.listdir', return_value=mock_files):
            paths = self.controller.list_paths()
            self.assertEqual(paths, ['alpha.json', 'beta.json', 'zebra.json'])


if __name__ == '__main__':
    unittest.main()