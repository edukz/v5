"""
Sistema de sugestões para otimização de caminhos.
"""

from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class OptimizationSuggestions:
    """Gera sugestões baseadas em análise de caminhos."""
    
    def generate_suggestions(self, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Gera lista de sugestões baseada na análise.
        
        Args:
            analysis: Resultado da análise do caminho
            
        Returns:
            Lista de sugestões ordenadas por prioridade
        """
        suggestions = []
        
        # Verificar issues encontradas
        issues = analysis.get('issues', {})
        optimizations = analysis.get('optimizations', {})
        
        # 1. Pontos redundantes
        if 'redundant_points' in issues:
            redundant = issues['redundant_points']
            if redundant['count'] > 0:
                suggestions.append({
                    'type': 'remove_redundant',
                    'priority': self._calculate_priority(redundant['percentage'], 10, 30),
                    'title': 'Remover pontos redundantes',
                    'description': f"Remover {redundant['count']} pontos desnecessários em linha reta",
                    'impact': f"Redução de {redundant['percentage']:.1f}% das ações de movimento",
                    'risk': 'baixo',
                    'estimated_improvement': redundant['percentage'] * 0.8
                })
        
        # 2. Loops
        if 'loops' in issues:
            loops_info = issues['loops']
            if loops_info['count'] > 0:
                suggestions.append({
                    'type': 'remove_loops',
                    'priority': 'alta',
                    'title': 'Remover loops detectados',
                    'description': f"Eliminar {loops_info['count']} voltas desnecessárias",
                    'impact': f"Economia de {loops_info['total_wasted_steps']} passos",
                    'risk': 'médio',
                    'warning': 'Verifique se os loops não são intencionais (ex: contornar obstáculos)',
                    'estimated_improvement': min(30, loops_info['total_wasted_steps'] * 0.5)
                })
        
        # 3. Waits
        if 'waits' in issues:
            wait_info = issues['waits']
            if wait_info['issues']:
                suggestions.append({
                    'type': 'optimize_waits',
                    'priority': 'baixa',
                    'title': 'Otimizar tempos de espera',
                    'description': 'Consolidar ou remover waits desnecessários',
                    'impact': f"Melhorar {len(wait_info['issues'])} problemas com waits",
                    'risk': 'baixo',
                    'details': wait_info['issues'],
                    'estimated_improvement': 5
                })
        
        # 4. Atalhos
        if 'shortcuts' in optimizations:
            shortcuts_info = optimizations['shortcuts']
            if shortcuts_info['count'] > 0:
                suggestions.append({
                    'type': 'apply_shortcuts',
                    'priority': 'média',
                    'title': 'Aplicar atalhos detectados',
                    'description': f"Usar {shortcuts_info['count']} atalhos possíveis",
                    'impact': f"Economia potencial de {shortcuts_info['potential_savings']} passos",
                    'risk': 'alto',
                    'warning': 'Atalhos podem falhar se houver obstáculos no caminho direto',
                    'manual_review': True,
                    'estimated_improvement': shortcuts_info['potential_savings'] * 0.3
                })
        
        # 5. Suavização
        if 'smoothing' in optimizations:
            smooth_info = optimizations['smoothing']
            if smooth_info['can_smooth']:
                suggestions.append({
                    'type': 'smooth_path',
                    'priority': 'baixa',
                    'title': 'Suavizar trajetória',
                    'description': f"Reduzir {smooth_info['sharp_turns']} curvas bruscas",
                    'impact': 'Movimento mais natural e eficiente',
                    'risk': 'médio',
                    'warning': 'Pode alterar ligeiramente o caminho original',
                    'estimated_improvement': smooth_info['percentage'] * 0.2
                })
        
        # 6. Sugestão geral baseada no score
        score = analysis.get('optimization_score', 100)
        if score < 70:
            suggestions.append({
                'type': 'general',
                'priority': 'informativa',
                'title': 'Considerar regravação',
                'description': 'O caminho tem várias oportunidades de melhoria',
                'impact': 'Uma nova gravação com movimento mais direto pode ser mais eficaz',
                'risk': 'nenhum',
                'tip': 'Tente mover-se em linhas retas quando possível'
            })
        
        # Ordenar por prioridade
        priority_order = {'alta': 0, 'média': 1, 'baixa': 2, 'informativa': 3}
        suggestions.sort(key=lambda x: priority_order.get(x['priority'], 4))
        
        return suggestions
    
    def _calculate_priority(self, value: float, threshold_low: float, threshold_high: float) -> str:
        """
        Calcula prioridade baseada em valor e thresholds.
        
        Args:
            value: Valor para avaliar
            threshold_low: Limite para prioridade baixa
            threshold_high: Limite para prioridade alta
            
        Returns:
            'alta', 'média' ou 'baixa'
        """
        if value >= threshold_high:
            return 'alta'
        elif value >= threshold_low:
            return 'média'
        else:
            return 'baixa'
    
    def format_suggestion(self, suggestion: Dict[str, Any]) -> str:
        """
        Formata uma sugestão para exibição.
        
        Args:
            suggestion: Dicionário com dados da sugestão
            
        Returns:
            String formatada
        """
        lines = []
        
        # Cabeçalho com prioridade
        priority_emoji = {
            'alta': '🔴',
            'média': '🟡',
            'baixa': '🟢',
            'informativa': 'ℹ️'
        }
        
        emoji = priority_emoji.get(suggestion['priority'], '❓')
        lines.append(f"\n{emoji} {suggestion['title'].upper()}")
        lines.append("=" * 50)
        
        # Descrição
        lines.append(f"Descrição: {suggestion['description']}")
        
        # Impacto
        if 'impact' in suggestion:
            lines.append(f"Impacto: {suggestion['impact']}")
        
        # Risco
        if 'risk' in suggestion:
            risk_emoji = {'baixo': '✅', 'médio': '⚠️', 'alto': '⚡'}
            lines.append(f"Risco: {risk_emoji.get(suggestion['risk'], '')} {suggestion['risk']}")
        
        # Avisos
        if 'warning' in suggestion:
            lines.append(f"\n⚠️  AVISO: {suggestion['warning']}")
        
        # Detalhes adicionais
        if 'details' in suggestion:
            lines.append("\nDetalhes:")
            for detail in suggestion['details']:
                lines.append(f"  • {detail}")
        
        # Dicas
        if 'tip' in suggestion:
            lines.append(f"\n💡 DICA: {suggestion['tip']}")
        
        # Revisão manual necessária
        if suggestion.get('manual_review'):
            lines.append("\n🔍 Esta otimização requer revisão manual antes de aplicar.")
        
        # Melhoria estimada
        if 'estimated_improvement' in suggestion:
            improvement = suggestion['estimated_improvement']
            if improvement > 20:
                lines.append(f"\n📈 Melhoria estimada: {improvement:.1f}% 🚀")
            elif improvement > 10:
                lines.append(f"\n📈 Melhoria estimada: {improvement:.1f}% ✨")
            else:
                lines.append(f"\n📈 Melhoria estimada: {improvement:.1f}%")
        
        return "\n".join(lines)
    
    def format_all_suggestions(self, suggestions: List[Dict[str, Any]]) -> str:
        """
        Formata todas as sugestões para exibição.
        
        Args:
            suggestions: Lista de sugestões
            
        Returns:
            String formatada com todas as sugestões
        """
        if not suggestions:
            return "\n✅ Caminho já está bem otimizado! Nenhuma sugestão significativa encontrada."
        
        lines = []
        lines.append("\n" + "="*60)
        lines.append("SUGESTÕES DE OTIMIZAÇÃO")
        lines.append("="*60)
        lines.append(f"Total de sugestões: {len(suggestions)}")
        
        # Resumo por prioridade
        high = sum(1 for s in suggestions if s['priority'] == 'alta')
        medium = sum(1 for s in suggestions if s['priority'] == 'média')
        low = sum(1 for s in suggestions if s['priority'] == 'baixa')
        info = sum(1 for s in suggestions if s['priority'] == 'informativa')
        
        if high > 0:
            lines.append(f"  🔴 Alta prioridade: {high}")
        if medium > 0:
            lines.append(f"  🟡 Média prioridade: {medium}")
        if low > 0:
            lines.append(f"  🟢 Baixa prioridade: {low}")
        if info > 0:
            lines.append(f"  ℹ️  Informativas: {info}")
        
        # Detalhar cada sugestão
        for i, suggestion in enumerate(suggestions, 1):
            lines.append(self.format_suggestion(suggestion))
        
        # Resumo final
        total_improvement = sum(s.get('estimated_improvement', 0) for s in suggestions)
        if total_improvement > 0:
            lines.append("\n" + "="*60)
            lines.append(f"💫 POTENCIAL DE MELHORIA TOTAL: até {min(total_improvement, 50):.1f}%")
            lines.append("="*60)
        
        return "\n".join(lines)