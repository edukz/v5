"""
Algoritmos de otimização para caminhos.
"""

import math
from typing import List, Dict, Any, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class PathOptimizationAlgorithms:
    """Implementa diversos algoritmos de otimização de caminhos."""
    
    @staticmethod
    def douglas_peucker(points: List[Tuple[float, float]], epsilon: float) -> List[Tuple[float, float]]:
        """
        Algoritmo Douglas-Peucker para simplificação de caminhos.
        Remove pontos que não contribuem significativamente para a forma do caminho.
        
        Args:
            points: Lista de pontos (x, y)
            epsilon: Tolerância de distância
            
        Returns:
            Lista simplificada de pontos
        """
        if len(points) <= 2:
            return points
        
        # Encontrar o ponto mais distante da linha entre primeiro e último
        first = points[0]
        last = points[-1]
        
        max_distance = 0
        index = 0
        
        for i in range(1, len(points) - 1):
            distance = PathOptimizationAlgorithms._perpendicular_distance(
                points[i], first, last
            )
            if distance > max_distance:
                max_distance = distance
                index = i
        
        # Se a distância máxima é maior que epsilon, recursivamente simplificar
        if max_distance > epsilon:
            # Recursivamente simplificar
            left = PathOptimizationAlgorithms.douglas_peucker(points[:index + 1], epsilon)
            right = PathOptimizationAlgorithms.douglas_peucker(points[index:], epsilon)
            
            # Combinar resultados (removendo ponto duplicado)
            return left[:-1] + right
        else:
            # Simplificar para apenas primeiro e último ponto
            return [first, last]
    
    @staticmethod
    def _perpendicular_distance(point: Tuple[float, float], 
                               line_start: Tuple[float, float], 
                               line_end: Tuple[float, float]) -> float:
        """
        Calcula distância perpendicular de um ponto a uma linha.
        
        Args:
            point: Ponto para calcular distância
            line_start: Início da linha
            line_end: Fim da linha
            
        Returns:
            Distância perpendicular
        """
        x0, y0 = point
        x1, y1 = line_start
        x2, y2 = line_end
        
        # Se linha é um ponto
        if x1 == x2 and y1 == y2:
            return math.sqrt((x0 - x1)**2 + (y0 - y1)**2)
        
        # Calcular distância perpendicular
        numerator = abs((y2 - y1) * x0 - (x2 - x1) * y0 + x2 * y1 - y2 * x1)
        denominator = math.sqrt((y2 - y1)**2 + (x2 - x1)**2)
        
        return numerator / denominator if denominator > 0 else 0
    
    @staticmethod
    def remove_redundant_points(points: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove pontos redundantes em linha reta.
        Mantém apenas pontos onde há mudança de direção.
        
        Args:
            points: Lista de pontos com coordenadas x, y
            
        Returns:
            Lista sem pontos redundantes
        """
        if len(points) <= 2:
            return points
        
        result = [points[0]]  # Sempre manter primeiro ponto
        
        for i in range(1, len(points) - 1):
            prev = points[i - 1]
            curr = points[i]
            next_point = points[i + 1]
            
            # Calcular direções
            dx1 = curr['x'] - prev['x']
            dy1 = curr['y'] - prev['y']
            dx2 = next_point['x'] - curr['x']
            dy2 = next_point['y'] - curr['y']
            
            # Se mudou de direção, manter o ponto
            if dx1 != dx2 or dy1 != dy2:
                result.append(curr)
        
        result.append(points[-1])  # Sempre manter último ponto
        
        return result
    
    @staticmethod
    def detect_loops(points: List[Dict[str, Any]], min_loop_size: int = 3) -> List[Tuple[int, int]]:
        """
        Detecta loops (voltas desnecessárias) no caminho.
        
        Args:
            points: Lista de pontos
            min_loop_size: Tamanho mínimo de um loop
            
        Returns:
            Lista de tuplas (início, fim) de loops detectados
        """
        loops = []
        visited = {}
        
        for i, point in enumerate(points):
            key = (point['x'], point['y'])
            
            if key in visited:
                # Encontrou um ponto revisitado
                start_idx = visited[key]
                loop_size = i - start_idx
                
                if loop_size >= min_loop_size:
                    loops.append((start_idx, i))
            else:
                visited[key] = i
        
        return loops
    
    @staticmethod
    def optimize_waits(actions: List[Dict[str, Any]], min_wait: float = 0.1) -> List[Dict[str, Any]]:
        """
        Otimiza ações de espera removendo waits muito curtos ou consolidando consecutivos.
        
        Args:
            actions: Lista de ações
            min_wait: Duração mínima de wait para manter
            
        Returns:
            Lista otimizada de ações
        """
        result = []
        pending_wait = 0.0
        
        for action in actions:
            if action.get('type') == 'wait':
                duration = action.get('duration', 0)
                if duration < min_wait:
                    # Ignorar waits muito curtos
                    continue
                pending_wait += duration
            else:
                # Se temos wait acumulado, adicionar antes da próxima ação
                if pending_wait > 0:
                    result.append({
                        'type': 'wait',
                        'duration': round(pending_wait, 2)
                    })
                    pending_wait = 0.0
                
                result.append(action)
        
        # Adicionar wait final se houver
        if pending_wait > 0:
            result.append({
                'type': 'wait',
                'duration': round(pending_wait, 2)
            })
        
        return result
    
    @staticmethod
    def find_shortcuts(points: List[Dict[str, Any]], max_distance: int = 5) -> List[Dict[str, Any]]:
        """
        Encontra possíveis atalhos entre pontos distantes no caminho mas próximos no espaço.
        
        Args:
            points: Lista de pontos
            max_distance: Distância máxima para considerar atalho
            
        Returns:
            Lista de atalhos possíveis
        """
        shortcuts = []
        
        for i in range(len(points)):
            for j in range(i + 10, len(points)):  # Pelo menos 10 pontos de distância
                p1 = points[i]
                p2 = points[j]
                
                # Calcular distância Manhattan
                distance = abs(p2['x'] - p1['x']) + abs(p2['y'] - p1['y'])
                
                if distance <= max_distance:
                    path_distance = j - i
                    savings = path_distance - distance
                    
                    if savings > 5:  # Vale a pena se economiza mais de 5 passos
                        shortcuts.append({
                            'from_index': i,
                            'to_index': j,
                            'from_point': (p1['x'], p1['y']),
                            'to_point': (p2['x'], p2['y']),
                            'direct_distance': distance,
                            'path_distance': path_distance,
                            'savings': savings
                        })
        
        return shortcuts
    
    @staticmethod
    def smooth_path(points: List[Dict[str, Any]], window_size: int = 3) -> List[Dict[str, Any]]:
        """
        Suaviza o caminho usando média móvel, mantendo integridade dos tiles.
        
        Args:
            points: Lista de pontos
            window_size: Tamanho da janela para suavização
            
        Returns:
            Caminho suavizado
        """
        if len(points) <= window_size:
            return points
        
        smoothed = []
        
        # Manter primeiros pontos
        for i in range(window_size // 2):
            smoothed.append(points[i])
        
        # Aplicar suavização
        for i in range(window_size // 2, len(points) - window_size // 2):
            # Coletar pontos na janela
            window_points = points[i - window_size // 2 : i + window_size // 2 + 1]
            
            # Verificar se todos os pontos estão próximos (não é um salto)
            max_dist = 0
            for j in range(1, len(window_points)):
                dist = abs(window_points[j]['x'] - window_points[j-1]['x']) + \
                       abs(window_points[j]['y'] - window_points[j-1]['y'])
                max_dist = max(max_dist, dist)
            
            if max_dist <= 2:  # Só suavizar se pontos estão próximos
                # Calcular ponto médio
                avg_x = sum(p['x'] for p in window_points) / len(window_points)
                avg_y = sum(p['y'] for p in window_points) / len(window_points)
                
                # Arredondar para tile mais próximo
                smoothed_point = points[i].copy()
                smoothed_point['x'] = round(avg_x)
                smoothed_point['y'] = round(avg_y)
                smoothed.append(smoothed_point)
            else:
                # Manter ponto original se há salto
                smoothed.append(points[i])
        
        # Manter últimos pontos
        for i in range(len(points) - window_size // 2, len(points)):
            smoothed.append(points[i])
        
        return smoothed