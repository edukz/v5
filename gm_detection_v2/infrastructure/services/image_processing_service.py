"""
Image Processing Service
========================

Serviço para processamento avançado de imagens.
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
import numpy as np

from gm_detection_v2.core.interfaces.services import IImageProcessingService


class BasicImageProcessingService(IImageProcessingService):
    """Implementação básica do serviço de processamento de imagens."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.BasicImageProcessingService")
        self._opencv_available = None
        self._check_opencv()
    
    def _check_opencv(self):
        """Verifica se OpenCV está disponível."""
        try:
            import cv2
            self._opencv_available = True
            self.logger.info("OpenCV disponível para processamento de imagens")
        except ImportError:
            self.logger.warning("OpenCV não instalado - instale com: pip install opencv-python")
            self._opencv_available = False
    
    async def enhance_image(self, image: np.ndarray, enhancement_type: str = "brightness") -> np.ndarray:
        """Aplica realce na imagem."""
        if not self._opencv_available:
            return image
        
        try:
            import cv2
            
            if enhancement_type == "brightness":
                # Aumentar brilho
                enhanced = cv2.convertScaleAbs(image, alpha=1.2, beta=30)
                
            elif enhancement_type == "contrast":
                # Aumentar contraste
                enhanced = cv2.convertScaleAbs(image, alpha=1.5, beta=0)
                
            elif enhancement_type == "sharpness":
                # Aumentar nitidez
                kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
                enhanced = cv2.filter2D(image, -1, kernel)
                
            elif enhancement_type == "denoise":
                # Reduzir ruído
                if len(image.shape) == 3:
                    enhanced = cv2.fastNlMeansDenoisingColored(image, None, 10, 10, 7, 21)
                else:
                    enhanced = cv2.fastNlMeansDenoising(image, None, 10, 7, 21)
                    
            elif enhancement_type == "histogram":
                # Equalização de histograma
                if len(image.shape) == 3:
                    # Para imagens coloridas, converter para YUV e equalizar apenas Y
                    yuv = cv2.cvtColor(image, cv2.COLOR_BGR2YUV)
                    yuv[:,:,0] = cv2.equalizeHist(yuv[:,:,0])
                    enhanced = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR)
                else:
                    enhanced = cv2.equalizeHist(image)
                    
            else:
                # Tipo não reconhecido, retornar original
                enhanced = image.copy()
            
            return enhanced
            
        except Exception as e:
            self.logger.error(f"Erro no realce de imagem: {e}")
            return image
    
    async def detect_edges(self, image: np.ndarray, method: str = "canny") -> np.ndarray:
        """Detecta bordas na imagem."""
        if not self._opencv_available:
            return np.zeros_like(image)
        
        try:
            import cv2
            
            # Converter para cinza se necessário
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            if method == "canny":
                # Aplicar Canny edge detection
                edges = cv2.Canny(gray, 50, 150, apertureSize=3)
                
            elif method == "sobel":
                # Sobel edge detection
                grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
                grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
                edges = np.sqrt(grad_x**2 + grad_y**2)
                edges = np.uint8(edges / edges.max() * 255)
                
            elif method == "laplacian":
                # Laplacian edge detection
                edges = cv2.Laplacian(gray, cv2.CV_64F)
                edges = np.uint8(np.absolute(edges))
                
            else:
                # Método não reconhecido, usar Canny como padrão
                edges = cv2.Canny(gray, 50, 150, apertureSize=3)
            
            return edges
            
        except Exception as e:
            self.logger.error(f"Erro na detecção de bordas: {e}")
            return np.zeros_like(image)
    
    async def detect_shapes(self, image: np.ndarray, shape_type: str = "circles") -> List[Dict[str, Any]]:
        """Detecta formas geométricas na imagem."""
        if not self._opencv_available:
            return []
        
        try:
            import cv2
            
            # Converter para cinza se necessário
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            shapes = []
            
            if shape_type == "circles":
                # Detectar círculos usando HoughCircles
                circles = cv2.HoughCircles(
                    gray, cv2.HOUGH_GRADIENT, dp=1, minDist=20,
                    param1=50, param2=30, minRadius=10, maxRadius=100
                )
                
                if circles is not None:
                    circles = np.round(circles[0, :]).astype("int")
                    for (x, y, r) in circles:
                        shapes.append({
                            "type": "circle",
                            "center": {"x": int(x), "y": int(y)},
                            "radius": int(r),
                            "area": float(np.pi * r * r)
                        })
            
            elif shape_type == "rectangles":
                # Detectar retângulos usando contornos
                edges = cv2.Canny(gray, 50, 150)
                contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                for contour in contours:
                    # Aproximar contorno para polígono
                    epsilon = 0.02 * cv2.arcLength(contour, True)
                    approx = cv2.approxPolyDP(contour, epsilon, True)
                    
                    # Se tem 4 vértices, é um retângulo
                    if len(approx) == 4:
                        x, y, w, h = cv2.boundingRect(approx)
                        shapes.append({
                            "type": "rectangle",
                            "bounds": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},
                            "area": float(w * h)
                        })
            
            elif shape_type == "lines":
                # Detectar linhas usando HoughLines
                edges = cv2.Canny(gray, 50, 150)
                lines = cv2.HoughLines(edges, rho=1, theta=np.pi/180, threshold=100)
                
                if lines is not None:
                    for rho, theta in lines[:, 0]:
                        a = np.cos(theta)
                        b = np.sin(theta)
                        x0 = a * rho
                        y0 = b * rho
                        
                        shapes.append({
                            "type": "line",
                            "rho": float(rho),
                            "theta": float(theta),
                            "start_point": {"x": float(x0), "y": float(y0)}
                        })
            
            return shapes
            
        except Exception as e:
            self.logger.error(f"Erro na detecção de formas: {e}")
            return []
    
    async def apply_filters(self, image: np.ndarray, filter_type: str = "blur") -> np.ndarray:
        """Aplica filtros na imagem."""
        if not self._opencv_available:
            return image
        
        try:
            import cv2
            
            if filter_type == "blur":
                # Filtro de blur gaussiano
                filtered = cv2.GaussianBlur(image, (15, 15), 0)
                
            elif filter_type == "median":
                # Filtro mediano (bom para remover ruído)
                filtered = cv2.medianBlur(image, 5)
                
            elif filter_type == "bilateral":
                # Filtro bilateral (preserva bordas)
                if len(image.shape) == 3:
                    filtered = cv2.bilateralFilter(image, 9, 75, 75)
                else:
                    filtered = cv2.bilateralFilter(image, 9, 75, 75)
                    
            elif filter_type == "morphological_open":
                # Abertura morfológica
                kernel = np.ones((5, 5), np.uint8)
                filtered = cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel)
                
            elif filter_type == "morphological_close":
                # Fechamento morfológico
                kernel = np.ones((5, 5), np.uint8)
                filtered = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)
                
            else:
                # Filtro não reconhecido, retornar original
                filtered = image.copy()
            
            return filtered
            
        except Exception as e:
            self.logger.error(f"Erro na aplicação de filtros: {e}")
            return image
    
    async def extract_features(self, image: np.ndarray, feature_type: str = "orb") -> List[Dict[str, Any]]:
        """Extrai características da imagem."""
        if not self._opencv_available:
            return []
        
        try:
            import cv2
            
            # Converter para cinza se necessário
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            features = []
            
            if feature_type == "orb":
                # ORB features
                orb = cv2.ORB_create(nfeatures=500)
                keypoints, descriptors = orb.detectAndCompute(gray, None)
                
                if keypoints:
                    for i, kp in enumerate(keypoints):
                        features.append({
                            "type": "orb",
                            "position": {"x": float(kp.pt[0]), "y": float(kp.pt[1])},
                            "angle": float(kp.angle),
                            "response": float(kp.response),
                            "octave": int(kp.octave),
                            "descriptor": descriptors[i].tolist() if descriptors is not None else None
                        })
            
            elif feature_type == "sift":
                # SIFT features (se disponível)
                try:
                    sift = cv2.SIFT_create(nfeatures=500)
                    keypoints, descriptors = sift.detectAndCompute(gray, None)
                    
                    if keypoints:
                        for i, kp in enumerate(keypoints):
                            features.append({
                                "type": "sift",
                                "position": {"x": float(kp.pt[0]), "y": float(kp.pt[1])},
                                "angle": float(kp.angle),
                                "response": float(kp.response),
                                "octave": int(kp.octave),
                                "descriptor": descriptors[i].tolist() if descriptors is not None else None
                            })
                except AttributeError:
                    self.logger.warning("SIFT não disponível nesta versão do OpenCV")
            
            elif feature_type == "corners":
                # Harris corners
                corners = cv2.goodFeaturesToTrack(gray, maxCorners=100, qualityLevel=0.01, minDistance=10)
                
                if corners is not None:
                    for corner in corners:
                        x, y = corner.ravel()
                        features.append({
                            "type": "corner",
                            "position": {"x": float(x), "y": float(y)}
                        })
            
            return features
            
        except Exception as e:
            self.logger.error(f"Erro na extração de características: {e}")
            return []
    
    async def segment_image(self, image: np.ndarray, method: str = "kmeans") -> np.ndarray:
        """Segmenta a imagem em regiões."""
        if not self._opencv_available:
            return image
        
        try:
            import cv2
            
            if method == "kmeans":
                # K-means clustering para segmentação
                data = image.reshape((-1, 3))
                data = np.float32(data)
                
                criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
                k = 5  # Número de clusters
                _, labels, centers = cv2.kmeans(data, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
                
                # Converter de volta para uint8 e reshape
                centers = np.uint8(centers)
                segmented = centers[labels.flatten()]
                segmented = segmented.reshape(image.shape)
                
            elif method == "watershed":
                # Watershed segmentation
                if len(image.shape) == 3:
                    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                else:
                    gray = image.copy()
                
                # Threshold
                _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
                
                # Noise removal
                kernel = np.ones((3, 3), np.uint8)
                opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=2)
                
                # Background area
                sure_bg = cv2.dilate(opening, kernel, iterations=3)
                
                # Foreground area
                dist_transform = cv2.distanceTransform(opening, cv2.DIST_L2, 5)
                _, sure_fg = cv2.threshold(dist_transform, 0.7 * dist_transform.max(), 255, 0)
                
                # Unknown region
                sure_fg = np.uint8(sure_fg)
                unknown = cv2.subtract(sure_bg, sure_fg)
                
                # Marker labeling
                _, markers = cv2.connectedComponents(sure_fg)
                markers = markers + 1
                markers[unknown == 255] = 0
                
                # Apply watershed
                if len(image.shape) == 3:
                    markers = cv2.watershed(image, markers)
                    segmented = image.copy()
                    segmented[markers == -1] = [255, 0, 0]  # Mark boundaries in red
                else:
                    segmented = gray.copy()
                    
            else:
                # Método não reconhecido, retornar original
                segmented = image.copy()
            
            return segmented
            
        except Exception as e:
            self.logger.error(f"Erro na segmentação de imagem: {e}")
            return image
    
    def crop_image(self, image: np.ndarray, x: int, y: int, width: int, height: int) -> np.ndarray:
        """Corta uma região específica da imagem."""
        try:
            if len(image.shape) == 0:
                return image
            
            # Verificar limites
            h, w = image.shape[:2]
            x = max(0, min(x, w))
            y = max(0, min(y, h))
            x2 = max(x, min(x + width, w))
            y2 = max(y, min(y + height, h))
            
            return image[y:y2, x:x2]
            
        except Exception as e:
            self.logger.error(f"Erro ao cortar imagem: {e}")
            return image
    
    def resize_image(self, image: np.ndarray, width: int, height: int, interpolation: str = "linear") -> np.ndarray:
        """Redimensiona a imagem."""
        if not self._opencv_available:
            return image
            
        try:
            import cv2
            
            # Mapear métodos de interpolação
            interp_map = {
                "linear": cv2.INTER_LINEAR,
                "cubic": cv2.INTER_CUBIC,
                "nearest": cv2.INTER_NEAREST,
                "area": cv2.INTER_AREA,
                "lanczos": cv2.INTER_LANCZOS4
            }
            
            interp_method = interp_map.get(interpolation, cv2.INTER_LINEAR)
            
            resized = cv2.resize(image, (width, height), interpolation=interp_method)
            return resized
            
        except Exception as e:
            self.logger.error(f"Erro ao redimensionar imagem: {e}")
            return image
    
    def filter_noise(self, image: np.ndarray, method: str = "gaussian") -> np.ndarray:
        """Remove ruído da imagem."""
        if not self._opencv_available:
            return image
            
        try:
            import cv2
            
            if method == "gaussian":
                # Filtro Gaussiano
                filtered = cv2.GaussianBlur(image, (5, 5), 0)
                
            elif method == "median":
                # Filtro da mediana
                filtered = cv2.medianBlur(image, 5)
                
            elif method == "bilateral":
                # Filtro bilateral
                if len(image.shape) == 3:
                    filtered = cv2.bilateralFilter(image, 9, 75, 75)
                else:
                    # Para imagens em escala de cinza
                    filtered = cv2.bilateralFilter(image, 9, 75, 75)
                    
            elif method == "morphological":
                # Operações morfológicas
                kernel = np.ones((3, 3), np.uint8)
                filtered = cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel)
                filtered = cv2.morphologyEx(filtered, cv2.MORPH_CLOSE, kernel)
                
            else:
                # Método não reconhecido, usar gaussiano como padrão
                filtered = cv2.GaussianBlur(image, (5, 5), 0)
            
            return filtered
            
        except Exception as e:
            self.logger.error(f"Erro ao filtrar ruído: {e}")
            return image
    
    def is_available(self) -> bool:
        """Verifica se serviço está disponível."""
        return self._opencv_available or False