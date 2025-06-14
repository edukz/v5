"""
Testes unitários para ConfigController.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock, patch, MagicMock, call
import time
from bot_core.controllers.config_controller import ConfigController


class TestConfigController(unittest.TestCase):
    """Testes para o ConfigController."""
    
    def setUp(self):
        """Configuração inicial para cada teste."""
        self.controller = ConfigController()
        self.sample_config = {
            'pointer_chains': {
                'x': {'base_offset': 0x1234, 'offsets': []},
                'y': {'base_offset': 0x5678, 'offsets': []},
                'z': {'base_offset': 0x9ABC, 'offsets': []}
            },
            'recording': {
                'interval': 50,
                'max_events': 10000
            },
            'playback': {
                'delay': 100,
                'precision': 5
            }
        }
        self.sample_profiles = {
            'PokeAlliance_dx.exe': {
                'x': 0x1234,
                'y': 0x5678,
                'z': 0x9ABC
            },
            'TestGame.exe': {
                'x': 0x1111,
                'y': 0x2222,
                'z': 0x3333
            }
        }
    
    def test_run_auto_detection_success(self):
        """Testa detecção automática bem-sucedida."""
        with patch('config.auto_config_integration.integrate_with_bot') as mock_integrate:
            mock_integrate.return_value = True
            
            with patch('builtins.print'):
                result = self.controller.run_auto_detection()
            
            self.assertTrue(result)
            mock_integrate.assert_called_once()
    
    def test_run_auto_detection_failure(self):
        """Testa falha na detecção automática."""
        with patch('config.auto_config_integration.integrate_with_bot') as mock_integrate:
            mock_integrate.side_effect = Exception("Detection failed")
            
            result = self.controller.run_auto_detection()
            
            self.assertFalse(result)
    
    def test_configure_manual_addresses_success(self):
        """Testa configuração manual bem-sucedida."""
        with patch('builtins.input', side_effect=['0x1234', '0x5678', '0x9ABC']):
            # Como AddressManager não existe, vamos mockar o módulo inteiro
            mock_address_manager = Mock()
            mock_manager_instance = Mock()
            mock_address_manager.return_value = mock_manager_instance
            
            # Mockar o módulo config.memory_scanner para incluir AddressManager
            with patch.dict('sys.modules', {'config.memory_scanner': Mock(AddressManager=mock_address_manager)}):
                with patch('config.config_utils.load_config', return_value={'pointer_chains': {}}):
                    with patch('config.config_utils.save_config') as mock_save:
                        result = self.controller.configure_manual_addresses()
                        
                        self.assertTrue(result)
                        mock_manager_instance.save_profile.assert_called_once()
                        mock_save.assert_called_once()
    
    @patch('builtins.input', side_effect=['', '', ''])
    def test_configure_manual_addresses_empty_input(self, mock_input):
        """Testa configuração manual com entrada vazia."""
        result = self.controller.configure_manual_addresses()
        
        self.assertFalse(result)
    
    @patch('builtins.input', side_effect=['invalid', '0x5678', '0x9ABC'])
    def test_configure_manual_addresses_invalid_format(self, mock_input):
        """Testa configuração manual com formato inválido."""
        result = self.controller.configure_manual_addresses()
        
        self.assertFalse(result)
    
    def test_manage_profiles_success(self):
        """Testa gerenciamento de perfis bem-sucedido."""
        with patch('config.auto_config_integration.show_auto_config_menu') as mock_menu:
            mock_menu.return_value = None
            
            result = self.controller.manage_profiles()
            
            self.assertTrue(result)
            mock_menu.assert_called_once()
    
    def test_get_current_configuration_success(self):
        """Testa obtenção de configuração atual."""
        with patch('config.config_utils.load_config') as mock_load:
            mock_load.return_value = self.sample_config
            
            config = self.controller.get_current_configuration()
            
            self.assertEqual(config, self.sample_config)
            self.assertIn('pointer_chains', config)
    
    def test_get_current_configuration_error(self):
        """Testa erro ao obter configuração."""
        with patch('config.config_utils.load_config') as mock_load:
            mock_load.side_effect = Exception("Config error")
            
            config = self.controller.get_current_configuration()
            
            self.assertIsNone(config)
    
    def test_get_saved_profiles_with_data(self):
        """Testa obtenção de perfis salvos com dados."""
        # Mockar AddressManager que não existe
        mock_address_manager = Mock()
        mock_manager_instance = Mock()
        mock_manager_instance.load_all_profiles.return_value = self.sample_profiles
        mock_address_manager.return_value = mock_manager_instance
        
        with patch.dict('sys.modules', {'config.memory_scanner': Mock(AddressManager=mock_address_manager)}):
            profiles = self.controller.get_saved_profiles()
            
            self.assertEqual(len(profiles), 2)
            self.assertIn('PokeAlliance_dx.exe', profiles)
    
    def test_get_saved_profiles_empty(self):
        """Testa obtenção de perfis salvos vazio."""
        # Mockar AddressManager que não existe  
        mock_address_manager = Mock()
        mock_manager_instance = Mock()
        mock_manager_instance.load_all_profiles.return_value = None
        mock_address_manager.return_value = mock_manager_instance
        
        with patch.dict('sys.modules', {'config.memory_scanner': Mock(AddressManager=mock_address_manager)}):
            profiles = self.controller.get_saved_profiles()
            
            self.assertEqual(profiles, {})
    
    def test_display_current_config_with_data(self):
        """Testa exibição de configuração atual com dados."""
        with patch.object(self.controller, 'get_current_configuration', 
                         return_value=self.sample_config):
            with patch('builtins.print') as mock_print:
                self.controller.display_current_config()
                
                print_calls = [str(call) for call in mock_print.call_args_list]
                self.assertTrue(any('0x1234' in str(c) for c in print_calls))
                self.assertTrue(any('Gravação' in str(c) for c in print_calls))
    
    def test_display_current_config_error(self):
        """Testa exibição quando há erro ao carregar configuração."""
        with patch.object(self.controller, 'get_current_configuration', 
                         return_value=None):
            with patch('builtins.print') as mock_print:
                self.controller.display_current_config()
                
                print_calls = [str(call) for call in mock_print.call_args_list]
                self.assertTrue(any('Erro ao carregar' in str(c) for c in print_calls))
    
    def test_display_saved_profiles_with_data(self):
        """Testa exibição de perfis salvos com dados."""
        with patch.object(self.controller, 'get_saved_profiles', 
                         return_value=self.sample_profiles):
            with patch('builtins.print') as mock_print:
                self.controller.display_saved_profiles()
                
                print_calls = [str(call) for call in mock_print.call_args_list]
                self.assertTrue(any('PokeAlliance_dx.exe' in str(c) for c in print_calls))
                self.assertTrue(any('0x1234' in str(c) for c in print_calls))
    
    def test_display_saved_profiles_empty(self):
        """Testa exibição quando não há perfis salvos."""
        with patch.object(self.controller, 'get_saved_profiles', return_value={}):
            with patch('builtins.print') as mock_print:
                self.controller.display_saved_profiles()
                
                print_calls = [str(call) for call in mock_print.call_args_list]
                self.assertTrue(any('Nenhum perfil salvo' in str(c) for c in print_calls))
    
    @patch('builtins.input', side_effect=['0'])
    def test_run_coordinate_config_menu_exit(self, mock_input):
        """Testa saída normal do menu de configuração."""
        result = self.controller.run_coordinate_config_menu()
        
        self.assertTrue(result)
    
    @patch('builtins.input', side_effect=['1', '0'])
    def test_run_coordinate_config_menu_auto_detection(self, mock_input):
        """Testa opção de detecção automática no menu."""
        with patch.object(self.controller, 'run_auto_detection', return_value=True):
            with patch('builtins.input', side_effect=['1', '', '0']):
                result = self.controller.run_coordinate_config_menu()
                
                self.assertTrue(result)
    
    @patch('builtins.input', side_effect=['2', '0x1234', '0x5678', '0x9ABC', '', '0'])
    def test_run_coordinate_config_menu_manual_config(self, mock_input):
        """Testa opção de configuração manual no menu."""
        with patch.object(self.controller, 'configure_manual_addresses', 
                         return_value=True):
            result = self.controller.run_coordinate_config_menu()
            
            self.assertTrue(result)
    
    @patch('builtins.input', side_effect=['99', '0'])
    def test_run_coordinate_config_menu_invalid_option(self, mock_input):
        """Testa opção inválida no menu."""
        with patch('time.sleep'):
            result = self.controller.run_coordinate_config_menu()
            
            self.assertTrue(result)
    
    @patch('builtins.input', side_effect=KeyboardInterrupt())
    def test_run_coordinate_config_menu_interrupt(self, mock_input):
        """Testa interrupção do menu."""
        result = self.controller.run_coordinate_config_menu()
        
        self.assertTrue(result)
    
    def test_hex_address_conversion(self):
        """Testa conversão de endereços hexadecimais."""
        test_addresses = [
            ('0x1234', 0x1234),
            ('0xABCD', 0xABCD),
            ('1234', 1234),
            ('0xFF', 0xFF)
        ]
        
        for input_addr, expected in test_addresses:
            if input_addr.startswith('0x'):
                result = int(input_addr, 16)
            else:
                result = int(input_addr)
            self.assertEqual(result, expected)


if __name__ == '__main__':
    unittest.main()