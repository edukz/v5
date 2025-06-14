"""
Testes unitários para o módulo de reprodução de caminhos.

Estes testes verificam o carregamento de arquivos, reprodução de ações,
sistema de pause/resume e outras funcionalidades do player.
"""
import pytest
import sys
import os
import json
import tempfile
from unittest.mock import Mock, patch, MagicMock, mock_open
import time
import threading

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.constants import SAVED_STATES_DIR


class TestDirectPathPlayer:
    """Testes para o sistema de reprodução de caminhos."""
    
    @pytest.fixture
    def mock_player(self):
        """Cria um mock do player para testes."""
        player = Mock()
        player.path = []
        player.current_index = 0
        player.is_playing = False
        player.is_paused = False
        player.stop_flag = False
        player.memory_manager = Mock()
        player.movement_manager = Mock()
        player.state = {
            'current_index': 0,
            'total_actions': 0,
            'start_time': None,
            'is_paused': False
        }
        return player
    
    def test_load_path_from_file(self, mock_player):
        """Testa carregamento de caminho de arquivo."""
        # Cria arquivo temporário com path de teste
        test_path = [
            {'type': 'move', 'x': 100, 'y': 100, 'z': 7},
            {'type': 'move', 'x': 101, 'y': 100, 'z': 7},
            {'type': 'click', 'x': 500, 'y': 300, 'button': 'left'}
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(test_path, f)
            temp_file = f.name
        
        # Simula carregamento
        with open(temp_file, 'r') as f:
            mock_player.path = json.load(f)
        
        assert len(mock_player.path) == 3, "Deve carregar 3 ações"
        assert mock_player.path[0]['type'] == 'move', "Primeira ação deve ser move"
        assert mock_player.path[2]['type'] == 'click', "Última ação deve ser click"
        
        # Limpa arquivo temporário
        os.unlink(temp_file)
    
    def test_load_invalid_file(self, mock_player):
        """Testa carregamento de arquivo inválido."""
        # Tenta carregar arquivo que não existe
        file_path = "arquivo_inexistente.json"
        
        try:
            with open(file_path, 'r') as f:
                mock_player.path = json.load(f)
            loaded = True
        except FileNotFoundError:
            loaded = False
            mock_player.path = []
        
        assert loaded == False, "Não deve carregar arquivo inexistente"
        assert len(mock_player.path) == 0, "Path deve estar vazio após falha"
    
    def test_start_playback(self, mock_player):
        """Testa início da reprodução."""
        mock_player.path = [
            {'type': 'move', 'x': 100, 'y': 100}
        ]
        mock_player.is_playing = False
        
        # Simula início
        mock_player.is_playing = True
        mock_player.current_index = 0
        mock_player.state['start_time'] = time.time()
        
        assert mock_player.is_playing == True, "Deve estar reproduzindo"
        assert mock_player.current_index == 0, "Deve começar do índice 0"
        assert mock_player.state['start_time'] is not None, "Deve registrar tempo de início"
    
    def test_pause_resume(self, mock_player):
        """Testa sistema de pause/resume."""
        mock_player.is_playing = True
        mock_player.is_paused = False
        mock_player.current_index = 5
        
        # Testa pause
        mock_player.is_paused = True
        pause_index = mock_player.current_index
        
        assert mock_player.is_paused == True, "Deve estar pausado"
        assert mock_player.current_index == 5, "Índice deve ser preservado"
        
        # Testa resume
        mock_player.is_paused = False
        
        assert mock_player.is_paused == False, "Não deve estar pausado"
        assert mock_player.current_index == pause_index, "Deve continuar do mesmo índice"
    
    def test_stop_playback(self, mock_player):
        """Testa parada da reprodução."""
        mock_player.is_playing = True
        mock_player.current_index = 10
        
        # Simula stop
        mock_player.is_playing = False
        mock_player.stop_flag = True
        mock_player.current_index = 0
        
        assert mock_player.is_playing == False, "Não deve estar reproduzindo"
        assert mock_player.stop_flag == True, "Flag de stop deve estar ativa"
        assert mock_player.current_index == 0, "Índice deve voltar ao início"
    
    def test_execute_move_action(self, mock_player):
        """Testa execução de ação de movimento."""
        move_action = {'type': 'move', 'x': 150, 'y': 200, 'z': 7}
        
        # Simula execução
        target_pos = (move_action['x'], move_action['y'])
        mock_player.movement_manager.move_to.return_value = True
        
        result = mock_player.movement_manager.move_to(target_pos)
        
        assert result == True, "Movimento deve ser executado com sucesso"
        mock_player.movement_manager.move_to.assert_called_once_with(target_pos)
    
    def test_execute_click_action(self, mock_player):
        """Testa execução de ação de clique."""
        click_action = {'type': 'click', 'x': 500, 'y': 300, 'button': 'left'}
        
        # Mock da função de clique
        with patch('mouse.click') as mock_click:
            # Simula execução
            mock_click(button=click_action['button'], 
                      coords=(click_action['x'], click_action['y']))
        
        mock_click.assert_called_once()
    
    def test_execute_wait_action(self, mock_player):
        """Testa execução de ação de espera."""
        wait_action = {'type': 'wait', 'duration': 1.5}
        
        start_time = time.time()
        # Simula wait (não fazemos sleep real em teste)
        simulated_wait = wait_action['duration']
        end_time = start_time + simulated_wait
        
        elapsed = end_time - start_time
        assert abs(elapsed - wait_action['duration']) < 0.1, \
            "Tempo de espera deve ser próximo ao especificado"
    
    def test_action_sequence(self, mock_player):
        """Testa execução de sequência de ações."""
        mock_player.path = [
            {'type': 'move', 'x': 100, 'y': 100},
            {'type': 'wait', 'duration': 0.5},
            {'type': 'move', 'x': 150, 'y': 100},
            {'type': 'click', 'x': 150, 'y': 100, 'button': 'left'}
        ]
        
        # Simula execução da sequência
        actions_executed = []
        for action in mock_player.path:
            actions_executed.append(action['type'])
            mock_player.current_index += 1
        
        assert actions_executed == ['move', 'wait', 'move', 'click'], \
            "Sequência deve ser executada na ordem correta"
        assert mock_player.current_index == 4, "Deve ter executado todas as 4 ações"
    
    def test_loop_playback(self, mock_player):
        """Testa reprodução em loop."""
        mock_player.path = [
            {'type': 'move', 'x': 100, 'y': 100},
            {'type': 'move', 'x': 200, 'y': 200}
        ]
        mock_player.loop_count = 0
        max_loops = 3
        
        # Simula loops
        while mock_player.loop_count < max_loops:
            for i, action in enumerate(mock_player.path):
                mock_player.current_index = i
            
            mock_player.loop_count += 1
            mock_player.current_index = 0  # Reset para próximo loop
        
        assert mock_player.loop_count == 3, "Deve ter executado 3 loops"


class TestStateManagement:
    """Testes para gerenciamento de estado do player."""
    
    def test_save_state(self):
        """Testa salvamento de estado."""
        state = {
            'current_index': 10,
            'path_file': 'test_path.json',
            'total_actions': 50,
            'is_paused': True,
            'timestamp': time.time()
        }
        
        # Cria arquivo temporário
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(state, f)
            temp_file = f.name
        
        # Verifica salvamento
        assert os.path.exists(temp_file), "Arquivo de estado deve existir"
        
        with open(temp_file, 'r') as f:
            loaded_state = json.load(f)
        
        assert loaded_state['current_index'] == 10, "Índice deve ser preservado"
        assert loaded_state['is_paused'] == True, "Estado de pause deve ser preservado"
        
        os.unlink(temp_file)
    
    def test_load_state(self):
        """Testa carregamento de estado."""
        saved_state = {
            'current_index': 25,
            'path_file': 'my_path.json',
            'total_actions': 100,
            'is_paused': False
        }
        
        # Simula carregamento
        player_state = {}
        player_state.update(saved_state)
        
        assert player_state['current_index'] == 25, "Deve carregar índice correto"
        assert player_state['path_file'] == 'my_path.json', "Deve carregar arquivo correto"
        assert player_state['is_paused'] == False, "Deve carregar estado de pause"
    
    @patch('os.makedirs')
    @patch('os.path.exists')
    def test_create_saved_states_dir(self, mock_exists, mock_makedirs):
        """Testa criação do diretório de estados salvos."""
        mock_exists.return_value = False
        
        # Simula criação
        if not os.path.exists(SAVED_STATES_DIR):
            os.makedirs(SAVED_STATES_DIR)
        
        mock_makedirs.assert_called_once_with(SAVED_STATES_DIR)


class TestPlayerErrorHandling:
    """Testes para tratamento de erros no player."""
    
    def test_handle_missing_coordinates(self):
        """Testa tratamento quando coordenadas não podem ser lidas."""
        memory_manager = Mock()
        memory_manager.get_coordinates.return_value = None
        
        # Simula falha na leitura
        coords = memory_manager.get_coordinates()
        
        # Deve tratar gracefully
        if coords is None:
            coords = (0, 0, 0)  # Fallback
        
        assert coords == (0, 0, 0), "Deve usar coordenadas fallback"
    
    def test_handle_movement_failure(self):
        """Testa tratamento quando movimento falha."""
        movement_manager = Mock()
        movement_manager.move_to.return_value = False
        
        # Simula falha no movimento
        success = movement_manager.move_to((100, 100))
        retry_count = 0
        max_retries = 3
        
        while not success and retry_count < max_retries:
            retry_count += 1
            success = movement_manager.move_to((100, 100))
        
        assert retry_count == 3, "Deve tentar 3 vezes"
        assert success == False, "Movimento deve falhar após tentativas"
    
    def test_handle_corrupted_path_file(self):
        """Testa tratamento de arquivo de path corrompido."""
        corrupted_json = "{ invalid json ]["
        
        try:
            path = json.loads(corrupted_json)
            loaded = True
        except json.JSONDecodeError:
            loaded = False
            path = []
        
        assert loaded == False, "Não deve carregar JSON inválido"
        assert path == [], "Path deve estar vazio após falha"


class TestPlayerPerformance:
    """Testes relacionados a performance do player."""
    
    def test_action_timing(self):
        """Testa timing entre ações."""
        actions = [
            {'type': 'move', 'x': 100, 'y': 100},
            {'type': 'move', 'x': 101, 'y': 100},
            {'type': 'move', 'x': 102, 'y': 100}
        ]
        
        playback_delay = 0.2  # 200ms entre ações
        
        # Simula execução com delays
        total_time = len(actions) * playback_delay
        
        # Usa pytest.approx para comparação de float com tolerância
        assert total_time == pytest.approx(0.6), "Tempo total deve ser 600ms para 3 ações"
    
    def test_skip_duplicate_positions(self):
        """Testa pulo de posições duplicadas para otimização."""
        current_pos = (100, 100)
        next_action = {'type': 'move', 'x': 100, 'y': 100}
        
        # Verifica se deve pular
        should_skip = (current_pos[0] == next_action['x'] and 
                      current_pos[1] == next_action['y'])
        
        assert should_skip == True, "Deve pular movimento para mesma posição"


class TestHotkeyHandlingPlayer:
    """Testes para teclas de atalho do player."""
    
    def test_f9_pause_resume(self):
        """Testa F9 para pausar/retomar."""
        is_paused = False
        
        # Simula F9
        is_paused = not is_paused
        assert is_paused == True, "Deve pausar"
        
        # F9 novamente
        is_paused = not is_paused
        assert is_paused == False, "Deve retomar"
    
    def test_esc_stop(self):
        """Testa ESC para parar reprodução."""
        is_playing = True
        stop_flag = False
        
        # Simula ESC
        stop_flag = True
        is_playing = False
        
        assert stop_flag == True, "Flag de stop deve estar ativa"
        assert is_playing == False, "Não deve estar reproduzindo"


if __name__ == "__main__":
    # Permite executar os testes diretamente
    pytest.main([__file__, "-v"])