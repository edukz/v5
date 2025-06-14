"""
Visual Detector v2
==================

Detector visual refatorado com Clean Architecture e cache integrado.
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Tuple
import numpy as np
import cv2
from datetime import datetime

from gm_detection_v2.core.entities.detection_result import DetectionResult, Evidence, DetectionType
from gm_detection_v2.core.entities.detection_area import DetectionRegion
from gm_detection_v2.core.entities.gm_profile import GMProfile, ColorPattern
from gm_detection_v2.core.interfaces.detectors import IVisualDetector
from gm_detection_v2.core.interfaces.services import (
    IScreenCaptureService, IOCRService, ITemplateMatchingService, 
    IColorAnalysisService, IImageProcessingService, ICacheService
)


class VisualDetectorV2(IVisualDetector):
    """Detector visual refatorado com arquitetura limpa."""
    
    def __init__(self,
                 screen_capture_service: IScreenCaptureService,
                 ocr_service: IOCRService,
                 template_service: ITemplateMatchingService,
                 color_service: IColorAnalysisService,
                 image_service: IImageProcessingService,
                 cache_service: Optional[ICacheService] = None,
                 gm_profile: Optional[GMProfile] = None,
                 config: Optional[Dict[str, Any]] = None):
        
        self.screen_capture = screen_capture_service
        self.ocr_service = ocr_service
        self.template_service = template_service
        self.color_service = color_service
        self.image_service = image_service
        self.cache_service = cache_service
        self.gm_profile = gm_profile or GMProfile(name="default")
        self.config = config or {}
        
        self.logger = logging.getLogger(f"{__name__}.VisualDetectorV2")
        self._enabled = True
        self._templates: Dict[str, np.ndarray] = {}
        
        # Configurações padrão
        self._default_config = {
            "check_names": True,
            "check_outfits": True,
            "check_effects": True,
            "ocr_confidence_threshold": 0.6,
            "template_match_threshold": 0.8,
            "color_tolerance": 20,
            "cache_enabled": True
        }
        
        self._apply_config()
    
    def _apply_config(self) -> None:
        """Aplica configuração mesclando com padrões."""
        self._current_config = {**self._default_config, **self.config}
    
    def get_name(self) -> str:
        return "visual_detector_v2"
    
    def is_enabled(self) -> bool:
        return self._enabled
    
    async def detect(self, region: Optional[DetectionRegion] = None) -> DetectionResult:
        """Executa detecção visual completa."""
        try:
            if not region:
                self.logger.warning("No region specified for visual detection")
                return DetectionResult(
                    detection_type=DetectionType.VISUAL,
                    detected=False,
                    confidence=0.0,
                    evidence=[]
                )
            
            all_evidence = []
            max_confidence = 0.0
            
            # Capturar região
            image = await self._capture_region_cached(region)
            if image is None:
                return DetectionResult(
                    detection_type=DetectionType.VISUAL,
                    detected=False,
                    confidence=0.0,
                    evidence=[Evidence(
                        type="error",
                        description="Failed to capture screen region",
                        confidence=0.0
                    )],
                    region=region.name
                )
            
            # Executar diferentes tipos de detecção
            if self._current_config["check_names"]:
                name_result = await self.detect_colored_names(region)
                if name_result.evidence:
                    all_evidence.extend(name_result.evidence)
                    max_confidence = max(max_confidence, name_result.confidence)
            
            if self._current_config["check_outfits"]:
                outfit_result = await self.detect_special_outfits(region)
                if outfit_result.evidence:
                    all_evidence.extend(outfit_result.evidence)
                    max_confidence = max(max_confidence, outfit_result.confidence)
            
            if self._current_config["check_effects"]:
                effect_result = await self.detect_visual_effects(region)
                if effect_result.evidence:
                    all_evidence.extend(effect_result.evidence)
                    max_confidence = max(max_confidence, effect_result.confidence)
            
            # Compilar resultado final
            detected = max_confidence > 0.5
            
            return DetectionResult(
                detection_type=DetectionType.VISUAL,
                detected=detected,
                confidence=max_confidence,
                evidence=all_evidence,
                metadata={
                    "region_name": region.name,
                    "image_size": image.shape[:2] if image is not None else None,
                    "checks_performed": {
                        "names": self._current_config["check_names"],
                        "outfits": self._current_config["check_outfits"],
                        "effects": self._current_config["check_effects"]
                    }
                },
                region=region.name
            )
            
        except Exception as e:
            self.logger.error(f"Error in visual detection: {e}")
            return DetectionResult(
                detection_type=DetectionType.VISUAL,
                detected=False,
                confidence=0.0,
                evidence=[Evidence(
                    type="error",
                    description=f"Detection error: {str(e)}",
                    confidence=0.0
                )],
                region=region.name if region else None
            )
    
    async def _capture_region_cached(self, region: DetectionRegion) -> Optional[np.ndarray]:
        """Captura região com suporte a cache."""
        if not self.cache_service or not self._current_config["cache_enabled"]:
            return await self.screen_capture.capture_region(region)
        
        # Tentar cache primeiro
        cache_key = f"screenshot_{region.cache_key}"
        cached_image = await self.cache_service.get("screenshots", cache_key)
        
        if cached_image is not None:
            self.logger.debug(f"Screenshot cache hit for {region.name}")
            return cached_image
        
        # Capturar nova imagem
        image = await self.screen_capture.capture_region(region)
        
        # Armazenar em cache
        if image is not None:
            await self.cache_service.put("screenshots", cache_key, image)
            self.logger.debug(f"Screenshot cached for {region.name}")
        
        return image
    
    async def detect_colored_names(self, region: DetectionRegion) -> DetectionResult:
        """Detecta nomes coloridos de GM."""
        evidence = []
        max_confidence = 0.0
        
        try:
            image = await self._capture_region_cached(region)
            if image is None:
                return DetectionResult(detection_type=DetectionType.VISUAL, detected=False, confidence=0.0)
            
            # Análise de cores primeiro
            color_result = await self._analyze_gm_colors(image)
            if color_result:
                evidence.extend(color_result)
                max_confidence = max(max_confidence, max(e.confidence for e in color_result))
            
            # OCR para detectar texto com cores especiais
            ocr_result = await self._detect_colored_text(image)
            if ocr_result:
                evidence.extend(ocr_result)
                max_confidence = max(max_confidence, max(e.confidence for e in ocr_result))
            
        except Exception as e:
            self.logger.error(f"Error in colored names detection: {e}")
            evidence.append(Evidence(
                type="error",
                description=f"Colored names detection error: {str(e)}",
                confidence=0.0
            ))
        
        return DetectionResult(
            detection_type=DetectionType.VISUAL,
            detected=max_confidence > 0.5,
            confidence=max_confidence,
            evidence=evidence,
            region=region.name
        )
    
    async def _analyze_gm_colors(self, image: np.ndarray) -> List[Evidence]:
        """Analisa cores de GM na imagem."""
        evidence = []
        
        try:
            # Obter cores dominantes
            dominant_colors = await self.color_service.extract_dominant_colors(image, k=10)
            
            # Verificar contra perfil de GM
            for color in dominant_colors:
                matching_pattern = self.gm_profile.evaluate_color(color)
                if matching_pattern:
                    # Encontrar regiões com essa cor
                    color_regions = await self.color_service.find_color_regions(
                        image, color, self._current_config["color_tolerance"]
                    )
                    
                    if color_regions:
                        evidence.append(Evidence(
                            type="gm_color",
                            description=f"GM color pattern '{matching_pattern.name}' detected",
                            confidence=0.8,
                            data={
                                "color": color,
                                "pattern_name": matching_pattern.name,
                                "regions_count": len(color_regions)
                            }
                        ))
        
        except Exception as e:
            self.logger.error(f"Error analyzing GM colors: {e}")
        
        return evidence
    
    async def _detect_colored_text(self, image: np.ndarray) -> List[Evidence]:
        """Detecta texto colorido indicativo de GM."""
        evidence = []
        
        try:
            # Analisar cores de texto
            text_colors = await self.color_service.analyze_text_colors(image)
            
            for text, color, confidence in text_colors:
                if confidence < self._current_config["ocr_confidence_threshold"]:
                    continue
                
                # Verificar se é cor de GM
                matching_pattern = self.gm_profile.evaluate_color(color)
                if matching_pattern:
                    # Verificar se texto contém padrões de GM
                    chat_analysis = self.gm_profile.evaluate_chat_message(text)
                    
                    if any(chat_analysis.values()):
                        evidence.append(Evidence(
                            type="colored_text",
                            description=f"Colored GM text detected: '{text[:30]}...'",
                            confidence=min(0.9, confidence + 0.2),
                            data={
                                "text": text,
                                "color": color,
                                "pattern_name": matching_pattern.name,
                                "chat_analysis": chat_analysis
                            }
                        ))
        
        except Exception as e:
            self.logger.error(f"Error detecting colored text: {e}")
        
        return evidence
    
    async def detect_special_outfits(self, region: DetectionRegion) -> DetectionResult:
        """Detecta outfits especiais de GM."""
        evidence = []
        max_confidence = 0.0
        
        try:
            image = await self._capture_region_cached(region)
            if image is None:
                return DetectionResult(detection_type=DetectionType.VISUAL, detected=False, confidence=0.0)
            
            # Template matching com templates carregados
            if self._templates:
                template_results = await self.template_service.match_multiple_templates(
                    image, self._templates, self._current_config["template_match_threshold"]
                )
                
                for template_name, matches in template_results.items():
                    if matches:
                        confidence = max(match[2] for match in matches)
                        evidence.append(Evidence(
                            type="outfit_template",
                            description=f"GM outfit template '{template_name}' matched",
                            confidence=confidence,
                            data={
                                "template_name": template_name,
                                "matches_count": len(matches),
                                "best_confidence": confidence
                            }
                        ))
                        max_confidence = max(max_confidence, confidence)
            
            # Detectar características visuais únicas
            unique_features = await self._detect_unique_visual_features(image)
            if unique_features:
                evidence.extend(unique_features)
                max_confidence = max(max_confidence, max(e.confidence for e in unique_features))
        
        except Exception as e:
            self.logger.error(f"Error in outfit detection: {e}")
            evidence.append(Evidence(
                type="error",
                description=f"Outfit detection error: {str(e)}",
                confidence=0.0
            ))
        
        return DetectionResult(
            detection_type=DetectionType.VISUAL,
            detected=max_confidence > 0.5,
            confidence=max_confidence,
            evidence=evidence,
            region=region.name
        )
    
    async def _detect_unique_visual_features(self, image: np.ndarray) -> List[Evidence]:
        """Detecta características visuais únicas de GM."""
        evidence = []
        
        try:
            # Detectar brilho extremo (possível aura)
            enhanced_image = await self.image_service.enhance_image(image, "brightness")
            
            # Converter para HSV para análise de brilho
            hsv = cv2.cvtColor(enhanced_image, cv2.COLOR_BGR2HSV)
            
            # Detectar pixels muito brilhantes
            _, bright_mask = cv2.threshold(hsv[:,:,2], 240, 255, cv2.THRESH_BINARY)
            bright_pixels = np.sum(bright_mask) / 255
            
            if bright_pixels > 1000:  # Muitos pixels muito brilhantes
                evidence.append(Evidence(
                    type="bright_aura",
                    description="Bright aura/glow effect detected",
                    confidence=0.6,
                    data={"bright_pixels_count": int(bright_pixels)}
                ))
            
            # Detectar formas circulares (possíveis auras)
            circles = await self.image_service.detect_shapes(image, "circles")
            if circles and len(circles) > 0:
                evidence.append(Evidence(
                    type="circular_effect",
                    description="Circular effects/auras detected",
                    confidence=0.5,
                    data={"circles_count": len(circles)}
                ))
        
        except Exception as e:
            self.logger.error(f"Error detecting visual features: {e}")
        
        return evidence
    
    async def detect_visual_effects(self, region: DetectionRegion) -> DetectionResult:
        """Detecta efeitos visuais especiais."""
        evidence = []
        max_confidence = 0.0
        
        try:
            image = await self._capture_region_cached(region)
            if image is None:
                return DetectionResult(detection_type=DetectionType.VISUAL, detected=False, confidence=0.0)
            
            # Detectar partículas/efeitos
            particle_evidence = await self._detect_particle_effects(image)
            if particle_evidence:
                evidence.extend(particle_evidence)
                max_confidence = max(max_confidence, max(e.confidence for e in particle_evidence))
            
            # Detectar efeitos de movimento
            movement_evidence = await self._detect_movement_effects(image)
            if movement_evidence:
                evidence.extend(movement_evidence)
                max_confidence = max(max_confidence, max(e.confidence for e in movement_evidence))
        
        except Exception as e:
            self.logger.error(f"Error in visual effects detection: {e}")
            evidence.append(Evidence(
                type="error",
                description=f"Visual effects detection error: {str(e)}",
                confidence=0.0
            ))
        
        return DetectionResult(
            detection_type=DetectionType.VISUAL,
            detected=max_confidence > 0.5,
            confidence=max_confidence,
            evidence=evidence,
            region=region.name
        )
    
    async def _detect_particle_effects(self, image: np.ndarray) -> List[Evidence]:
        """Detecta efeitos de partículas."""
        evidence = []
        
        try:
            # Detectar bordas para encontrar pequenos objetos
            edges = await self.image_service.detect_edges(image)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Contar pequenos objetos (possíveis partículas)
            small_objects = [c for c in contours if 5 < cv2.contourArea(c) < 100]
            
            if len(small_objects) > 30:  # Muitas partículas pequenas
                evidence.append(Evidence(
                    type="particle_effects",
                    description="Particle effects detected",
                    confidence=0.6,
                    data={"particles_count": len(small_objects)}
                ))
        
        except Exception as e:
            self.logger.error(f"Error detecting particles: {e}")
        
        return evidence
    
    async def _detect_movement_effects(self, image: np.ndarray) -> List[Evidence]:
        """Detecta efeitos de movimento."""
        evidence = []
        
        try:
            # Análise de gradientes para detectar trails/rastros
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Gradientes direcionais
            grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
            grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
            
            # Magnitude do gradiente
            magnitude = np.sqrt(grad_x**2 + grad_y**2)
            
            # Detectar linhas longas (possíveis trails)
            high_gradient_pixels = np.sum(magnitude > 100)
            
            if high_gradient_pixels > 5000:  # Muitas linhas/trails
                evidence.append(Evidence(
                    type="movement_trails",
                    description="Movement trails/effects detected",
                    confidence=0.5,
                    data={"gradient_pixels": int(high_gradient_pixels)}
                ))
        
        except Exception as e:
            self.logger.error(f"Error detecting movement effects: {e}")
        
        return evidence
    
    def add_template(self, template_name: str, template_data: bytes) -> None:
        """Adiciona template para detecção."""
        try:
            # Converter bytes para array numpy
            nparr = np.frombuffer(template_data, np.uint8)
            template = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if template is not None:
                # Pré-processar template
                processed_template = self.template_service.preprocess_template(template)
                self._templates[template_name] = processed_template
                self.logger.info(f"Template '{template_name}' added successfully")
            else:
                self.logger.error(f"Failed to decode template '{template_name}'")
        
        except Exception as e:
            self.logger.error(f"Error adding template '{template_name}': {e}")
    
    def remove_template(self, template_name: str) -> None:
        """Remove template de detecção."""
        if template_name in self._templates:
            del self._templates[template_name]
            self.logger.info(f"Template '{template_name}' removed")
        else:
            self.logger.warning(f"Template '{template_name}' not found")
    
    def update_config(self, config: Dict[str, Any]) -> None:
        """Atualiza configuração do detector."""
        self.config.update(config)
        self._apply_config()
        self.logger.info("Visual detector configuration updated")
    
    def cleanup(self) -> None:
        """Limpa recursos do detector."""
        self._templates.clear()
        self.logger.info("Visual detector cleanup completed")
