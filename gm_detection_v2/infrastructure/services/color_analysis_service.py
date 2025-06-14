"""
Color Analysis Service
======================

Serviço para análise de cores em imagens, especialmente nomes coloridos de GMs.
"""

import logging
from typing import List, Tuple, Dict, Any, Optional
import numpy as np

from gm_detection_v2.core.interfaces.services import IColorAnalysisService


class BasicColorAnalysisService(IColorAnalysisService):
    """Implementação básica do serviço de análise de cores."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.BasicColorAnalysisService")
        self._opencv_available = None
        self._check_opencv()
        
        # Cores conhecidas de GMs (HSV)
        self.gm_colors = {
            "red": [(0, 120, 70), (10, 255, 255)],      # Vermelho
            "orange": [(10, 120, 70), (25, 255, 255)],  # Laranja  
            "yellow": [(25, 120, 70), (35, 255, 255)],  # Amarelo
            "green": [(35, 120, 70), (85, 255, 255)],   # Verde
            "cyan": [(85, 120, 70), (95, 255, 255)],    # Ciano
            "blue": [(95, 120, 70), (125, 255, 255)],   # Azul
            "purple": [(125, 120, 70), (155, 255, 255)], # Roxo
            "pink": [(155, 120, 70), (175, 255, 255)],  # Rosa
            "gold": [(20, 200, 200), (30, 255, 255)],   # Dourado (GM especial)
        }
    
    def _check_opencv(self):
        """Verifica se OpenCV está disponível."""
        try:
            import cv2
            self._opencv_available = True
            self.logger.info("OpenCV disponível para análise de cores")
        except ImportError:
            self.logger.warning("OpenCV não instalado - instale com: pip install opencv-python")
            self._opencv_available = False
    
    async def analyze_dominant_colors(self, image: np.ndarray, k: int = 5) -> List[Tuple[Tuple[int, int, int], float]]:
        """Analisa cores dominantes na imagem."""
        if not self._opencv_available:
            return []
        
        try:
            import cv2
            
            # Redimensionar para acelerar processamento
            height, width = image.shape[:2]
            if width > 200:
                scale = 200 / width
                new_width = int(width * scale)
                new_height = int(height * scale)
                image = cv2.resize(image, (new_width, new_height))
            
            # Converter para RGB
            if len(image.shape) == 3:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            
            # Reshape para clustering
            data = image_rgb.reshape((-1, 3))
            data = np.float32(data)
            
            # K-means clustering
            criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
            _, labels, centers = cv2.kmeans(data, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
            
            # Calcular percentuais
            unique, counts = np.unique(labels, return_counts=True)
            total_pixels = len(labels)
            
            colors_with_percentage = []
            for i, center in enumerate(centers):
                if i in unique:
                    percentage = counts[np.where(unique == i)[0][0]] / total_pixels
                    color = tuple(map(int, center))
                    colors_with_percentage.append((color, percentage))
            
            # Ordenar por percentual
            colors_with_percentage.sort(key=lambda x: x[1], reverse=True)
            
            return colors_with_percentage
            
        except Exception as e:
            self.logger.error(f"Erro na análise de cores dominantes: {e}")
            return []
    
    async def detect_gm_colors(self, image: np.ndarray) -> Dict[str, float]:
        """Detecta cores típicas de GM na imagem."""
        if not self._opencv_available:
            return {}
        
        try:
            import cv2
            
            # Converter para HSV
            if len(image.shape) == 3:
                hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            else:
                gray_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
                hsv = cv2.cvtColor(gray_rgb, cv2.COLOR_RGB2HSV)
            
            total_pixels = hsv.shape[0] * hsv.shape[1]
            color_percentages = {}
            
            # Verificar cada cor de GM
            for color_name, (lower, upper) in self.gm_colors.items():
                # Criar máscara para a cor
                lower_bound = np.array(lower)
                upper_bound = np.array(upper)
                mask = cv2.inRange(hsv, lower_bound, upper_bound)
                
                # Calcular percentual
                color_pixels = cv2.countNonZero(mask)
                percentage = color_pixels / total_pixels
                
                if percentage > 0.01:  # Apenas cores com pelo menos 1%
                    color_percentages[color_name] = percentage
            
            return color_percentages
            
        except Exception as e:
            self.logger.error(f"Erro na detecção de cores GM: {e}")
            return {}
    
    async def find_colored_text_regions(self, image: np.ndarray, target_colors: List[str] = None) -> List[Dict[str, Any]]:
        """Encontra regiões de texto colorido."""
        if not self._opencv_available:
            return []
        
        try:
            import cv2
            
            if target_colors is None:
                target_colors = ["gold", "red", "orange", "purple"]
            
            regions = []
            
            # Converter para HSV
            if len(image.shape) == 3:
                hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            else:
                gray_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
                hsv = cv2.cvtColor(gray_rgb, cv2.COLOR_RGB2HSV)
            
            for color_name in target_colors:
                if color_name not in self.gm_colors:
                    continue
                
                lower, upper = self.gm_colors[color_name]
                lower_bound = np.array(lower)
                upper_bound = np.array(upper)
                
                # Criar máscara
                mask = cv2.inRange(hsv, lower_bound, upper_bound)
                
                # Encontrar contornos
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                for contour in contours:
                    area = cv2.contourArea(contour)
                    if area > 50:  # Filtrar áreas muito pequenas
                        x, y, w, h = cv2.boundingRect(contour)
                        
                        # Verificar se parece texto (aspect ratio)
                        aspect_ratio = w / h
                        if 0.1 < aspect_ratio < 10:  # Texto geralmente tem aspect ratio razoável
                            regions.append({
                                "color": color_name,
                                "bounds": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},
                                "area": float(area),
                                "confidence": min(area / 1000, 1.0)  # Confidence baseada no tamanho
                            })
            
            # Ordenar por confiança
            regions.sort(key=lambda r: r["confidence"], reverse=True)
            return regions
            
        except Exception as e:
            self.logger.error(f"Erro ao encontrar regiões de texto colorido: {e}")
            return []
    
    async def is_gm_name_color(self, color_rgb: Tuple[int, int, int], threshold: float = 0.3) -> bool:
        """Verifica se uma cor RGB é típica de nome de GM."""
        if not self._opencv_available:
            return False
        
        try:
            import cv2
            
            # Converter RGB para HSV
            rgb_array = np.uint8([[color_rgb]])
            hsv_array = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2HSV)
            h, s, v = hsv_array[0][0]
            
            # Verificar contra cores conhecidas de GM
            for color_name, (lower, upper) in self.gm_colors.items():
                if (lower[0] <= h <= upper[0] and 
                    lower[1] <= s <= upper[1] and 
                    lower[2] <= v <= upper[2]):
                    
                    # Cores especiais (dourado, etc.) têm threshold mais baixo
                    if color_name in ["gold", "red", "purple"]:
                        return s > 100 and v > 150  # Cores saturadas e brilhantes
                    else:
                        return s > 80 and v > 100   # Outras cores GM
            
            return False
            
        except Exception as e:
            self.logger.error(f"Erro ao verificar cor de GM: {e}")
            return False
    
    async def extract_dominant_colors(self, image: np.ndarray, k: int = 5) -> List[Tuple[int, int, int]]:
        """Extrai cores dominantes da imagem."""
        colors_with_percentages = await self.analyze_dominant_colors(image, k)
        return [color for color, _ in colors_with_percentages]
    
    async def find_color_regions(self, image: np.ndarray, target_color: Tuple[int, int, int], tolerance: int = 20) -> List[Any]:
        """Encontra regiões com uma cor específica."""
        if not self._opencv_available:
            return []
        
        try:
            import cv2
            from gm_detection_v2.core.entities.detection_area import Bounds
            
            # Converter target_color para HSV
            rgb_array = np.uint8([[target_color]])
            hsv_target = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2HSV)[0][0]
            
            # Criar faixas com tolerância
            lower_bound = np.array([
                max(0, hsv_target[0] - tolerance),
                max(0, hsv_target[1] - tolerance),
                max(0, hsv_target[2] - tolerance)
            ])
            upper_bound = np.array([
                min(179, hsv_target[0] + tolerance),
                min(255, hsv_target[1] + tolerance),
                min(255, hsv_target[2] + tolerance)
            ])
            
            # Converter imagem para HSV
            if len(image.shape) == 3:
                hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            else:
                gray_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
                hsv = cv2.cvtColor(gray_rgb, cv2.COLOR_RGB2HSV)
            
            # Criar máscara
            mask = cv2.inRange(hsv, lower_bound, upper_bound)
            
            # Encontrar contornos
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            regions = []
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 10:  # Filtrar áreas muito pequenas
                    x, y, w, h = cv2.boundingRect(contour)
                    bounds = Bounds(x=int(x), y=int(y), width=int(w), height=int(h))
                    regions.append(bounds)
            
            return regions
            
        except Exception as e:
            self.logger.error(f"Erro ao encontrar regiões de cor: {e}")
            return []
    
    async def analyze_text_colors(self, image: np.ndarray) -> List[Tuple[str, Tuple[int, int, int], float]]:
        """Analisa cores de texto na imagem."""
        if not self._opencv_available:
            return []
        
        try:
            import cv2
            
            # Simular análise de texto colorido
            # Em uma implementação real, isso seria integrado com OCR
            text_regions = await self.find_colored_text_regions(image)
            
            results = []
            for region in text_regions:
                # Extrair texto da região (simulado)
                x, y, w, h = region["bounds"]["x"], region["bounds"]["y"], region["bounds"]["width"], region["bounds"]["height"]
                text_roi = image[y:y+h, x:x+w]
                
                # Simular texto baseado na cor
                color_name = region["color"]
                mock_text = f"[{color_name.upper()}] GM Text"
                
                # Converter cor do nome para RGB
                color_rgb = self._color_name_to_rgb(color_name)
                confidence = region["confidence"]
                
                results.append((mock_text, color_rgb, confidence))
            
            return results
            
        except Exception as e:
            self.logger.error(f"Erro na análise de cores de texto: {e}")
            return []
    
    def _color_name_to_rgb(self, color_name: str) -> Tuple[int, int, int]:
        """Converte nome de cor para RGB aproximado."""
        color_map = {
            "red": (255, 0, 0),
            "orange": (255, 165, 0),
            "yellow": (255, 255, 0),
            "green": (0, 255, 0),
            "cyan": (0, 255, 255),
            "blue": (0, 0, 255),
            "purple": (128, 0, 128),
            "pink": (255, 192, 203),
            "gold": (255, 215, 0)
        }
        return color_map.get(color_name, (128, 128, 128))
    
    def color_distance(self, color1: Tuple[int, int, int], color2: Tuple[int, int, int]) -> float:
        """Calcula distância entre duas cores usando distância euclidiana."""
        import math
        r1, g1, b1 = color1
        r2, g2, b2 = color2
        return math.sqrt((r2 - r1)**2 + (g2 - g1)**2 + (b2 - b1)**2)
    
    def is_similar_color(self, color1: Tuple[int, int, int], color2: Tuple[int, int, int], threshold: float = 30.0) -> bool:
        """Verifica se duas cores são similares baseado no threshold."""
        distance = self.color_distance(color1, color2)
        return distance <= threshold
    
    def is_available(self) -> bool:
        """Verifica se serviço está disponível."""
        return self._opencv_available or False