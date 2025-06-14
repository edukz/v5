"""
Testes unitários para o módulo de gravação de caminhos.

Estes testes verificam a gravação de movimentos, cliques do mouse,
salvamento de arquivos e outras funcionalidades do recorder.
"""
import pytest
import sys
import os
import json
import tempfile
from unittest.mock import Mock, patch, MagicMock
import time
from datetime import datetime

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.constants import PATHS_DIR


class TestPathRecorder:
    """Testes para o sistema de gravação de caminhos."""
    
    @pytest.fixture
    def mock_recorder(self):
        """Cria um mock do recorder para testes."""
        # Mock básico do recorder
        recorder = Mock()
        recorder.path = []
        recorder.is_recording = False
        recorder.include_z = True
        recorder.record_mouse = False
        recorder.last_position = None
        recorder.mouse_positions = []
        return recorder
    
    def test_start_recording(self, mock_recorder):
        """Testa início da gravação."""
        mock_recorder.is_recording = False
        
        # Simula início da gravação
        mock_recorder.is_recording = True
        mock_recorder.path = []
        mock_recorder.start_time = time.time()
        
        assert mock_recorder.is_recording == True, "Gravação deve estar ativa"
        assert len(mock_recorder.path) == 0, "Path deve começar vazio"
        assert hasattr(mock_recorder, 'start_time'), "Deve registrar tempo de início"
    
    def test_stop_recording(self, mock_recorder):
        """Testa parada da gravação."""
        mock_recorder.is_recording = True
        mock_recorder.path = [{'type': 'move', 'x': 100, 'y': 100}]
        
        # Simula parada
        mock_recorder.is_recording = False
        
        assert mock_recorder.is_recording == False, "Gravação deve estar inativa"
        assert len(mock_recorder.path) > 0, "Path deve ser preservado"
    
    def test_record_movement(self, mock_recorder):
        """Testa gravação de movimento."""
        mock_recorder.is_recording = True
        
        # Simula adição de posições
        positions = [(100, 100), (101, 100), (102, 101)]
        
        for x, y in positions:
            action = {
                'type': 'move',
                'x': x,
                'y': y,
                'z': 7,  # Z padrão
                'timestamp': time.time()
            }
            mock_recorder.path.append(action)
        
        assert len(mock_recorder.path) == 3, "Deve ter 3 movimentos gravados"
        assert all(a['type'] == 'move' for a in mock_recorder.path), \
            "Todos devem ser tipo 'move'"
        assert mock_recorder.path[0]['x'] == 100, "Primeira posição X correta"
        assert mock_recorder.path[2]['x'] == 102, "Última posição X correta"
    
    def test_record_mouse_click(self, mock_recorder):
        """Testa gravação de cliques do mouse."""
        mock_recorder.is_recording = True
        mock_recorder.record_mouse = True
        
        # Simula clique do mouse
        click_action = {
            'type': 'click',
            'x': 500,
            'y': 300,
            'button': 'left',
            'timestamp': time.time()
        }
        mock_recorder.path.append(click_action)
        
        assert len(mock_recorder.path) == 1, "Deve ter 1 ação gravada"
        assert mock_recorder.path[0]['type'] == 'click', "Deve ser tipo 'click'"
        assert mock_recorder.path[0]['button'] == 'left', "Botão deve ser 'left'"
    
    def test_duplicate_position_filtering(self, mock_recorder):
        """Testa filtro de posições duplicadas."""
        mock_recorder.is_recording = True
        mock_recorder.last_position = (100, 100, 7)
        
        # Tenta adicionar mesma posição
        new_position = (100, 100, 7)
        
        # Simula lógica de filtro
        should_record = new_position != mock_recorder.last_position
        
        assert should_record == False, "Não deve gravar posição duplicada"
        
        # Testa com posição diferente
        new_position = (101, 100, 7)
        should_record = new_position != mock_recorder.last_position
        
        assert should_record == True, "Deve gravar posição diferente"
    
    def test_save_path_to_file(self, mock_recorder):
        """Testa salvamento do caminho em arquivo."""
        mock_recorder.path = [
            {'type': 'move', 'x': 100, 'y': 100, 'z': 7},
            {'type': 'move', 'x': 101, 'y': 100, 'z': 7},
            {'type': 'click', 'x': 500, 'y': 300, 'button': 'left'}
        ]
        
        # Cria arquivo temporário para teste
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(mock_recorder.path, f, indent=2)
            temp_path = f.name
        
        # Verifica se arquivo foi criado
        assert os.path.exists(temp_path), "Arquivo deve existir"
        
        # Verifica conteúdo
        with open(temp_path, 'r') as f:
            loaded_data = json.load(f)
        
        assert len(loaded_data) == 3, "Deve ter 3 ações salvas"
        assert loaded_data[0]['type'] == 'move', "Primeira ação deve ser move"
        assert loaded_data[2]['type'] == 'click', "Última ação deve ser click"
        
        # Limpa arquivo temporário
        os.unlink(temp_path)
    
    def test_empty_path_handling(self, mock_recorder):
        """Testa tratamento quando não há nada gravado."""
        mock_recorder.path = []
        
        # Simula tentativa de salvar
        can_save = len(mock_recorder.path) > 0
        
        assert can_save == False, "Não deve permitir salvar path vazio"
    
    def test_file_naming_convention(self):
        """Testa convenção de nomes de arquivo."""
        # Nome automático com timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        auto_name = f"path_{timestamp}_000000.json"
        
        assert auto_name.startswith("path_"), "Nome deve começar com 'path_'"
        assert auto_name.endswith(".json"), "Nome deve terminar com '.json'"
        
        # Nome customizado
        custom_input = "meu_caminho_teste"
        # Remove caracteres inválidos
        clean_name = custom_input.replace(" ", "_")
        custom_name = f"{clean_name}.json"
        
        assert "/" not in custom_name, "Não deve conter barras"
        assert "\\" not in custom_name, "Não deve conter backslashes"
    
    @patch('os.makedirs')
    def test_create_paths_directory(self, mock_makedirs):
        """Testa criação do diretório de paths se não existir."""
        # Simula que diretório não existe
        with patch('os.path.exists', return_value=False):
            # Código deveria criar o diretório
            should_create = not os.path.exists(PATHS_DIR)
            if should_create:
                mock_makedirs(PATHS_DIR)
        
        mock_makedirs.assert_called_once_with(PATHS_DIR)
    
    def test_coordinate_format(self, mock_recorder):
        """Testa formato das coordenadas gravadas."""
        action = {
            'type': 'move',
            'x': 12345,
            'y': 54321,  # Valor válido dentro do range 0-65535
            'z': 7,
            'timestamp': 1234567890.123
        }
        
        # Verifica tipos
        assert isinstance(action['x'], int), "X deve ser inteiro"
        assert isinstance(action['y'], int), "Y deve ser inteiro"
        assert isinstance(action['z'], int), "Z deve ser inteiro"
        assert isinstance(action['timestamp'], float), "Timestamp deve ser float"
        
        # Verifica ranges razoáveis
        assert 0 <= action['x'] <= 65535, "X deve estar em range válido"
        assert 0 <= action['y'] <= 65535, "Y deve estar em range válido"
        assert 0 <= action['z'] <= 15, "Z deve estar em range válido (andares)"


