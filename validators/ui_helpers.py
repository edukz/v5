"""
Helpers de UI para melhorar a experiência do usuário.
Inclui auto-complete, formatação de erros e confirmações.
"""

import os
import time
import difflib
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class UIHelper:
    """Fornece melhorias de interface para o usuário."""
    
    def __init__(self):
        self.command_history: List[str] = []
        self.max_history = 50
    
    def fuzzy_match_path(self, partial_name: str, available_paths: List[str]) -> Optional[str]:
        """
        Encontra o melhor match para um nome parcial de caminho.
        
        Args:
            partial_name: Nome parcial digitado pelo usuário
            available_paths: Lista de caminhos disponíveis
            
        Returns:
            Melhor match ou None se não encontrar
        """
        if not partial_name or not available_paths:
            return None
        
        # Preparar nomes para comparação
        partial_lower = partial_name.lower()
        path_names = [os.path.basename(p).lower() for p in available_paths]
        
        # Busca exata primeiro
        for i, name in enumerate(path_names):
            if partial_lower == name or partial_lower == name.replace('.json', ''):
                return available_paths[i]
        
        # Busca por início
        matches = []
        for i, name in enumerate(path_names):
            if name.startswith(partial_lower) or name.replace('.json', '').startswith(partial_lower):
                matches.append((available_paths[i], name))
        
        if len(matches) == 1:
            return matches[0][0]
        elif len(matches) > 1:
            # Se múltiplos matches, retornar o menor
            matches.sort(key=lambda x: len(x[1]))
            return matches[0][0]
        
        # Busca fuzzy usando difflib
        close_matches = difflib.get_close_matches(
            partial_lower, 
            [n.replace('.json', '') for n in path_names], 
            n=1, 
            cutoff=0.6
        )
        
        if close_matches:
            # Encontrar o índice do match
            for i, name in enumerate(path_names):
                if name.replace('.json', '') == close_matches[0]:
                    return available_paths[i]
        
        return None
    
    def suggest_paths(self, partial_name: str, available_paths: List[str], max_suggestions: int = 5) -> List[str]:
        """
        Sugere caminhos baseados em entrada parcial.
        
        Args:
            partial_name: Nome parcial
            available_paths: Lista de caminhos disponíveis
            max_suggestions: Número máximo de sugestões
            
        Returns:
            Lista de sugestões
        """
        if not partial_name:
            # Se vazio, retornar os mais recentes
            sorted_paths = sorted(available_paths, key=lambda x: os.path.getmtime(x), reverse=True)
            return sorted_paths[:max_suggestions]
        
        partial_lower = partial_name.lower()
        suggestions = []
        
        # Coletar todos os matches
        for path in available_paths:
            name = os.path.basename(path).lower()
            name_no_ext = name.replace('.json', '')
            
            # Pontuação baseada em quão bom é o match
            score = 0
            if partial_lower == name_no_ext:
                score = 100  # Match exato
            elif name_no_ext.startswith(partial_lower):
                score = 90 - len(name_no_ext)  # Prefixo (menor é melhor)
            elif partial_lower in name_no_ext:
                score = 50 - name_no_ext.index(partial_lower)  # Contém
            else:
                # Match fuzzy
                ratio = difflib.SequenceMatcher(None, partial_lower, name_no_ext).ratio()
                if ratio > 0.5:
                    score = int(ratio * 40)
            
            if score > 0:
                suggestions.append((path, score))
        
        # Ordenar por score e retornar top N
        suggestions.sort(key=lambda x: x[1], reverse=True)
        return [s[0] for s in suggestions[:max_suggestions]]
    
    def confirm_action(self, message: str, default: bool = False, timeout: int = 30) -> bool:
        """
        Solicita confirmação do usuário com timeout.
        
        Args:
            message: Mensagem para exibir
            default: Valor padrão se timeout
            timeout: Tempo limite em segundos
            
        Returns:
            True se confirmado, False caso contrário
        """
        print(f"\n⚠️  {message}")
        print(f"{'[S/n]' if default else '[s/N]'} ", end='', flush=True)
        
        # Usar abordagem simples que funciona em todas as plataformas
        try:
            # Importar threading para timeout multiplataforma
            import threading
            import sys
            
            result = [None]  # Lista para armazenar resultado (mutável)
            
            def get_input():
                try:
                    result[0] = input().strip().lower()
                except:
                    result[0] = ""
            
            # Thread para capturar input
            input_thread = threading.Thread(target=get_input)
            input_thread.daemon = True
            input_thread.start()
            
            # Aguardar timeout
            input_thread.join(timeout)
            
            if input_thread.is_alive():
                # Timeout ocorreu
                print(f"\n(Timeout - usando padrão: {'Sim' if default else 'Não'})")
                return default
            else:
                # Input recebido
                response = result[0]
                if response:
                    return response.startswith('s')
                else:
                    return default
                    
        except Exception as e:
            # Fallback - input simples sem timeout
            logger.warning(f"Erro no confirm_action: {e}")
            try:
                response = input().strip().lower()
                return response.startswith('s') if response else default
            except:
                return default
    
    def show_path_preview(self, path_data: List[Dict[str, Any]], max_actions: int = 10) -> str:
        """
        Cria uma prévia visual do caminho.
        
        Args:
            path_data: Dados do caminho
            max_actions: Número máximo de ações para mostrar
            
        Returns:
            String com a prévia formatada
        """
        lines = []
        lines.append("=" * 60)
        lines.append("PRÉVIA DO CAMINHO")
        lines.append("=" * 60)
        
        # Estatísticas gerais
        total_actions = len(path_data)
        action_types = {}
        
        for action in path_data:
            action_type = action.get('type', 'move')
            action_types[action_type] = action_types.get(action_type, 0) + 1
        
        lines.append(f"Total de ações: {total_actions}")
        for atype, count in action_types.items():
            lines.append(f"  • {atype}: {count}")
        
        # Primeiras e últimas ações
        lines.append("\nPrimeiras ações:")
        for i, action in enumerate(path_data[:max_actions//2]):
            lines.append(f"  {i+1}. {self._format_action(action)}")
        
        if total_actions > max_actions:
            lines.append(f"  ... ({total_actions - max_actions} ações omitidas)")
            
            lines.append("\nÚltimas ações:")
            start_idx = total_actions - max_actions//2
            for i, action in enumerate(path_data[start_idx:], start_idx):
                lines.append(f"  {i+1}. {self._format_action(action)}")
        
        lines.append("=" * 60)
        return "\n".join(lines)
    
    def _format_action(self, action: Dict[str, Any]) -> str:
        """Formata uma ação para exibição."""
        action_type = action.get('type', 'move')
        
        if action_type == 'move':
            return f"Mover para ({action.get('x', '?')}, {action.get('y', '?')})"
        elif action_type == 'click':
            button = action.get('button', 'left')
            return f"Clicar {button} em ({action.get('screen_x', '?')}, {action.get('screen_y', '?')})"
        elif action_type == 'wait':
            return f"Aguardar {action.get('duration', '?')}s"
        else:
            return f"Ação desconhecida: {action_type}"
    
    def format_error(self, error: Exception, suggestions: bool = True) -> str:
        """
        Formata erro de forma amigável com sugestões.
        
        Args:
            error: Exceção ocorrida
            suggestions: Se deve incluir sugestões
            
        Returns:
            Mensagem de erro formatada
        """
        error_type = type(error).__name__
        error_msg = str(error)
        
        lines = []
        lines.append("❌ ERRO DETECTADO")
        lines.append("=" * 40)
        lines.append(f"Tipo: {error_type}")
        lines.append(f"Descrição: {error_msg}")
        
        if suggestions:
            # Sugestões baseadas no tipo de erro
            suggestions_list = self._get_error_suggestions(error)
            if suggestions_list:
                lines.append("\n💡 SUGESTÕES:")
                for suggestion in suggestions_list:
                    lines.append(f"  • {suggestion}")
        
        lines.append("=" * 40)
        return "\n".join(lines)
    
    def _get_error_suggestions(self, error: Exception) -> List[str]:
        """Retorna sugestões baseadas no tipo de erro."""
        suggestions = []
        error_msg = str(error).lower()
        
        if "file not found" in error_msg or "no such file" in error_msg:
            suggestions.append("Verifique se o nome do arquivo está correto")
            suggestions.append("Use a função de auto-complete para encontrar o arquivo")
            suggestions.append("Certifique-se de que o arquivo está na pasta 'paths/'")
            
        elif "json" in error_msg:
            suggestions.append("Verifique se o arquivo é um JSON válido")
            suggestions.append("Use um validador JSON online para verificar a sintaxe")
            suggestions.append("Certifique-se de que não há vírgulas extras ou aspas faltando")
            
        elif "permission" in error_msg or "access" in error_msg:
            suggestions.append("Verifique se você tem permissão para acessar o arquivo")
            suggestions.append("Tente executar como administrador")
            suggestions.append("Feche outros programas que possam estar usando o arquivo")
            
        elif "memory" in error_msg or "process" in error_msg:
            suggestions.append("Verifique se o jogo está aberto")
            suggestions.append("Execute como administrador")
            suggestions.append("Reinicie o bot e tente novamente")
            
        elif "keyboard" in error_msg or "mouse" in error_msg:
            suggestions.append("Certifique-se de que o bot tem permissões de input")
            suggestions.append("Desative antivírus temporariamente")
            suggestions.append("Execute como administrador")
            
        else:
            # Sugestões genéricas
            suggestions.append("Verifique os logs para mais detalhes")
            suggestions.append("Tente reiniciar o bot")
            suggestions.append("Consulte a documentação para mais informações")
        
        return suggestions
    
    def add_to_history(self, command: str) -> None:
        """Adiciona comando ao histórico."""
        if command and command not in self.command_history:
            self.command_history.append(command)
            if len(self.command_history) > self.max_history:
                self.command_history.pop(0)
    
    def get_history(self) -> List[str]:
        """Retorna histórico de comandos."""
        return self.command_history.copy()
    
    def show_progress_bar(self, current: int, total: int, width: int = 50) -> str:
        """
        Cria uma barra de progresso visual.
        
        Args:
            current: Valor atual
            total: Valor total
            width: Largura da barra
            
        Returns:
            String com a barra de progresso
        """
        if total == 0:
            return "[" + "?" * width + "]"
        
        percentage = current / total
        filled = int(width * percentage)
        empty = width - filled
        
        bar = "[" + "█" * filled + "░" * empty + "]"
        return f"{bar} {percentage*100:.1f}% ({current}/{total})"