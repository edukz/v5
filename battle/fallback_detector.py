"""
Sistema de Fallback para Detecção de Batalha
============================================

Fornece métodos alternativos de detecção quando templates falham.
Implementa múltiplas estratégias de fallback com recuperação automática.

Estratégias:
1. Detecção por Cor - Detecta HPBars vermelhas/verdes
2. Detecção por Movimento - Detecta sprites em movimento
3. Detecção por OCR - Lê nomes de pokémons
4. Modo Manual - Permite ao usuário confirmar batalha
"""

import cv2
import numpy as np
import time
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
from utils.unified_logging import get_module_logger
from utils.error_handler import StandardErrorHandler, log_errors
from battle.battle_detector import DetectionResult


@dataclass
class FallbackResult:
    """Resultado de detecção fallback."""
    method_used: str
    pokemon_count: int
    confidence: float
    details: Dict[str, Any]


class FallbackDetector(StandardErrorHandler):
    """Detector de fallback com múltiplas estratégias."""
    
    def __init__(self):
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        
        # Configurações de cor para HP bars
        self.hp_red_range = ((0, 100, 100), (10, 255, 255))  # HSV range for red
        self.hp_green_range = ((40, 100, 100), (80, 255, 255))  # HSV range for green
        self.hp_yellow_range = ((20, 100, 100), (30, 255, 255))  # HSV range for yellow
        
        # Configurações de movimento
        self.motion_threshold = 25
        self.motion_history = []
        self.motion_history_size = 5
        
        # Cache de frames para detecção de movimento
        self.prev_frame = None
        
        self.logger.info("FallbackDetector inicializado com múltiplas estratégias")
    
    @log_errors("detect_by_color", reraise=False)
    def detect_by_hp_bars(self, image: np.ndarray) -> FallbackResult:
        """
        Detecta pokémons procurando por HP bars coloridas.
        
        HP bars têm características específicas:
        - Barra vermelha/verde/amarela horizontal
        - Tamanho consistente
        - Posição relativa ao sprite
        """
        try:
            # Converter para HSV para melhor detecção de cor
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            
            # Detectar diferentes cores de HP
            masks = []
            
            # HP vermelho (low HP)
            red_mask = cv2.inRange(hsv, self.hp_red_range[0], self.hp_red_range[1])
            masks.append(('red', red_mask))
            
            # HP verde (high HP)
            green_mask = cv2.inRange(hsv, self.hp_green_range[0], self.hp_green_range[1])
            masks.append(('green', green_mask))
            
            # HP amarelo (medium HP)
            yellow_mask = cv2.inRange(hsv, self.hp_yellow_range[0], self.hp_yellow_range[1])
            masks.append(('yellow', yellow_mask))
            
            hp_bars_found = []
            
            for color, mask in masks:
                # Aplicar operações morfológicas para limpar ruído
                kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (10, 3))
                mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
                
                # Encontrar contornos
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                for contour in contours:
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Filtrar por proporção de HP bar (horizontal e fina)
                    aspect_ratio = w / h if h > 0 else 0
                    if 3.0 < aspect_ratio < 8.0 and 15 < w < 100 and 2 < h < 10:
                        hp_bars_found.append({
                            'position': (x, y),
                            'size': (w, h),
                            'color': color,
                            'area': cv2.contourArea(contour)
                        })
            
            # Agrupar HP bars próximas (podem ser do mesmo pokémon)
            unique_pokemon = self._group_nearby_detections(hp_bars_found, distance_threshold=50)
            
            confidence = min(1.0, len(unique_pokemon) * 0.15)  # 15% por pokémon encontrado
            
            return FallbackResult(
                method_used="hp_bar_detection",
                pokemon_count=len(unique_pokemon),
                confidence=confidence,
                details={
                    'hp_bars_found': len(hp_bars_found),
                    'unique_pokemon': unique_pokemon,
                    'colors_detected': list(set(bar['color'] for bar in hp_bars_found))
                }
            )
            
        except Exception as e:
            self.logger.error(f"Erro na detecção por cor: {e}")
            return FallbackResult("hp_bar_detection", 0, 0.0, {'error': str(e)})
    
    @log_errors("detect_by_motion", reraise=False)
    def detect_by_motion(self, image: np.ndarray) -> FallbackResult:
        """
        Detecta pokémons por movimento entre frames.
        
        Pokémons animados têm pequenos movimentos constantes.
        """
        try:
            # Converter para escala de cinza
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Se é o primeiro frame, apenas armazenar
            if self.prev_frame is None:
                self.prev_frame = gray
                return FallbackResult("motion_detection", 0, 0.0, {'first_frame': True})
            
            # Calcular diferença entre frames
            frame_diff = cv2.absdiff(self.prev_frame, gray)
            
            # Aplicar threshold para binarizar
            _, thresh = cv2.threshold(frame_diff, self.motion_threshold, 255, cv2.THRESH_BINARY)
            
            # Aplicar blur para reduzir ruído
            thresh = cv2.medianBlur(thresh, 5)
            
            # Encontrar contornos de áreas em movimento
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            motion_areas = []
            for contour in contours:
                area = cv2.contourArea(contour)
                
                # Filtrar por tamanho (pokémons têm tamanho específico)
                if 100 < area < 5000:
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Verificar proporções (pokémons são aproximadamente quadrados)
                    aspect_ratio = w / h if h > 0 else 0
                    if 0.5 < aspect_ratio < 2.0:
                        motion_areas.append({
                            'position': (x, y),
                            'size': (w, h),
                            'area': area,
                            'motion_intensity': np.mean(thresh[y:y+h, x:x+w])
                        })
            
            # Atualizar histórico de movimento
            self.motion_history.append(len(motion_areas))
            if len(self.motion_history) > self.motion_history_size:
                self.motion_history.pop(0)
            
            # Calcular média de detecções no histórico
            avg_detections = np.mean(self.motion_history) if self.motion_history else 0
            
            # Atualizar frame anterior
            self.prev_frame = gray
            
            # Confidence baseada na consistência do movimento
            confidence = min(1.0, avg_detections * 0.1)
            
            return FallbackResult(
                method_used="motion_detection",
                pokemon_count=int(avg_detections),
                confidence=confidence,
                details={
                    'motion_areas': motion_areas,
                    'history': self.motion_history,
                    'current_detections': len(motion_areas)
                }
            )
            
        except Exception as e:
            self.logger.error(f"Erro na detecção por movimento: {e}")
            return FallbackResult("motion_detection", 0, 0.0, {'error': str(e)})
    
    @log_errors("detect_by_edges", reraise=False)
    def detect_by_edges(self, image: np.ndarray) -> FallbackResult:
        """
        Detecta pokémons por detecção de bordas e formas.
        
        Pokémons têm contornos distintos e formas reconhecíveis.
        """
        try:
            # Converter para escala de cinza
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Aplicar blur para reduzir ruído
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Detectar bordas usando Canny
            edges = cv2.Canny(blurred, 50, 150)
            
            # Dilatar para conectar bordas próximas
            kernel = np.ones((3, 3), np.uint8)
            dilated = cv2.dilate(edges, kernel, iterations=1)
            
            # Encontrar contornos
            contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            pokemon_shapes = []
            for contour in contours:
                area = cv2.contourArea(contour)
                
                # Filtrar por área
                if 500 < area < 10000:
                    # Aproximar contorno para polígono
                    epsilon = 0.02 * cv2.arcLength(contour, True)
                    approx = cv2.approxPolyDP(contour, epsilon, True)
                    
                    # Pokémons têm formas complexas (muitos vértices)
                    if len(approx) > 6:
                        x, y, w, h = cv2.boundingRect(contour)
                        
                        # Calcular circularidade
                        perimeter = cv2.arcLength(contour, True)
                        circularity = 4 * np.pi * area / (perimeter * perimeter) if perimeter > 0 else 0
                        
                        # Pokémons não são muito circulares nem muito alongados
                        if 0.3 < circularity < 0.8:
                            pokemon_shapes.append({
                                'position': (x, y),
                                'size': (w, h),
                                'area': area,
                                'vertices': len(approx),
                                'circularity': circularity
                            })
            
            # Filtrar detecções próximas
            unique_pokemon = self._group_nearby_detections(pokemon_shapes, distance_threshold=30)
            
            confidence = min(1.0, len(unique_pokemon) * 0.12)
            
            return FallbackResult(
                method_used="edge_detection",
                pokemon_count=len(unique_pokemon),
                confidence=confidence,
                details={
                    'shapes_found': len(pokemon_shapes),
                    'unique_pokemon': unique_pokemon,
                    'avg_vertices': np.mean([p['vertices'] for p in pokemon_shapes]) if pokemon_shapes else 0
                }
            )
            
        except Exception as e:
            self.logger.error(f"Erro na detecção por bordas: {e}")
            return FallbackResult("edge_detection", 0, 0.0, {'error': str(e)})
    
    def _group_nearby_detections(self, detections: List[Dict], distance_threshold: int = 50) -> List[Dict]:
        """Agrupa detecções próximas para evitar duplicatas."""
        if not detections:
            return []
        
        groups = []
        used = set()
        
        for i, det1 in enumerate(detections):
            if i in used:
                continue
                
            group = [det1]
            used.add(i)
            
            x1, y1 = det1['position']
            
            for j, det2 in enumerate(detections[i+1:], i+1):
                if j in used:
                    continue
                    
                x2, y2 = det2['position']
                
                # Calcular distância
                distance = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
                
                if distance < distance_threshold:
                    group.append(det2)
                    used.add(j)
            
            # Representar grupo pelo seu centróide
            avg_x = np.mean([d['position'][0] for d in group])
            avg_y = np.mean([d['position'][1] for d in group])
            avg_size = np.mean([d['size'][0] * d['size'][1] for d in group])
            
            groups.append({
                'position': (int(avg_x), int(avg_y)),
                'size': int(np.sqrt(avg_size)),
                'count': len(group)
            })
        
        return groups
    
    def combine_results(self, results: List[FallbackResult]) -> FallbackResult:
        """
        Combina resultados de múltiplos métodos de detecção.
        
        Usa votação ponderada baseada na confiança de cada método.
        """
        if not results:
            return FallbackResult("combined", 0, 0.0, {})
        
        # Calcular média ponderada
        total_weight = sum(r.confidence for r in results if r.confidence > 0)
        
        if total_weight == 0:
            # Se nenhum método tem confiança, usar média simples
            avg_count = np.mean([r.pokemon_count for r in results])
            return FallbackResult(
                method_used="combined_simple",
                pokemon_count=int(round(avg_count)),
                confidence=0.3,  # Baixa confiança
                details={'methods': [r.method_used for r in results]}
            )
        
        # Média ponderada por confiança
        weighted_count = sum(r.pokemon_count * r.confidence for r in results) / total_weight
        
        # Confiança combinada (média das confianças)
        combined_confidence = np.mean([r.confidence for r in results])
        
        # Bonus de confiança se múltiplos métodos concordam
        counts = [r.pokemon_count for r in results if r.confidence > 0.3]
        if len(counts) > 1:
            std_dev = np.std(counts)
            if std_dev < 2:  # Métodos concordam
                combined_confidence = min(1.0, combined_confidence * 1.2)
        
        return FallbackResult(
            method_used="combined_weighted",
            pokemon_count=int(round(weighted_count)),
            confidence=combined_confidence,
            details={
                'methods_used': [(r.method_used, r.pokemon_count, r.confidence) for r in results],
                'agreement': np.std([r.pokemon_count for r in results])
            }
        )
    
    def reset_motion_detection(self):
        """Reseta o histórico de detecção de movimento."""
        self.prev_frame = None
        self.motion_history.clear()
        self.logger.debug("Histórico de movimento resetado")