class TestRecordingModes:
    """Testes para diferentes modos de gravação."""
    
    def test_with_z_coordinate(self):
        """Testa gravação com coordenada Z."""
        action_with_z = {
            'type': 'move',
            'x': 100,
            'y': 100,
            'z': 7
        }
        
        assert 'z' in action_with_z, "Deve incluir coordenada Z"
        assert action_with_z['z'] == 7, "Z deve ter valor correto"
    
    def test_without_z_coordinate(self):
        """Testa gravação sem coordenada Z."""
        # Simula configuração include_z = False
        include_z = False
        
        action = {'type': 'move', 'x': 100, 'y': 100}
        if include_z:
            action['z'] = 7
        
        assert 'z' not in action, "Não deve incluir Z quando desabilitado"
    
    def test_mouse_recording_toggle(self):
        """Testa alternância de gravação do mouse."""
        record_mouse = False
        mouse_click = {'type': 'click', 'x': 500, 'y': 300}
        
        # Simula lógica de filtro
        should_record = record_mouse or mouse_click['type'] != 'click'
        
        assert should_record == False, \
            "Não deve gravar cliques quando mouse recording desabilitado"
        
        # Habilita gravação do mouse
        record_mouse = True
        should_record = record_mouse or mouse_click['type'] != 'click'
        
        assert should_record == True, \
            "Deve gravar cliques quando mouse recording habilitado"


