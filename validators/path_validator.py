"""
Validador de caminhos para o PokeTibia Bot.
Verifica integridade, continuidade e viabilidade dos caminhos.
"""

import json
import os
from typing import Dict, List, Tuple, Optional, Any
import logging

logger = logging.getLogger(__name__)


class PathValidator:
    """Valida arquivos de caminho antes da execução."""
    
    def __init__(self, max_distance_warning: int = 5):
        """
        Inicializa o validador.
        
        Args:
            max_distance_warning: Distância máxima entre pontos antes de gerar aviso
        """
        self.max_distance_warning = max_distance_warning
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.info: List[str] = []
    
    def validate_path_file(self, path_file: str) -> Tuple[bool, Dict[str, Any]]:
        """
        Valida um arquivo de caminho completo.
        
        Args:
            path_file: Caminho para o arquivo JSON
            
        Returns:
            Tupla (válido, relatório)
        """
        self.errors = []
        self.warnings = []
        self.info = []
        
        # Verificar se arquivo existe
        if not os.path.exists(path_file):
            self.errors.append(f"Arquivo não encontrado: {path_file}")
            return False, self._generate_report()
        
        # Verificar extensão
        if not path_file.endswith('.json'):
            self.errors.append("Arquivo deve ter extensão .json")
            return False, self._generate_report()
        
        # Tentar carregar JSON
        try:
            with open(path_file, 'r', encoding='utf-8') as f:
                path_data = json.load(f)
        except json.JSONDecodeError as e:
            self.errors.append(f"Erro ao decodificar JSON: {e}")
            return False, self._generate_report()
        except Exception as e:
            self.errors.append(f"Erro ao ler arquivo: {e}")
            return False, self._generate_report()
        
        # Validar estrutura
        if not isinstance(path_data, list):
            self.errors.append("Caminho deve ser uma lista de ações")
            return False, self._generate_report()
        
        if len(path_data) == 0:
            self.errors.append("Caminho está vazio")
            return False, self._generate_report()
        
        # Validar cada ação
        self._validate_actions(path_data)
        
        # Validar continuidade (apenas para movimentos)
        move_actions = [a for a in path_data if a.get('type', 'move') == 'move']
        if move_actions:
            self._validate_continuity(move_actions)
        
        # Analisar estatísticas
        self._analyze_path_stats(path_data)
        
        # Determinar se é válido
        is_valid = len(self.errors) == 0
        
        return is_valid, self._generate_report()
    
    def validate_path_data(self, path_data: List[Dict[str, Any]]) -> Tuple[bool, Dict[str, Any]]:
        """
        Valida dados de caminho já carregados.
        
        Args:
            path_data: Lista de ações do caminho
            
        Returns:
            Tupla (válido, relatório)
        """
        self.errors = []
        self.warnings = []
        self.info = []
        
        # Validar estrutura
        if not isinstance(path_data, list):
            self.errors.append("Caminho deve ser uma lista de ações")
            return False, self._generate_report()
        
        if len(path_data) == 0:
            self.errors.append("Caminho está vazio")
            return False, self._generate_report()
        
        # Validar ações e continuidade
        self._validate_actions(path_data)
        
        move_actions = [a for a in path_data if a.get('type', 'move') == 'move']
        if move_actions:
            self._validate_continuity(move_actions)
        
        self._analyze_path_stats(path_data)
        
        is_valid = len(self.errors) == 0
        return is_valid, self._generate_report()
    
    def _validate_actions(self, actions: List[Dict[str, Any]]) -> None:
        """Valida cada ação individualmente."""
        for i, action in enumerate(actions):
            action_type = action.get('type', 'move')
            
            if action_type == 'move':
                # Validar coordenadas
                if 'x' not in action or 'y' not in action:
                    self.errors.append(f"Ação {i}: movimento sem coordenadas x,y")
                    continue
                
                try:
                    x = int(action['x'])
                    y = int(action['y'])
                    
                    # Verificar limites razoáveis (mapa típico do Tibia)
                    if not (0 <= x <= 65535) or not (0 <= y <= 65535):
                        self.warnings.append(f"Ação {i}: coordenadas fora dos limites típicos ({x}, {y})")
                        
                except (ValueError, TypeError):
                    self.errors.append(f"Ação {i}: coordenadas inválidas")
                    
            elif action_type == 'click':
                # Validar clique
                if 'screen_x' not in action or 'screen_y' not in action:
                    self.errors.append(f"Ação {i}: clique sem coordenadas de tela")
                    continue
                    
                button = action.get('button', 'left')
                if button not in ['left', 'right', 'middle']:
                    self.warnings.append(f"Ação {i}: botão de mouse inválido '{button}'")
                    
            elif action_type == 'wait':
                # Validar espera
                if 'duration' not in action:
                    self.errors.append(f"Ação {i}: espera sem duração")
                    continue
                    
                try:
                    duration = float(action['duration'])
                    if duration < 0:
                        self.errors.append(f"Ação {i}: duração negativa")
                    elif duration > 60:
                        self.warnings.append(f"Ação {i}: espera muito longa ({duration}s)")
                except (ValueError, TypeError):
                    self.errors.append(f"Ação {i}: duração inválida")
                    
            else:
                self.warnings.append(f"Ação {i}: tipo desconhecido '{action_type}'")
    
    def _validate_continuity(self, move_actions: List[Dict[str, Any]]) -> None:
        """Valida continuidade dos movimentos."""
        large_jumps = 0
        total_distance = 0.0
        
        for i in range(1, len(move_actions)):
            prev = move_actions[i-1]
            curr = move_actions[i]
            
            try:
                dx = abs(curr['x'] - prev['x'])
                dy = abs(curr['y'] - prev['y'])
                distance = dx + dy  # Distância Manhattan
                total_distance += distance
                
                # Verificar saltos grandes
                if distance > self.max_distance_warning:
                    large_jumps += 1
                    if large_jumps <= 3:  # Reportar apenas os primeiros
                        self.warnings.append(
                            f"Salto de {distance} tiles: "
                            f"({prev['x']}, {prev['y']}) → ({curr['x']}, {curr['y']})"
                        )
                        
                # Verificar teleporte (salto muito grande)
                if distance > 50:
                    self.errors.append(
                        f"Possível teleporte detectado (distância: {distance}): "
                        f"({prev['x']}, {prev['y']}) → ({curr['x']}, {curr['y']})"
                    )
                    
            except (KeyError, TypeError):
                self.errors.append(f"Erro ao calcular distância no índice {i}")
        
        if large_jumps > 3:
            self.warnings.append(f"Total de {large_jumps} saltos grandes detectados")
    
    def _analyze_path_stats(self, path_data: List[Dict[str, Any]]) -> None:
        """Analisa estatísticas do caminho."""
        # Contar tipos de ações
        action_counts = {}
        for action in path_data:
            action_type = action.get('type', 'move')
            action_counts[action_type] = action_counts.get(action_type, 0) + 1
        
        # Informações gerais
        self.info.append(f"Total de ações: {len(path_data)}")
        for action_type, count in action_counts.items():
            self.info.append(f"  - {action_type}: {count}")
        
        # Calcular distância total e área coberta
        move_actions = [a for a in path_data if a.get('type', 'move') == 'move']
        if move_actions:
            try:
                xs = [a['x'] for a in move_actions]
                ys = [a['y'] for a in move_actions]
                
                min_x, max_x = min(xs), max(xs)
                min_y, max_y = min(ys), max(ys)
                
                area_width = max_x - min_x + 1
                area_height = max_y - min_y + 1
                
                self.info.append(f"Área coberta: {area_width}x{area_height} tiles")
                self.info.append(f"Coordenadas: ({min_x}, {min_y}) até ({max_x}, {max_y})")
                
                # Estimar tempo de execução
                estimated_time = (
                    len(move_actions) * 0.5 +  # 0.5s por movimento
                    action_counts.get('click', 0) * 0.3 +  # 0.3s por clique
                    sum(a.get('duration', 0) for a in path_data if a.get('type') == 'wait')
                )
                
                self.info.append(f"Tempo estimado: {self._format_duration(estimated_time)}")
                
            except (KeyError, ValueError):
                self.warnings.append("Não foi possível calcular estatísticas completas")
    
    def _format_duration(self, seconds: float) -> str:
        """Formata duração em formato legível."""
        if seconds < 60:
            return f"{seconds:.1f} segundos"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.1f} minutos"
        else:
            hours = seconds / 3600
            return f"{hours:.1f} horas"
    
    def _generate_report(self) -> Dict[str, Any]:
        """Gera relatório de validação."""
        return {
            "valid": len(self.errors) == 0,
            "errors": self.errors.copy(),
            "warnings": self.warnings.copy(),
            "info": self.info.copy(),
            "summary": {
                "error_count": len(self.errors),
                "warning_count": len(self.warnings),
                "status": "OK" if len(self.errors) == 0 else "INVÁLIDO"
            }
        }
    
    def format_report(self, report: Dict[str, Any]) -> str:
        """
        Formata relatório de validação para exibição.
        
        Args:
            report: Relatório gerado por validate_path_*
            
        Returns:
            String formatada para exibição
        """
        lines = []
        lines.append("=" * 60)
        lines.append("RELATÓRIO DE VALIDAÇÃO DE CAMINHO")
        lines.append("=" * 60)
        
        # Status geral
        status = report['summary']['status']
        if status == "OK":
            lines.append(f"✅ Status: {status}")
        else:
            lines.append(f"❌ Status: {status}")
        
        # Erros
        if report['errors']:
            lines.append("\n❌ ERROS:")
            for error in report['errors']:
                lines.append(f"  • {error}")
        
        # Avisos
        if report['warnings']:
            lines.append("\n⚠️  AVISOS:")
            for warning in report['warnings']:
                lines.append(f"  • {warning}")
        
        # Informações
        if report['info']:
            lines.append("\nℹ️  INFORMAÇÕES:")
            for info in report['info']:
                lines.append(f"  • {info}")
        
        lines.append("\n" + "=" * 60)
        
        return "\n".join(lines)