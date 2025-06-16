"""
Otimizador principal de caminhos do PokeTibia Bot.
"""

import json
import os
import copy
from datetime import datetime
from typing import Dict, List, Any, Tuple, Optional
import logging

from .algorithms import PathOptimizationAlgorithms
from .suggestions import OptimizationSuggestions
from utils.unified_logging import get_module_logger


class PathOptimizer:
    """Analisa e otimiza caminhos gravados."""
    
    def __init__(self):
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.logger.info("Inicializando PathOptimizer")
        
        self.algorithms = PathOptimizationAlgorithms()
        self.suggestions = OptimizationSuggestions()
        
        self.logger.debug("PathOptimizer inicializado com algoritmos e sugestões")
    
    def analyze_path(self, path_file: str) -> Dict[str, Any]:
        """
        Analisa um caminho e retorna relatório de otimizações possíveis.
        
        Args:
            path_file: Arquivo do caminho
            
        Returns:
            Relatório de análise
        """
        self.logger.info(f"Analisando caminho: {os.path.basename(path_file)}")
        
        try:
            # Carregar caminho
            with open(path_file, 'r', encoding='utf-8') as f:
                path_data = json.load(f)
            
            self.logger.debug(f"Caminho carregado: {len(path_data)} ações")
            
            # Separar por tipo de ação
            move_actions = [a for a in path_data if a.get('type', 'move') == 'move']
            all_actions = path_data
            
            self.logger.debug(f"Encontradas {len(move_actions)} ações de movimento de {len(all_actions)} totais")
            
            # Análises
            report = {
                'file': os.path.basename(path_file),
                'original_stats': self._calculate_stats(path_data),
                'issues': {},
                'optimizations': {},
                'optimization_score': 0.0
            }
            
            # 1. Detectar pontos redundantes
            redundant = self._analyze_redundant_points(move_actions)
            if redundant['count'] > 0:
                report['issues']['redundant_points'] = redundant
            
            # 2. Detectar loops
            loops = self.algorithms.detect_loops(move_actions)
            if loops:
                report['issues']['loops'] = {
                    'count': len(loops),
                    'loops': loops,
                    'total_wasted_steps': sum(end - start for start, end in loops)
                }
            
            # 3. Analisar waits
            wait_analysis = self._analyze_waits(all_actions)
            if wait_analysis['issues']:
                report['issues']['waits'] = wait_analysis
            
            # 4. Detectar possíveis atalhos
            shortcuts = self.algorithms.find_shortcuts(move_actions)
            if shortcuts:
                report['optimizations']['shortcuts'] = {
                    'count': len(shortcuts),
                    'potential_savings': sum(s['savings'] for s in shortcuts),
                    'shortcuts': shortcuts[:5]  # Top 5
                }
            
            # 5. Analisar suavização possível
            smooth_analysis = self._analyze_smoothing_potential(move_actions)
            if smooth_analysis['can_smooth']:
                report['optimizations']['smoothing'] = smooth_analysis
            
            # Calcular score de otimização
            report['optimization_score'] = self._calculate_optimization_score(report)
            
            return report
            
        except Exception as e:
            logger.error(f"Erro ao analisar caminho: {e}")
            return {
                'error': str(e),
                'file': os.path.basename(path_file)
            }
    
    def suggest_optimizations(self, path_file: str) -> Dict[str, Any]:
        """
        Gera sugestões de otimização para um caminho.
        
        Args:
            path_file: Arquivo do caminho
            
        Returns:
            Sugestões de otimização
        """
        # Analisar primeiro
        analysis = self.analyze_path(path_file)
        
        if 'error' in analysis:
            return analysis
        
        # Gerar sugestões baseadas na análise
        suggestions = self.suggestions.generate_suggestions(analysis)
        
        return {
            'analysis': analysis,
            'suggestions': suggestions
        }
    
    def optimize_path(self, path_file: str, optimizations: List[str] = None, 
                     output_file: Optional[str] = None) -> Dict[str, Any]:
        """
        Aplica otimizações automáticas a um caminho.
        
        Args:
            path_file: Arquivo original
            optimizations: Lista de otimizações para aplicar (None = automático)
            output_file: Arquivo de saída (None para gerar automaticamente)
            
        Returns:
            Dicionário com resultado da otimização
        """
        try:
            # Carregar caminho original
            with open(path_file, 'r', encoding='utf-8') as f:
                path_data = json.load(f)
            
            original_stats = self._calculate_stats(path_data)
            optimized_data = copy.deepcopy(path_data)
            applied = []
            
            # Se não especificou otimizações, aplicar automáticas baseadas na análise
            if optimizations is None:
                analysis = self.analyze_path(path_file)
                optimizations = []
                
                # Detectar quais otimizações aplicar automaticamente
                if 'redundant_points' in analysis.get('issues', {}):
                    optimizations.append('remove_redundant')
                
                if 'loops' in analysis.get('issues', {}):
                    optimizations.append('remove_loops')
                
                if 'waits' in analysis.get('issues', {}):
                    optimizations.append('optimize_waits')
                
                if analysis.get('optimizations', {}).get('smoothing', {}).get('can_smooth'):
                    optimizations.append('smooth_path')
            
            # Aplicar otimizações selecionadas
            if 'remove_redundant' in optimizations:
                optimized_data = self._apply_redundant_removal(optimized_data)
                applied.append('remove_redundant')
            
            if 'optimize_waits' in optimizations:
                optimized_data = self.algorithms.optimize_waits(optimized_data)
                applied.append('optimize_waits')
            
            if 'smooth_path' in optimizations:
                optimized_data = self._apply_smoothing(optimized_data)
                applied.append('smooth_path')
            
            if 'remove_loops' in optimizations:
                optimized_data = self._apply_loop_removal(optimized_data)
                applied.append('remove_loops')
            
            new_stats = self._calculate_stats(optimized_data)
            
            return {
                'success': True,
                'optimized_path': optimized_data,
                'original_stats': original_stats,
                'new_stats': new_stats,
                'optimizations_applied': applied
            }
            
        except Exception as e:
            logger.error(f"Erro ao otimizar caminho: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def preview_optimization(self, path_file: str, optimization_type: str) -> Dict[str, Any]:
        """
        Mostra prévia de uma otimização específica.
        
        Args:
            path_file: Arquivo do caminho
            optimization_type: Tipo de otimização
            
        Returns:
            Prévia da otimização
        """
        try:
            with open(path_file, 'r', encoding='utf-8') as f:
                path_data = json.load(f)
            
            original_stats = self._calculate_stats(path_data)
            
            # Aplicar otimização temporariamente
            if optimization_type == 'remove_redundant':
                optimized = self._apply_redundant_removal(path_data.copy())
            elif optimization_type == 'optimize_waits':
                optimized = self.algorithms.optimize_waits(path_data.copy())
            elif optimization_type == 'smooth_path':
                optimized = self._apply_smoothing(path_data.copy())
            elif optimization_type == 'remove_loops':
                optimized = self._apply_loop_removal(path_data.copy())
            else:
                return {'error': f'Tipo de otimização desconhecido: {optimization_type}'}
            
            optimized_stats = self._calculate_stats(optimized)
            
            return {
                'original': original_stats,
                'optimized': optimized_stats,
                'comparison': self._compare_stats(original_stats, optimized_stats)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _calculate_stats(self, path_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calcula estatísticas de um caminho."""
        move_actions = [a for a in path_data if a.get('type', 'move') == 'move']
        
        total_distance = 0
        if len(move_actions) > 1:
            for i in range(1, len(move_actions)):
                dx = abs(move_actions[i]['x'] - move_actions[i-1]['x'])
                dy = abs(move_actions[i]['y'] - move_actions[i-1]['y'])
                total_distance += dx + dy
        
        wait_time = sum(a.get('duration', 0) for a in path_data if a.get('type') == 'wait')
        
        return {
            'total_actions': len(path_data),
            'move_actions': len(move_actions),
            'click_actions': len([a for a in path_data if a.get('type') == 'click']),
            'wait_actions': len([a for a in path_data if a.get('type') == 'wait']),
            'total_distance': total_distance,
            'total_wait_time': wait_time,
            'estimated_time': len(move_actions) * 0.5 + wait_time
        }
    
    def _compare_stats(self, original: Dict[str, Any], optimized: Dict[str, Any]) -> Dict[str, Any]:
        """Compara estatísticas original vs otimizada."""
        return {
            'actions_removed': original['total_actions'] - optimized['total_actions'],
            'distance_saved': original['total_distance'] - optimized['total_distance'],
            'time_saved': original['estimated_time'] - optimized['estimated_time'],
            'percentage_reduced': (1 - optimized['total_actions'] / original['total_actions']) * 100
                                 if original['total_actions'] > 0 else 0
        }
    
    def _analyze_redundant_points(self, move_actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analisa pontos redundantes."""
        if len(move_actions) <= 2:
            return {'count': 0, 'percentage': 0}
        
        original_count = len(move_actions)
        optimized = self.algorithms.remove_redundant_points(move_actions)
        redundant_count = original_count - len(optimized)
        
        return {
            'count': redundant_count,
            'percentage': (redundant_count / original_count) * 100 if original_count > 0 else 0
        }
    
    def _analyze_waits(self, actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analisa ações de wait."""
        waits = [a for a in actions if a.get('type') == 'wait']
        
        if not waits:
            return {'issues': []}
        
        issues = []
        total_wait = sum(w.get('duration', 0) for w in waits)
        
        # Waits muito curtos
        short_waits = [w for w in waits if w.get('duration', 0) < 0.1]
        if short_waits:
            issues.append(f"{len(short_waits)} waits muito curtos (<0.1s)")
        
        # Waits consecutivos
        consecutive = 0
        for i in range(1, len(actions)):
            if actions[i].get('type') == 'wait' and actions[i-1].get('type') == 'wait':
                consecutive += 1
        
        if consecutive > 0:
            issues.append(f"{consecutive} waits consecutivos")
        
        return {
            'total_count': len(waits),
            'total_duration': total_wait,
            'issues': issues
        }
    
    def _analyze_smoothing_potential(self, move_actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analisa potencial de suavização."""
        if len(move_actions) < 10:
            return {'can_smooth': False, 'reason': 'Caminho muito curto'}
        
        # Contar mudanças bruscas de direção
        sharp_turns = 0
        for i in range(1, len(move_actions) - 1):
            prev = move_actions[i - 1]
            curr = move_actions[i]
            next_point = move_actions[i + 1]
            
            # Vetores de direção
            v1 = (curr['x'] - prev['x'], curr['y'] - prev['y'])
            v2 = (next_point['x'] - curr['x'], next_point['y'] - curr['y'])
            
            # Mudança de 90 graus ou mais
            if v1[0] * v2[0] + v1[1] * v2[1] <= 0:
                sharp_turns += 1
        
        can_smooth = sharp_turns > len(move_actions) * 0.1  # Mais de 10% de curvas bruscas
        
        return {
            'can_smooth': can_smooth,
            'sharp_turns': sharp_turns,
            'percentage': (sharp_turns / len(move_actions)) * 100 if move_actions else 0
        }
    
    def _calculate_optimization_score(self, report: Dict[str, Any]) -> float:
        """Calcula score de otimização (0-100)."""
        score = 100.0
        
        # Penalizar por issues
        if 'redundant_points' in report.get('issues', {}):
            score -= report['issues']['redundant_points']['percentage'] * 0.3
        
        if 'loops' in report.get('issues', {}):
            score -= min(20, report['issues']['loops']['count'] * 5)
        
        if 'waits' in report.get('issues', {}):
            score -= min(10, len(report['issues']['waits']['issues']) * 2)
        
        # Bonificar por otimizações possíveis
        if 'shortcuts' in report.get('optimizations', {}):
            potential = report['optimizations']['shortcuts']['potential_savings']
            score = max(0, score - min(30, potential * 0.5))
        
        return max(0, min(100, score))
    
    def _apply_redundant_removal(self, path_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Aplica remoção de pontos redundantes."""
        move_indices = []
        move_actions = []
        
        for i, action in enumerate(path_data):
            if action.get('type', 'move') == 'move':
                move_indices.append(i)
                move_actions.append(action)
        
        # Otimizar movimentos
        optimized_moves = self.algorithms.remove_redundant_points(move_actions)
        
        # Reconstruir path completo
        result = []
        move_iter = iter(optimized_moves)
        
        for i, action in enumerate(path_data):
            if i in move_indices:
                try:
                    result.append(next(move_iter))
                except StopIteration:
                    break
            else:
                result.append(action)
        
        return result
    
    def _apply_smoothing(self, path_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Aplica suavização ao caminho."""
        move_indices = []
        move_actions = []
        
        for i, action in enumerate(path_data):
            if action.get('type', 'move') == 'move':
                move_indices.append(i)
                move_actions.append(action)
        
        # Suavizar movimentos
        smoothed_moves = self.algorithms.smooth_path(move_actions)
        
        # Reconstruir path completo
        result = []
        move_iter = iter(smoothed_moves)
        
        for i, action in enumerate(path_data):
            if i in move_indices:
                try:
                    result.append(next(move_iter))
                except StopIteration:
                    break
            else:
                result.append(action)
        
        return result
    
    def _apply_loop_removal(self, path_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove loops detectados do caminho."""
        move_indices = []
        move_actions = []
        
        for i, action in enumerate(path_data):
            if action.get('type', 'move') == 'move':
                move_indices.append(i)
                move_actions.append(action)
        
        # Detectar loops
        loops = self.algorithms.detect_loops(move_actions)
        
        if not loops:
            return path_data
        
        # Marcar índices para remover (dentro dos loops)
        indices_to_remove = set()
        for start, end in loops:
            for i in range(start + 1, end):
                indices_to_remove.add(move_indices[i])
        
        # Reconstruir sem os índices marcados
        result = []
        for i, action in enumerate(path_data):
            if i not in indices_to_remove:
                result.append(action)
        
        return result