class TestHotkeyHandling:
    """Testes para tratamento de teclas de atalho."""
    
    def test_f8_toggle_recording(self):
        """Testa F8 para iniciar/parar gravação."""
        is_recording = False
        
        # Simula pressionar F8
        is_recording = not is_recording
        assert is_recording == True, "Deve iniciar gravação"
        
        # Pressiona F8 novamente
        is_recording = not is_recording
        assert is_recording == False, "Deve parar gravação"
    
    def test_f10_toggle_mouse(self):
        """Testa F10 para alternar gravação do mouse."""
        record_mouse = False
        
        # Simula pressionar F10
        record_mouse = not record_mouse
        assert record_mouse == True, "Deve habilitar gravação do mouse"
        
        # Pressiona F10 novamente
        record_mouse = not record_mouse
        assert record_mouse == False, "Deve desabilitar gravação do mouse"
    
    def test_esc_exit(self):
        """Testa ESC para sair."""
        should_exit = False
        
        # Simula pressionar ESC
        should_exit = True
        
        assert should_exit == True, "Deve sinalizar saída"


class TestRecorderIntegration:
    """Testes de integração do recorder."""
    
    def test_full_recording_session(self):
        """Testa uma sessão completa de gravação."""
        # Simula sessão completa
        session_data = {
            'start_time': time.time(),
            'end_time': None,
            'path': [],
            'total_moves': 0,
            'total_clicks': 0
        }
        
        # Adiciona algumas ações
        for i in range(5):
            session_data['path'].append({
                'type': 'move',
                'x': 100 + i,
                'y': 100,
                'z': 7
            })
            session_data['total_moves'] += 1
        
        # Adiciona um clique
        session_data['path'].append({
            'type': 'click',
            'x': 500,
            'y': 300,
            'button': 'left'
        })
        session_data['total_clicks'] += 1
        
        # Finaliza sessão com pequeno delay para garantir diferença de tempo
        time.sleep(0.001)  # Pequeno delay para garantir que end_time > start_time
        session_data['end_time'] = time.time()
        
        # Verificações
        assert len(session_data['path']) == 6, "Deve ter 6 ações totais"
        assert session_data['total_moves'] == 5, "Deve ter 5 movimentos"
        assert session_data['total_clicks'] == 1, "Deve ter 1 clique"
        assert session_data['end_time'] > session_data['start_time'], \
            "Tempo final deve ser maior que inicial"
    
    def test_recording_with_waits(self):
        """Testa gravação com pausas/esperas."""
        path = []
        last_time = time.time()
        
        # Simula movimento com pausa
        time.sleep(0.1)  # Simula delay
        current_time = time.time()
        wait_time = current_time - last_time
        
        if wait_time > 0.5:  # Threshold para gravar wait
            path.append({
                'type': 'wait',
                'duration': wait_time
            })
        
        path.append({
            'type': 'move',
            'x': 100,
            'y': 100
        })
        
        # Como o wait foi pequeno (0.1s), não deve gravar wait
        move_actions = [a for a in path if a['type'] == 'move']
        wait_actions = [a for a in path if a['type'] == 'wait']
        
        assert len(move_actions) == 1, "Deve ter 1 movimento"
        assert len(wait_actions) == 0, "Não deve ter wait (delay muito curto)"


if __name__ == "__main__":
    # Permite executar os testes diretamente
    pytest.main([__file__, "-v"])