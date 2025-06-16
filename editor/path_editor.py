"""
Editor visual de caminhos para o PokeTibia Bot.
Permite editar caminhos existentes sem precisar regravar.
"""
import os
import json
import math
from typing import List, Dict, Any, Optional, Tuple
from copy import deepcopy
from utils.unified_logging import get_logger


class PathEditor:
    """Editor visual e interativo de caminhos."""
    
    def __init__(self, path_file: Optional[str] = None):
        """
        Inicializa o editor de caminhos.
        
        Args:
            path_file: Caminho para o arquivo JSON a editar
        """
        self.logger = get_logger(__name__)
        self.path_file = path_file
        self.path_data = []
        self.original_path = []
        self.undo_stack = []
        self.redo_stack = []
        
        if path_file and os.path.exists(path_file):
            self.load_path(path_file)
    
    def load_path(self, path_file: str) -> bool:
        """
        Carrega um arquivo de caminho.
        
        Args:
            path_file: Caminho para o arquivo
            
        Returns:
            True se carregado com sucesso
        """
        try:
            with open(path_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Suporta formato antigo (lista) e novo (objeto)
            if isinstance(data, list):
                self.path_data = data
            else:
                self.path_data = data.get('path', [])
            
            self.original_path = deepcopy(self.path_data)
            self.path_file = path_file
            self.logger.info(f"Caminho carregado: {len(self.path_data)} pontos")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar caminho: {e}")
            return False
    
    def save_path(self, output_file: Optional[str] = None) -> bool:
        """
        Salva o caminho editado.
        
        Args:
            output_file: Arquivo de saída (None = sobrescrever original)
            
        Returns:
            True se salvo com sucesso
        """
        try:
            output = output_file or self.path_file
            
            # Criar backup do original
            if not output_file and os.path.exists(self.path_file):
                backup_file = self.path_file.replace('.json', '_backup.json')
                os.rename(self.path_file, backup_file)
                self.logger.info(f"Backup criado: {backup_file}")
            
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(self.path_data, f, indent=2)
            
            self.logger.info(f"Caminho salvo: {output}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar caminho: {e}")
            return False
    
    def add_point(self, index: int, point: Dict[str, Any]) -> bool:
        """
        Adiciona um ponto no caminho.
        
        Args:
            index: Posição onde inserir
            point: Dados do ponto
            
        Returns:
            True se adicionado com sucesso
        """
        try:
            if 0 <= index <= len(self.path_data):
                self._save_undo_state()
                self.path_data.insert(index, point)
                self.logger.info(f"Ponto adicionado na posição {index}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Erro ao adicionar ponto: {e}")
            return False
    
    def remove_point(self, index: int) -> bool:
        """
        Remove um ponto do caminho.
        
        Args:
            index: Índice do ponto a remover
            
        Returns:
            True se removido com sucesso
        """
        try:
            if 0 <= index < len(self.path_data):
                self._save_undo_state()
                removed = self.path_data.pop(index)
                self.logger.info(f"Ponto {index} removido: ({removed.get('x')}, {removed.get('y')})")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Erro ao remover ponto: {e}")
            return False
    
    def move_point(self, index: int, new_x: int, new_y: int, new_z: Optional[int] = None) -> bool:
        """
        Move um ponto para nova posição.
        
        Args:
            index: Índice do ponto
            new_x: Nova coordenada X
            new_y: Nova coordenada Y
            new_z: Nova coordenada Z (opcional)
            
        Returns:
            True se movido com sucesso
        """
        try:
            if 0 <= index < len(self.path_data):
                self._save_undo_state()
                self.path_data[index]['x'] = new_x
                self.path_data[index]['y'] = new_y
                if new_z is not None:
                    self.path_data[index]['z'] = new_z
                self.logger.info(f"Ponto {index} movido para ({new_x}, {new_y})")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Erro ao mover ponto: {e}")
            return False
    
    def smooth_segment(self, start_idx: int, end_idx: int, smoothness: float = 0.5) -> bool:
        """
        Suaviza um segmento do caminho.
        
        Args:
            start_idx: Índice inicial
            end_idx: Índice final
            smoothness: Fator de suavização (0-1)
            
        Returns:
            True se suavizado com sucesso
        """
        try:
            if start_idx < 0 or end_idx >= len(self.path_data) or start_idx >= end_idx:
                return False
            
            self._save_undo_state()
            
            # Aplica suavização simples (média móvel)
            segment = self.path_data[start_idx:end_idx+1]
            smoothed = self._apply_smoothing(segment, smoothness)
            
            # Substitui o segmento
            self.path_data[start_idx:end_idx+1] = smoothed
            self.logger.info(f"Segmento {start_idx}-{end_idx} suavizado")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao suavizar segmento: {e}")
            return False
    
    def optimize_path(self, remove_redundant: bool = True, smooth_curves: bool = True) -> int:
        """
        Otimiza o caminho completo.
        
        Args:
            remove_redundant: Remover pontos redundantes
            smooth_curves: Suavizar curvas bruscas
            
        Returns:
            Número de pontos otimizados
        """
        self._save_undo_state()
        optimized = 0
        
        if remove_redundant:
            optimized += self._remove_redundant_points()
        
        if smooth_curves:
            optimized += self._smooth_sharp_turns()
        
        self.logger.info(f"Caminho otimizado: {optimized} pontos modificados")
        return optimized
    
    def add_checkpoint(self, index: int, name: str) -> bool:
        """
        Adiciona um checkpoint no caminho.
        
        Args:
            index: Posição do checkpoint
            name: Nome do checkpoint
            
        Returns:
            True se adicionado com sucesso
        """
        try:
            if 0 <= index < len(self.path_data):
                self._save_undo_state()
                self.path_data[index]['checkpoint'] = name
                self.logger.info(f"Checkpoint '{name}' adicionado no ponto {index}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Erro ao adicionar checkpoint: {e}")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Retorna estatísticas do caminho.
        
        Returns:
            Dicionário com estatísticas
        """
        stats = {
            'total_points': len(self.path_data),
            'total_distance': 0,
            'checkpoints': 0,
            'sharp_turns': 0,
            'redundant_points': 0
        }
        
        for i in range(1, len(self.path_data)):
            prev = self.path_data[i-1]
            curr = self.path_data[i]
            
            # Verifica se ambos os pontos têm coordenadas válidas
            if not all('x' in p and 'y' in p for p in [prev, curr]):
                continue
            
            # Calcula distância
            dist = abs(curr['x'] - prev['x']) + abs(curr['y'] - prev['y'])
            stats['total_distance'] += dist
            
            # Conta checkpoints
            if 'checkpoint' in curr:
                stats['checkpoints'] += 1
            
            # Detecta curvas bruscas
            if i < len(self.path_data) - 1:
                next_point = self.path_data[i+1]
                if self._is_sharp_turn(prev, curr, next_point):
                    stats['sharp_turns'] += 1
            
            # Detecta pontos redundantes
            if dist == 0:
                stats['redundant_points'] += 1
        
        return stats
    
    def undo(self) -> bool:
        """Desfaz última operação."""
        if self.undo_stack:
            self._save_redo_state()
            self.path_data = self.undo_stack.pop()
            self.logger.info("Operação desfeita")
            return True
        return False
    
    def redo(self) -> bool:
        """Refaz operação desfeita."""
        if self.redo_stack:
            self._save_undo_state()
            self.path_data = self.redo_stack.pop()
            self.logger.info("Operação refeita")
            return True
        return False
    
    def _save_undo_state(self):
        """Salva estado atual para undo."""
        self.undo_stack.append(deepcopy(self.path_data))
        # Limita tamanho da pilha
        if len(self.undo_stack) > 50:
            self.undo_stack.pop(0)
        # Limpa redo ao fazer nova operação
        self.redo_stack.clear()
    
    def _save_redo_state(self):
        """Salva estado atual para redo."""
        self.redo_stack.append(deepcopy(self.path_data))
        if len(self.redo_stack) > 50:
            self.redo_stack.pop(0)
    
    def _apply_smoothing(self, segment: List[Dict], smoothness: float) -> List[Dict]:
        """Aplica suavização a um segmento."""
        if len(segment) < 3:
            return segment
        
        smoothed = []
        for i in range(len(segment)):
            if i == 0 or i == len(segment) - 1:
                smoothed.append(segment[i])
            else:
                # Média ponderada com vizinhos
                prev = segment[i-1]
                curr = segment[i]
                next_p = segment[i+1]
                
                new_point = curr.copy()
                new_point['x'] = int(curr['x'] * (1 - smoothness) + 
                                   (prev['x'] + next_p['x']) / 2 * smoothness)
                new_point['y'] = int(curr['y'] * (1 - smoothness) + 
                                   (prev['y'] + next_p['y']) / 2 * smoothness)
                smoothed.append(new_point)
        
        return smoothed
    
    def _remove_redundant_points(self) -> int:
        """Remove pontos redundantes (mesma posição ou linha reta)."""
        removed = 0
        i = 1
        
        while i < len(self.path_data) - 1:
            prev = self.path_data[i-1]
            curr = self.path_data[i]
            next_p = self.path_data[i+1]
            
            # Remove pontos duplicados ou em linha reta
            if (self._points_equal(prev, curr) or 
                self._is_straight_line(prev, curr, next_p)):
                self.path_data.pop(i)
                removed += 1
            else:
                i += 1
        
        return removed
    
    def _smooth_sharp_turns(self) -> int:
        """Suaviza curvas muito bruscas."""
        smoothed = 0
        
        for i in range(1, len(self.path_data) - 1):
            prev = self.path_data[i-1]
            curr = self.path_data[i]
            next_p = self.path_data[i+1]
            
            if self._is_sharp_turn(prev, curr, next_p):
                # Aplica suavização local
                self.smooth_segment(i-1, i+1, 0.3)
                smoothed += 1
        
        return smoothed
    
    def _points_equal(self, p1: Dict, p2: Dict) -> bool:
        """Verifica se dois pontos são iguais."""
        return p1['x'] == p2['x'] and p1['y'] == p2['y']
    
    def _is_straight_line(self, p1: Dict, p2: Dict, p3: Dict) -> bool:
        """Verifica se três pontos formam linha reta."""
        # Calcula vetores
        v1 = (p2['x'] - p1['x'], p2['y'] - p1['y'])
        v2 = (p3['x'] - p2['x'], p3['y'] - p2['y'])
        
        # Verifica se são colineares
        return v1[0] * v2[1] == v1[1] * v2[0]
    
    def _is_sharp_turn(self, p1: Dict, p2: Dict, p3: Dict, threshold: float = 90) -> bool:
        """Verifica se há uma curva brusca."""
        # Verifica se todos os pontos têm coordenadas válidas
        if not all('x' in p and 'y' in p for p in [p1, p2, p3]):
            return False
        
        # Calcula ângulo entre os vetores
        v1 = (p2['x'] - p1['x'], p2['y'] - p1['y'])
        v2 = (p3['x'] - p2['x'], p3['y'] - p2['y'])
        
        # Evita divisão por zero
        if v1 == (0, 0) or v2 == (0, 0):
            return False
        
        # Calcula ângulo
        dot = v1[0] * v2[0] + v1[1] * v2[1]
        mag1 = math.sqrt(v1[0]**2 + v1[1]**2)
        mag2 = math.sqrt(v2[0]**2 + v2[1]**2)
        
        if mag1 * mag2 == 0:
            return False
        
        cos_angle = dot / (mag1 * mag2)
        cos_angle = max(-1, min(1, cos_angle))  # Clamp para evitar erros
        angle = math.degrees(math.acos(cos_angle))
        
        return angle < threshold