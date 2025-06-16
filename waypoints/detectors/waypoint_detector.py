"""
Detector automático de waypoints de batalha.
Identifica locais de interesse para criação automática de waypoints.
"""

import cv2
import numpy as np
import time
from typing import List, Tuple, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

from ..core.waypoint_manager import WaypointType, WaypointPriority
from utils.unified_logging import get_logger


class DetectionMethod(Enum):
    """Métodos de detecção disponíveis."""
    TEMPLATE_MATCHING = "template"
    EDGE_DETECTION = "edge"
    COLOR_ANALYSIS = "color"
    HYBRID = "hybrid"


@dataclass
class DetectionCandidate:
    """Candidato a waypoint detectado."""
    x: int
    y: int
    confidence: float
    detection_method: DetectionMethod
    waypoint_type: WaypointType
    suggested_name: str
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'x': self.x,
            'y': self.y,
            'confidence': self.confidence,
            'detection_method': self.detection_method.value,
            'waypoint_type': self.waypoint_type.value,
            'suggested_name': self.suggested_name,
            'metadata': self.metadata
        }


class WaypointDetector:
    """
    Detector automático de waypoints de batalha.
    Analisa tela para identificar locais estratégicos.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        self.logger = get_logger('WaypointDetector')
        
        # Configurações
        self.config = config or {}
        self.detection_method = DetectionMethod(
            self.config.get('method', 'hybrid')
        )
        self.confidence_threshold = self.config.get('confidence_threshold', 0.7)
        self.min_distance_between_points = self.config.get('min_distance', 50)
        
        # Templates para detecção
        self.templates = {}
        
        # Inicializar cache unificado
        self._init_unified_cache()
        
        # Histórico de detecções
        self.detection_history: List[DetectionCandidate] = []
        self.max_history = 1000
        
        # Estatísticas
        self.total_detections = 0
        self.successful_detections = 0
        
        # Carregar templates
        self._load_detection_templates()
        
        self.logger.info("WaypointDetector inicializado")
    
    def _init_unified_cache(self) -> None:
        """Inicializa sistema de cache unificado."""
        try:
            from cache import get_cache_manager
            self.unified_cache = get_cache_manager()
            self.use_unified_cache = True
            self.logger.debug("Unified cache initialized for waypoint detection")
        except ImportError:
            self.unified_cache = None
            self.use_unified_cache = False
            self.logger.warning("Unified cache not available for waypoint detection")
        except Exception as e:
            self.unified_cache = None
            self.use_unified_cache = False
            self.logger.warning(f"Failed to initialize unified cache: {e}")
    
    def detect_waypoints(self, screen_image: np.ndarray, 
                        method: Optional[DetectionMethod] = None) -> List[DetectionCandidate]:
        """
        Detecta waypoints potenciais em uma imagem.
        
        Args:
            screen_image: Imagem da tela capturada
            method: Método de detecção específico (opcional)
        
        Returns:
            Lista de candidatos a waypoint detectados
        """
        try:
            detection_method = method or self.detection_method
            candidates = []
            
            self.logger.debug(f"Iniciando detecção com método: {detection_method.value}")
            
            if detection_method == DetectionMethod.TEMPLATE_MATCHING:
                candidates = self._detect_by_template_matching(screen_image)
            elif detection_method == DetectionMethod.EDGE_DETECTION:
                candidates = self._detect_by_edge_analysis(screen_image)
            elif detection_method == DetectionMethod.COLOR_ANALYSIS:
                candidates = self._detect_by_color_analysis(screen_image)
            elif detection_method == DetectionMethod.HYBRID:
                candidates = self._detect_hybrid(screen_image)
            
            # Filtrar candidatos por confiança
            filtered_candidates = [
                c for c in candidates 
                if c.confidence >= self.confidence_threshold
            ]
            
            # Remover candidatos muito próximos
            final_candidates = self._remove_nearby_duplicates(filtered_candidates)
            
            # Registrar no histórico
            for candidate in final_candidates:
                self.detection_history.append(candidate)
                if len(self.detection_history) > self.max_history:
                    self.detection_history.pop(0)
            
            self.total_detections += len(final_candidates)
            
            self.logger.info(f"Detectados {len(final_candidates)} waypoints candidatos")
            return final_candidates
            
        except Exception as e:
            self.logger.error(f"Erro na detecção de waypoints: {e}")
            return []
    
    def _detect_by_template_matching(self, image: np.ndarray) -> List[DetectionCandidate]:
        """Detecção usando template matching."""
        candidates = []
        
        try:
            # Converter para grayscale se necessário
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Buscar por cada template carregado
            for template_name, template_data in self.templates.items():
                template = template_data['image']
                waypoint_type = template_data['type']
                
                # Executar template matching
                result = cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED)
                
                # Encontrar localizações acima do threshold
                locations = np.where(result >= self.confidence_threshold)
                
                for pt in zip(*locations[::-1]):  # OpenCV usa (x,y)
                    x, y = pt
                    confidence = result[y, x] if y < result.shape[0] and x < result.shape[1] else 0.0
                    
                    # Ajustar coordenadas para centro do template
                    center_x = x + template.shape[1] // 2
                    center_y = y + template.shape[0] // 2
                    
                    candidate = DetectionCandidate(
                        x=center_x,
                        y=center_y,
                        confidence=float(confidence),
                        detection_method=DetectionMethod.TEMPLATE_MATCHING,
                        waypoint_type=waypoint_type,
                        suggested_name=f"{template_name}_{int(time.time())}",
                        metadata={
                            'template_name': template_name,
                            'template_size': template.shape,
                            'match_location': (x, y)
                        }
                    )
                    candidates.append(candidate)
            
        except Exception as e:
            self.logger.error(f"Erro no template matching: {e}")
        
        return candidates
    
    def _detect_by_edge_analysis(self, image: np.ndarray) -> List[DetectionCandidate]:
        """Detecção baseada em análise de bordas."""
        candidates = []
        
        try:
            # Converter para grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Aplicar filtro Gaussian para reduzir ruído
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Detectar bordas usando Canny
            edges = cv2.Canny(blurred, 50, 150)
            
            # Encontrar contornos
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                # Filtrar contornos por área
                area = cv2.contourArea(contour)
                if area < 100 or area > 10000:  # Filtrar contornos muito pequenos/grandes
                    continue
                
                # Calcular centro do contorno
                moments = cv2.moments(contour)
                if moments["m00"] != 0:
                    center_x = int(moments["m10"] / moments["m00"])
                    center_y = int(moments["m01"] / moments["m00"])
                else:
                    continue
                
                # Calcular métricas do contorno
                perimeter = cv2.arcLength(contour, True)
                circularity = 4 * np.pi * area / (perimeter * perimeter)
                
                # Determinar tipo e confiança baseado em características
                confidence = min(0.9, circularity * 0.5 + (area / 5000) * 0.5)
                waypoint_type = self._classify_by_shape(area, circularity)
                
                if confidence >= 0.3:  # Threshold mais baixo para edge detection
                    candidate = DetectionCandidate(
                        x=center_x,
                        y=center_y,
                        confidence=confidence,
                        detection_method=DetectionMethod.EDGE_DETECTION,
                        waypoint_type=waypoint_type,
                        suggested_name=f"edge_{waypoint_type.value}_{int(time.time())}",
                        metadata={
                            'area': float(area),
                            'perimeter': float(perimeter),
                            'circularity': float(circularity),
                            'contour_points': len(contour)
                        }
                    )
                    candidates.append(candidate)
            
        except Exception as e:
            self.logger.error(f"Erro na análise de bordas: {e}")
        
        return candidates
    
    def _detect_by_color_analysis(self, image: np.ndarray) -> List[DetectionCandidate]:
        """Detecção baseada em análise de cores."""
        candidates = []
        
        try:
            # Converter para HSV para melhor análise de cores
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            
            # Definir ranges de cores para diferentes tipos de waypoint
            color_ranges = {
                WaypointType.BATTLE: {
                    'lower': np.array([0, 100, 100]),    # Vermelho para batalha
                    'upper': np.array([10, 255, 255])
                },
                WaypointType.BOSS: {
                    'lower': np.array([120, 100, 100]),  # Azul para boss
                    'upper': np.array([130, 255, 255])
                },
                WaypointType.HEAL: {
                    'lower': np.array([60, 100, 100]),   # Verde para cura
                    'upper': np.array([70, 255, 255])
                },
                WaypointType.FARMING: {
                    'lower': np.array([20, 100, 100]),   # Amarelo para farming
                    'upper': np.array([30, 255, 255])
                }
            }
            
            for waypoint_type, color_range in color_ranges.items():
                # Criar máscara para a cor
                mask = cv2.inRange(hsv, color_range['lower'], color_range['upper'])
                
                # Aplicar operações morfológicas para limpar a máscara
                kernel = np.ones((5, 5), np.uint8)
                mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
                mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
                
                # Encontrar contornos na máscara
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                for contour in contours:
                    area = cv2.contourArea(contour)
                    if area < 50:  # Filtrar áreas muito pequenas
                        continue
                    
                    # Calcular centro
                    moments = cv2.moments(contour)
                    if moments["m00"] != 0:
                        center_x = int(moments["m10"] / moments["m00"])
                        center_y = int(moments["m01"] / moments["m00"])
                    else:
                        continue
                    
                    # Calcular confiança baseada na área e solidez da cor
                    confidence = min(0.8, (area / 1000) * 0.6 + 0.2)
                    
                    candidate = DetectionCandidate(
                        x=center_x,
                        y=center_y,
                        confidence=confidence,
                        detection_method=DetectionMethod.COLOR_ANALYSIS,
                        waypoint_type=waypoint_type,
                        suggested_name=f"color_{waypoint_type.value}_{int(time.time())}",
                        metadata={
                            'area': float(area),
                            'color_range': {
                                'lower': color_range['lower'].tolist(),
                                'upper': color_range['upper'].tolist()
                            }
                        }
                    )
                    candidates.append(candidate)
            
        except Exception as e:
            self.logger.error(f"Erro na análise de cores: {e}")
        
        return candidates
    
    def _detect_hybrid(self, image: np.ndarray) -> List[DetectionCandidate]:
        """Detecção híbrida combinando múltiplos métodos."""
        all_candidates = []
        
        # Executar todos os métodos
        template_candidates = self._detect_by_template_matching(image)
        edge_candidates = self._detect_by_edge_analysis(image)
        color_candidates = self._detect_by_color_analysis(image)
        
        # Combinar candidatos
        all_candidates.extend(template_candidates)
        all_candidates.extend(edge_candidates)
        all_candidates.extend(color_candidates)
        
        # Agrupar candidatos próximos e calcular confiança combinada
        grouped_candidates = self._group_nearby_candidates(all_candidates)
        
        return grouped_candidates
    
    def _group_nearby_candidates(self, candidates: List[DetectionCandidate]) -> List[DetectionCandidate]:
        """Agrupa candidatos próximos e combina suas confianças."""
        if not candidates:
            return []
        
        grouped = []
        used_indices = set()
        
        for i, candidate in enumerate(candidates):
            if i in used_indices:
                continue
            
            # Encontrar candidatos próximos
            nearby_candidates = [candidate]
            used_indices.add(i)
            
            for j, other_candidate in enumerate(candidates[i+1:], i+1):
                if j in used_indices:
                    continue
                
                distance = np.sqrt(
                    (candidate.x - other_candidate.x) ** 2 + 
                    (candidate.y - other_candidate.y) ** 2
                )
                
                if distance <= self.min_distance_between_points:
                    nearby_candidates.append(other_candidate)
                    used_indices.add(j)
            
            # Combinar candidatos próximos
            if len(nearby_candidates) == 1:
                grouped.append(candidate)
            else:
                combined_candidate = self._combine_candidates(nearby_candidates)
                grouped.append(combined_candidate)
        
        return grouped
    
    def _combine_candidates(self, candidates: List[DetectionCandidate]) -> DetectionCandidate:
        """Combina múltiplos candidatos em um único."""
        if len(candidates) == 1:
            return candidates[0]
        
        # Calcular posição média ponderada por confiança
        total_weight = sum(c.confidence for c in candidates)
        weighted_x = sum(c.x * c.confidence for c in candidates) / total_weight
        weighted_y = sum(c.y * c.confidence for c in candidates) / total_weight
        
        # Calcular confiança combinada
        combined_confidence = min(0.95, sum(c.confidence for c in candidates) / len(candidates) * 1.2)
        
        # Determinar tipo mais comum
        type_counts = {}
        for c in candidates:
            type_counts[c.waypoint_type] = type_counts.get(c.waypoint_type, 0) + 1
        most_common_type = max(type_counts.keys(), key=lambda k: type_counts[k])
        
        # Combinar métodos de detecção
        methods = list(set(c.detection_method for c in candidates))
        detection_method = DetectionMethod.HYBRID if len(methods) > 1 else methods[0]
        
        # Combinar metadados
        combined_metadata = {
            'combined_from': len(candidates),
            'source_methods': [m.value for m in methods],
            'source_confidences': [c.confidence for c in candidates]
        }
        
        return DetectionCandidate(
            x=int(weighted_x),
            y=int(weighted_y),
            confidence=combined_confidence,
            detection_method=detection_method,
            waypoint_type=most_common_type,
            suggested_name=f"combined_{most_common_type.value}_{int(time.time())}",
            metadata=combined_metadata
        )
    
    def _remove_nearby_duplicates(self, candidates: List[DetectionCandidate]) -> List[DetectionCandidate]:
        """Remove candidatos duplicados que estão muito próximos."""
        if not candidates:
            return []
        
        # Ordenar por confiança (maior primeiro)
        sorted_candidates = sorted(candidates, key=lambda c: c.confidence, reverse=True)
        
        filtered = []
        for candidate in sorted_candidates:
            is_duplicate = False
            
            for existing in filtered:
                distance = np.sqrt(
                    (candidate.x - existing.x) ** 2 + 
                    (candidate.y - existing.y) ** 2
                )
                
                if distance < self.min_distance_between_points:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                filtered.append(candidate)
        
        return filtered
    
    def _classify_by_shape(self, area: float, circularity: float) -> WaypointType:
        """Classifica tipo de waypoint baseado em características da forma."""
        # Lógica simples de classificação baseada em área e circularidade
        if area > 5000:
            return WaypointType.BOSS  # Áreas grandes = boss
        elif circularity > 0.7:
            return WaypointType.HEAL  # Formas circulares = heal
        elif area < 500:
            return WaypointType.CHECKPOINT  # Áreas pequenas = checkpoint
        else:
            return WaypointType.BATTLE  # Padrão = battle
    
    def _load_detection_templates(self):
        """Carrega templates para detecção."""
        try:
            # Por enquanto, criar templates sintéticos
            # Em implementação real, carregaria de arquivos
            
            # Template de batalha (círculo vermelho)
            battle_template = np.zeros((20, 20), dtype=np.uint8)
            cv2.circle(battle_template, (10, 10), 8, 255, -1)
            
            self.templates['battle_marker'] = {
                'image': battle_template,
                'type': WaypointType.BATTLE
            }
            
            # Template de boss (quadrado azul)
            boss_template = np.ones((30, 30), dtype=np.uint8) * 255
            
            self.templates['boss_marker'] = {
                'image': boss_template,
                'type': WaypointType.BOSS
            }
            
            self.logger.info(f"Carregados {len(self.templates)} templates de detecção")
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar templates: {e}")
    
    def add_template(self, name: str, template_image: np.ndarray, 
                    waypoint_type: WaypointType):
        """
        Adiciona novo template para detecção.
        
        Args:
            name: Nome do template
            template_image: Imagem do template
            waypoint_type: Tipo de waypoint associado
        """
        try:
            # Converter para grayscale se necessário
            if len(template_image.shape) == 3:
                template_image = cv2.cvtColor(template_image, cv2.COLOR_BGR2GRAY)
            
            self.templates[name] = {
                'image': template_image,
                'type': waypoint_type
            }
            
            self.logger.info(f"Template adicionado: {name}")
            
        except Exception as e:
            self.logger.error(f"Erro ao adicionar template: {e}")
    
    def get_detection_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas de detecção."""
        return {
            'total_detections': self.total_detections,
            'successful_detections': self.successful_detections,
            'success_rate': self.successful_detections / max(1, self.total_detections),
            'templates_loaded': len(self.templates),
            'history_size': len(self.detection_history),
            'detection_method': self.detection_method.value,
            'confidence_threshold': self.confidence_threshold
        }
    
    def clear_history(self):
        """Limpa histórico de detecções."""
        self.detection_history.clear()
        self.logger.info("Histórico de detecções limpo")
    
    def set_confidence_threshold(self, threshold: float):
        """Define novo threshold de confiança."""
        if 0.0 <= threshold <= 1.0:
            self.confidence_threshold = threshold
            self.logger.info(f"Threshold de confiança atualizado: {threshold}")
        else:
            self.logger.warning("Threshold deve estar entre 0.0 e 1.0")