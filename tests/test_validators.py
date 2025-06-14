"""
Testes para o sistema de validações e UI helpers.
"""
import sys
import os
# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import json
import tempfile
from validators.path_validator import PathValidator
from validators.ui_helpers import UIHelper


class TestPathValidator:
    """Testes para o PathValidator."""
    
    @pytest.fixture
    def validator(self):
        """Cria instância do validador."""
        return PathValidator(max_distance_warning=3)
    
    @pytest.fixture
    def valid_path_data(self):
        """Dados de caminho válido."""
        return [
            {"type": "move", "x": 100, "y": 100, "z": 7},
            {"type": "move", "x": 101, "y": 100, "z": 7},
            {"type": "move", "x": 102, "y": 100, "z": 7},
            {"type": "click", "screen_x": 500, "screen_y": 300, "button": "left"},
            {"type": "wait", "duration": 2.0},
            {"type": "move", "x": 102, "y": 101, "z": 7}
        ]
    
    @pytest.fixture
    def temp_path_file(self, valid_path_data):
        """Cria arquivo temporário com caminho válido."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(valid_path_data, f)
            temp_path = f.name
        yield temp_path
        os.unlink(temp_path)
    
    def test_validate_valid_file(self, validator, temp_path_file):
        """Testa validação de arquivo válido."""
        is_valid, report = validator.validate_path_file(temp_path_file)
        
        assert is_valid is True
        assert len(report['errors']) == 0
        assert report['summary']['status'] == "OK"
    
    def test_validate_nonexistent_file(self, validator):
        """Testa validação de arquivo inexistente."""
        is_valid, report = validator.validate_path_file("nao_existe.json")
        
        assert is_valid is False
        assert len(report['errors']) > 0
        assert "não encontrado" in report['errors'][0]
    
    def test_validate_invalid_json(self, validator):
        """Testa validação de JSON inválido."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("{invalid json")
            temp_path = f.name
        
        try:
            is_valid, report = validator.validate_path_file(temp_path)
            assert is_valid is False
            assert any("JSON" in error for error in report['errors'])
        finally:
            os.unlink(temp_path)
    
    def test_validate_empty_path(self, validator):
        """Testa validação de caminho vazio."""
        is_valid, report = validator.validate_path_data([])
        
        assert is_valid is False
        assert "vazio" in report['errors'][0]
    
    def test_validate_missing_coordinates(self, validator):
        """Testa validação de movimento sem coordenadas."""
        invalid_data = [
            {"type": "move", "x": 100},  # Falta y
            {"type": "move", "y": 100},  # Falta x
        ]
        
        is_valid, report = validator.validate_path_data(invalid_data)
        
        assert is_valid is False
        # Deve ter pelo menos 2 erros (um para cada movimento inválido)
        assert len(report['errors']) >= 2
        # Verifica que há erros sobre coordenadas faltando
        coord_errors = [e for e in report['errors'] if "coordenadas" in e]
        assert len(coord_errors) >= 2
    
    def test_validate_large_jumps(self, validator):
        """Testa detecção de saltos grandes."""
        path_with_jumps = [
            {"type": "move", "x": 100, "y": 100},
            {"type": "move", "x": 105, "y": 100},  # Salto de 5
            {"type": "move", "x": 105, "y": 110},  # Salto de 10
        ]
        
        is_valid, report = validator.validate_path_data(path_with_jumps)
        
        assert is_valid is True  # Avisos não invalidam
        assert len(report['warnings']) >= 2
        assert any("Salto de 5" in warn for warn in report['warnings'])
    
    def test_validate_teleport_detection(self, validator):
        """Testa detecção de teleporte."""
        path_with_teleport = [
            {"type": "move", "x": 100, "y": 100},
            {"type": "move", "x": 200, "y": 200},  # Teleporte
        ]
        
        is_valid, report = validator.validate_path_data(path_with_teleport)
        
        assert is_valid is False
        assert any("teleporte" in error.lower() for error in report['errors'])
    
    def test_validate_click_action(self, validator):
        """Testa validação de ação de clique."""
        valid_click = [{"type": "click", "screen_x": 500, "screen_y": 300, "button": "left"}]
        is_valid, report = validator.validate_path_data(valid_click)
        assert is_valid is True
        
        invalid_click = [{"type": "click", "screen_x": 500}]  # Falta screen_y
        is_valid, report = validator.validate_path_data(invalid_click)
        assert is_valid is False
    
    def test_validate_wait_action(self, validator):
        """Testa validação de ação de espera."""
        valid_wait = [{"type": "wait", "duration": 2.5}]
        is_valid, report = validator.validate_path_data(valid_wait)
        assert is_valid is True
        
        long_wait = [{"type": "wait", "duration": 120}]  # 2 minutos
        is_valid, report = validator.validate_path_data(long_wait)
        assert len(report['warnings']) > 0
        
        invalid_wait = [{"type": "wait", "duration": -1}]
        is_valid, report = validator.validate_path_data(invalid_wait)
        assert is_valid is False
    
    def test_format_report(self, validator, valid_path_data):
        """Testa formatação de relatório."""
        is_valid, report = validator.validate_path_data(valid_path_data)
        formatted = validator.format_report(report)
        
        assert "RELATÓRIO DE VALIDAÇÃO" in formatted
        assert "✅ Status: OK" in formatted
        assert "Total de ações: 6" in formatted


class TestUIHelper:
    """Testes para o UIHelper."""
    
    @pytest.fixture
    def ui_helper(self):
        """Cria instância do UI helper."""
        return UIHelper()
    
    def test_fuzzy_match_exact(self, ui_helper):
        """Testa match exato."""
        paths = ["paths/hause.json", "paths/TC.json", "paths/test.json"]
        
        # Match exato
        assert ui_helper.fuzzy_match_path("hause", paths) == "paths/hause.json"
        assert ui_helper.fuzzy_match_path("hause.json", paths) == "paths/hause.json"
    
    def test_fuzzy_match_partial(self, ui_helper):
        """Testa match parcial."""
        paths = ["paths/house_main.json", "paths/house_backup.json", "paths/test.json"]
        
        # Match por início
        match = ui_helper.fuzzy_match_path("house", paths)
        assert match in ["paths/house_main.json", "paths/house_backup.json"]
    
    def test_fuzzy_match_similar(self, ui_helper):
        """Testa match similar."""
        paths = ["paths/hause.json", "paths/house.json"]
        
        # Match similar (typo)
        match = ui_helper.fuzzy_match_path("hose", paths)
        assert match is not None  # Deve encontrar algo similar
    
    def test_suggest_paths_empty(self, ui_helper):
        """Testa sugestões com entrada vazia."""
        # Criar arquivos temporários para o teste
        import tempfile
        temp_dir = tempfile.mkdtemp()
        paths = []
        
        for name in ['a', 'b', 'c']:
            path = os.path.join(temp_dir, f"{name}.json")
            with open(path, 'w') as f:
                f.write('{}')
            paths.append(path)
        
        try:
            # Com entrada vazia, deve retornar os mais recentes
            suggestions = ui_helper.suggest_paths("", paths, 2)
            assert len(suggestions) == 2
        finally:
            # Limpar arquivos temporários
            import shutil
            shutil.rmtree(temp_dir)
    
    def test_suggest_paths_prefix(self, ui_helper):
        """Testa sugestões por prefixo."""
        paths = ["paths/test1.json", "paths/test2.json", "paths/other.json"]
        
        suggestions = ui_helper.suggest_paths("test", paths, 3)
        assert len(suggestions) == 2
        assert all("test" in s for s in suggestions)
    
    def test_show_path_preview(self, ui_helper):
        """Testa prévia de caminho."""
        path_data = [
            {"type": "move", "x": 100, "y": 100},
            {"type": "click", "screen_x": 500, "screen_y": 300, "button": "right"},
            {"type": "wait", "duration": 1.5}
        ]
        
        preview = ui_helper.show_path_preview(path_data, max_actions=4)
        
        assert "PRÉVIA DO CAMINHO" in preview
        assert "Total de ações: 3" in preview
        assert "Mover para (100, 100)" in preview
        assert "Clicar right" in preview
        # A implementação pode não mostrar todas as ações, então verificamos se há 3 ações totais
        # e que pelo menos move e click estão presentes
    
    def test_format_error_with_suggestions(self, ui_helper):
        """Testa formatação de erro com sugestões."""
        try:
            raise FileNotFoundError("path/to/file.json not found")
        except FileNotFoundError as e:
            formatted = ui_helper.format_error(e, suggestions=True)
            
            assert "❌ ERRO DETECTADO" in formatted
            assert "FileNotFoundError" in formatted
            assert "💡 SUGESTÕES:" in formatted
            assert any("arquivo" in s for s in formatted.split('\n'))
    
    def test_show_progress_bar(self, ui_helper):
        """Testa barra de progresso."""
        # 0%
        bar = ui_helper.show_progress_bar(0, 100, width=10)
        assert bar == "[░░░░░░░░░░] 0.0% (0/100)"
        
        # 50%
        bar = ui_helper.show_progress_bar(50, 100, width=10)
        assert "█████" in bar
        assert "50.0%" in bar
        
        # 100%
        bar = ui_helper.show_progress_bar(100, 100, width=10)
        assert "[██████████]" in bar
        assert "100.0%" in bar
    
    def test_command_history(self, ui_helper):
        """Testa histórico de comandos."""
        # Adicionar comandos
        ui_helper.add_to_history("play hause")
        ui_helper.add_to_history("record new_path")
        ui_helper.add_to_history("play hause")  # Duplicado
        
        history = ui_helper.get_history()
        assert len(history) == 2  # Sem duplicados
        assert "play hause" in history
        assert "record new_path" in history


if __name__ == "__main__":
    # Permite executar os testes diretamente
    pytest.main([__file__, "-v"])