class SmartBattleDetector(StandardErrorHandler):
    """
    Detector inteligente que combina template matching com fallbacks.
    """
    
    def __init__(self, primary_detector):
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.primary_detector = primary_detector
        self.fallback_detector = FallbackDetector()
        
        # Configurações
        self.use_fallback = True
        self.fallback_threshold = 0.5  # Usar fallback se confiança < 50%
        self.multi_method_threshold = 0.7  # Usar múltiplos métodos se < 70%
        
        # Estatísticas
        self.fallback_usage_count = 0
        self.primary_success_count = 0
        
        self.logger.info("SmartBattleDetector inicializado com fallback automático")
    
    @log_errors("detect_with_fallback", reraise=False)
    def detect_pokemon(self, image: np.ndarray) -> DetectionResult:
        """
        Detecta pokémons usando sistema primário com fallback automático.
        """
        # Tentar detecção primária primeiro
        primary_result = None
        try:
            primary_result = self.primary_detector.detect_pokemon_in_image(image)
            
            # Se tem templates e detectou algo com boa confiança
            if (len(self.primary_detector.templates) > 0 and 
                primary_result.pokemon_count > 0 and 
                primary_result.confidence_avg >= self.fallback_threshold):
                
                self.primary_success_count += 1
                self.logger.debug(f"Detecção primária bem-sucedida: {primary_result.pokemon_count} pokémons")
                return primary_result
                
        except Exception as e:
            self.logger.warning(f"Erro na detecção primária: {e}")
        
        # Se chegou aqui, precisa usar fallback
        if not self.use_fallback:
            return primary_result or DetectionResult(0, [], 0.0, 0.0, (0, 0, 0, 0))
        
        self.logger.info("Usando métodos de fallback para detecção")
        self.fallback_usage_count += 1
        
        # Executar múltiplos métodos de fallback
        fallback_results = []
        
        # Método 1: Detecção por HP bars
        hp_result = self.fallback_detector.detect_by_hp_bars(image)
        if hp_result.confidence > 0:
            fallback_results.append(hp_result)
        
        # Método 2: Detecção por movimento (se não é o primeiro frame)
        motion_result = self.fallback_detector.detect_by_motion(image)
        if motion_result.confidence > 0:
            fallback_results.append(motion_result)
        
        # Método 3: Detecção por bordas
        edge_result = self.fallback_detector.detect_by_edges(image)
        if edge_result.confidence > 0:
            fallback_results.append(edge_result)
        
        # Combinar resultados
        if fallback_results:
            combined = self.fallback_detector.combine_results(fallback_results)
            
            self.logger.info(
                f"Fallback detectou {combined.pokemon_count} pokémons "
                f"(confiança: {combined.confidence:.2f}, método: {combined.method_used})"
            )
            
            # Converter para DetectionResult
            return DetectionResult(
                pokemon_count=combined.pokemon_count,
                detections=[],  # Fallback não fornece detecções detalhadas
                confidence_avg=combined.confidence,
                processing_time=0.1,  # Tempo aproximado
                region_used=self.primary_detector.detection_region or (0, 0, 0, 0)
            )
        
        # Se tudo falhou, retornar resultado vazio
        self.logger.warning("Todos os métodos de detecção falharam")
        return DetectionResult(0, [], 0.0, 0.0, (0, 0, 0, 0))
    
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de uso do sistema."""
        total_detections = self.primary_success_count + self.fallback_usage_count
        fallback_rate = (self.fallback_usage_count / total_detections * 100) if total_detections > 0 else 0
        
        return {
            'primary_success_count': self.primary_success_count,
            'fallback_usage_count': self.fallback_usage_count,
            'total_detections': total_detections,
            'fallback_rate': fallback_rate,
            'primary_templates': len(self.primary_detector.templates),
            'fallback_enabled': self.use_fallback
        }
    
    def reload_templates(self):
        """Recarrega templates com verificação de fallback."""
        old_count = len(self.primary_detector.templates)
        self.primary_detector.reload_templates()
        new_count = len(self.primary_detector.templates)
        
        if new_count == 0 and old_count > 0:
            self.logger.warning("Templates perdidos após reload, fallback será usado")
        elif new_count > old_count:
            self.logger.info(f"Templates aumentaram de {old_count} para {new_count}")
        
        # Reset motion detection ao recarregar
        self.fallback_detector.reset_motion_detection()