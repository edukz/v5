"""
Testes para o sistema de otimização de caminhos.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import json
import os
import tempfile
from optimizer.path_optimizer import PathOptimizer
from optimizer.algorithms import PathOptimizationAlgorithms
from optimizer.suggestions import OptimizationSuggestions


class TestPathOptimizationAlgorithms:
    """Testes para os algoritmos de otimização."""
    
    @pytest.fixture
    def algorithms(self):
        """Cria instância dos algoritmos."""
        return PathOptimizationAlgorithms()
    
    def test_douglas_peucker_simple(self, algorithms):
        """Testa simplificação Douglas-Peucker básica."""
        # Linha reta - deve simplificar para apenas início e fim
        points = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)]
        result = algorithms.douglas_peucker(points, epsilon=0.5)
        assert len(result) == 2
        assert result[0] == (0, 0)
        assert result[1] == (4, 0)
    
    def test_douglas_peucker_with_curve(self, algorithms):
        """Testa simplificação com curva."""
        # Caminho com curva significativa
        points = [(0, 0), (1, 0), (2, 1), (3, 0), (4, 0)]
        result = algorithms.douglas_peucker(points, epsilon=0.5)
        assert len(result) > 2  # Deve manter o ponto da curva
        assert (2, 1) in result
    
    def test_remove_redundant_points(self, algorithms):
        """Testa remoção de pontos redundantes."""
        # Caminho com pontos em linha reta
        points = [
            {'x': 0, 'y': 0},
            {'x': 1, 'y': 0},  # Redundante
            {'x': 2, 'y': 0},  # Redundante
            {'x': 3, 'y': 0},
            {'x': 3, 'y': 1},  # Mudança de direção
            {'x': 3, 'y': 2}
        ]
        
        result = algorithms.remove_redundant_points(points)
        assert len(result) == 4  # Remove 2 redundantes
        assert result[0] == {'x': 0, 'y': 0}
        assert result[-1] == {'x': 3, 'y': 2}
    
    def test_detect_loops(self, algorithms):
        """Testa detecção de loops."""
        # Caminho com loop
        points = [
            {'x': 0, 'y': 0},
            {'x': 1, 'y': 0},
            {'x': 2, 'y': 0},
            {'x': 2, 'y': 1},
            {'x': 1, 'y': 1},
            {'x': 1, 'y': 0},  # Volta ao ponto 1
            {'x': 0, 'y': 0}   # Volta ao início
        ]
        
        loops = algorithms.detect_loops(points, min_loop_size=3)
        assert len(loops) >= 1
        
        # Verificar se detectou o loop principal
        main_loop = next((l for l in loops if l[1] - l[0] >= 3), None)
        assert main_loop is not None
    
    def test_optimize_waits(self, algorithms):
        """Testa otimização de waits."""
        actions = [
            {'type': 'move', 'x': 0, 'y': 0},
            {'type': 'wait', 'duration': 0.05},  # Muito curto
            {'type': 'move', 'x': 1, 'y': 0},
            {'type': 'wait', 'duration': 1.0},
            {'type': 'wait', 'duration': 0.5},   # Consecutivo
            {'type': 'move', 'x': 2, 'y': 0}
        ]
        
        result = algorithms.optimize_waits(actions, min_wait=0.1)
        
        # Deve remover wait muito curto e consolidar consecutivos
        wait_actions = [a for a in result if a['type'] == 'wait']
        assert len(wait_actions) == 1
        assert wait_actions[0]['duration'] == 1.5
    
    def test_find_shortcuts(self, algorithms):
        """Testa detecção de atalhos."""
        # Caminho que faz uma volta desnecessária
        points = []
        # Vai de (0,0) para (5,0) fazendo volta
        for i in range(6):
            points.append({'x': i, 'y': 0})
        for i in range(1, 6):
            points.append({'x': 5, 'y': i})
        for i in range(4, -1, -1):
            points.append({'x': i, 'y': 5})
        for i in range(4, -1, -1):
            points.append({'x': 0, 'y': i})
        
        shortcuts = algorithms.find_shortcuts(points, max_distance=5)
        assert len(shortcuts) > 0
        
        # Deve encontrar atalho direto de (0,0) para (5,0)
        best_shortcut = max(shortcuts, key=lambda s: s['savings'])
        assert best_shortcut['savings'] > 10
    
    def test_smooth_path(self, algorithms):
        """Testa suavização de caminho."""
        # Caminho com movimento zigzag
        points = [
            {'x': 0, 'y': 0},
            {'x': 1, 'y': 0},
            {'x': 1, 'y': 1},
            {'x': 2, 'y': 1},
            {'x': 2, 'y': 0},
            {'x': 3, 'y': 0}
        ]
        
        result = algorithms.smooth_path(points, window_size=3)
        
        # Deve suavizar mas manter integridade
        assert len(result) == len(points)
        assert result[0] == points[0]  # Primeiro mantido
        assert result[-1] == points[-1]  # Último mantido


class TestPathOptimizer:
    """Testes para o otimizador principal."""
    
    @pytest.fixture
    def optimizer(self):
        """Cria instância do otimizador."""
        return PathOptimizer()
    
    @pytest.fixture
    def sample_path_data(self):
        """Dados de caminho para teste."""
        return [
            {"type": "move", "x": 100, "y": 100},
            {"type": "move", "x": 101, "y": 100},
            {"type": "move", "x": 102, "y": 100},
            {"type": "move", "x": 103, "y": 100},
            {"type": "move", "x": 103, "y": 101},
            {"type": "wait", "duration": 0.05},
            {"type": "move", "x": 103, "y": 102},
            {"type": "click", "screen_x": 500, "screen_y": 300, "button": "left"}
        ]
    
    @pytest.fixture
    def temp_path_file(self, sample_path_data):
        """Cria arquivo temporário com caminho."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(sample_path_data, f)
            temp_path = f.name
        yield temp_path
        os.unlink(temp_path)
    
    def test_analyze_path(self, optimizer, temp_path_file):
        """Testa análise de caminho."""
        report = optimizer.analyze_path(temp_path_file)
        
        assert 'error' not in report
        assert 'original_stats' in report
        assert 'issues' in report
        assert 'optimization_score' in report
        
        # Deve detectar pontos redundantes
        assert 'redundant_points' in report['issues']
    
    def test_suggest_optimizations(self, optimizer, temp_path_file):
        """Testa geração de sugestões."""
        result = optimizer.suggest_optimizations(temp_path_file)
        
        assert 'analysis' in result
        assert 'suggestions' in result
        
        suggestions = result['suggestions']
        assert len(suggestions) > 0
        
        # Deve sugerir remoção de redundantes
        redundant_sugg = next((s for s in suggestions if s['type'] == 'remove_redundant'), None)
        assert redundant_sugg is not None
    
    def test_optimize_path_remove_redundant(self, optimizer, temp_path_file):
        """Testa otimização removendo redundantes."""
        success, output_file = optimizer.optimize_path(
            temp_path_file, 
            ['remove_redundant']
        )
        
        assert success is True
        assert os.path.exists(output_file)
        
        # Verificar resultado
        with open(output_file, 'r') as f:
            optimized = json.load(f)
        
        # Deve ter menos ações
        assert len(optimized) < 8  # Original tem 8
        
        # Cleanup
        os.unlink(output_file)
    
    def test_preview_optimization(self, optimizer, temp_path_file):
        """Testa prévia de otimização."""
        preview = optimizer.preview_optimization(temp_path_file, 'remove_redundant')
        
        assert 'error' not in preview
        assert 'original' in preview
        assert 'optimized' in preview
        assert 'comparison' in preview
        
        # Deve mostrar redução
        assert preview['comparison']['actions_removed'] > 0
    
    def test_optimization_with_loops(self, optimizer):
        """Testa otimização com loops."""
        # Criar caminho com loop
        loop_path = [
            {"type": "move", "x": 0, "y": 0},
            {"type": "move", "x": 1, "y": 0},
            {"type": "move", "x": 2, "y": 0},
            {"type": "move", "x": 2, "y": 1},
            {"type": "move", "x": 1, "y": 1},
            {"type": "move", "x": 1, "y": 0},  # Volta
            {"type": "move", "x": 3, "y": 0}
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(loop_path, f)
            temp_path = f.name
        
        try:
            report = optimizer.analyze_path(temp_path)
            assert 'loops' in report['issues']
            
            # Otimizar removendo loops
            success, output = optimizer.optimize_path(temp_path, ['remove_loops'])
            assert success is True
            
            # Verificar que loop foi removido
            with open(output, 'r') as f:
                optimized = json.load(f)
            assert len(optimized) < len(loop_path)
            
            os.unlink(output)
        finally:
            os.unlink(temp_path)


class TestOptimizationSuggestions:
    """Testes para o sistema de sugestões."""
    
    @pytest.fixture
    def suggestions(self):
        """Cria instância do sistema de sugestões."""
        return OptimizationSuggestions()
    
    def test_generate_suggestions_redundant(self, suggestions):
        """Testa geração de sugestões para pontos redundantes."""
        analysis = {
            'issues': {
                'redundant_points': {
                    'count': 10,
                    'percentage': 25.0
                }
            },
            'optimization_score': 75.0
        }
        
        result = suggestions.generate_suggestions(analysis)
        
        assert len(result) > 0
        redundant_sugg = next((s for s in result if s['type'] == 'remove_redundant'), None)
        assert redundant_sugg is not None
        assert redundant_sugg['priority'] == 'média'
    
    def test_format_suggestion(self, suggestions):
        """Testa formatação de sugestão."""
        suggestion = {
            'type': 'remove_redundant',
            'priority': 'alta',
            'title': 'Remover pontos redundantes',
            'description': 'Remover 10 pontos desnecessários',
            'impact': 'Redução de 25% das ações',
            'risk': 'baixo',
            'estimated_improvement': 20.0
        }
        
        formatted = suggestions.format_suggestion(suggestion)
        
        assert '🔴' in formatted  # Emoji de alta prioridade
        assert 'REMOVER PONTOS REDUNDANTES' in formatted
        assert '25%' in formatted
        assert '✅ baixo' in formatted  # Risco baixo
    
    def test_format_all_suggestions_empty(self, suggestions):
        """Testa formatação quando não há sugestões."""
        formatted = suggestions.format_all_suggestions([])
        assert 'já está bem otimizado' in formatted
    
    def test_priority_calculation(self, suggestions):
        """Testa cálculo de prioridade."""
        assert suggestions._calculate_priority(5, 10, 30) == 'baixa'
        assert suggestions._calculate_priority(15, 10, 30) == 'média'
        assert suggestions._calculate_priority(35, 10, 30) == 'alta'