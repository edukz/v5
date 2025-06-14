"""
Item Detector
=============

Detector para itens e ações específicas de GM.
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any, Set
from collections import deque, defaultdict
from pathlib import Path

from gm_detection_v2.core.entities.detection_result import DetectionResult, Evidence, DetectionType
from gm_detection_v2.core.entities.detection_area import DetectionRegion
from gm_detection_v2.core.entities.gm_profile import GMProfile
from gm_detection_v2.core.interfaces.detectors import IItemDetector
from gm_detection_v2.core.interfaces.services import (
    IScreenCaptureService, ITemplateMatchingService, 
    IOCRService, ICacheService
)


class ItemDetectorV2(IItemDetector):
    """Detector de itens e ações específicas de GM."""
    
    def __init__(self,
                 screen_capture_service: IScreenCaptureService,
                 template_service: ITemplateMatchingService,
                 ocr_service: IOCRService,
                 cache_service: Optional[ICacheService] = None,
                 gm_profile: Optional[GMProfile] = None,
                 config: Optional[Dict[str, Any]] = None):
        
        self.screen_capture = screen_capture_service
        self.template_service = template_service
        self.ocr_service = ocr_service
        self.cache_service = cache_service
        self.gm_profile = gm_profile or GMProfile(name="default")
        self.config = config or {}
        
        self.logger = logging.getLogger(f"{__name__}.ItemDetectorV2")
        self._enabled = True
        
        # História de itens detectados
        self._item_history = deque(maxlen=100)
        self._action_history = deque(maxlen=50)
        self._last_scan_time = 0
        
        # Sistema de movimento para navegação
        self._movement_system = None
        self._game_center = {"x": 0, "y": 0}
        
        # Configurações padrão
        self._default_config = {
            "scan_interval": 2.0,  # Segundos entre scans
            "template_threshold": 0.8,
            "ocr_confidence_threshold": 0.7,
            "check_inventory": True,
            "check_commands": True,
            "check_interface": True,
            "check_effects": True,
            "check_items": True
        }
        
        # Templates de itens GM conhecidos
        self._gm_item_templates = {}
        
        # Itens suspeitos conhecidos
        self._suspicious_items = {
            # Itens administrativos
            "admin_tools": ["admin_panel", "gm_wand", "dev_tool", "debug_item"],
            
            # Itens especiais
            "special_items": ["god_mode_item", "invisible_cloak", "teleport_scroll", 
                            "infinite_bag", "master_key", "all_access_card"],
            
            # Comandos
            "admin_commands": ["/ban", "/kick", "/teleport", "/god", "/noclip", 
                             "/give", "/spawn", "/weather", "/time"],
            
            # Interface elements
            "admin_interface": ["admin_console", "player_list", "server_controls",
                              "punishment_panel", "event_manager"],
            
            # Efeitos visuais
            "admin_effects": ["gm_aura", "admin_glow", "staff_particles", 
                            "moderator_badge", "vip_crown"]
        }
        
        self._apply_config()
        self._load_gm_templates()
    
    def _apply_config(self) -> None:
        """Aplica configuração mesclando com padrões."""
        self._current_config = {**self._default_config, **self.config}
    
    def _load_gm_templates(self) -> None:
        """Carrega templates de itens GM."""
        # Em uma implementação real, carregaria templates de um diretório
        self.logger.info("GM item templates loaded")
    
    def get_name(self) -> str:
        return "item_detector_v2"
    
    def is_enabled(self) -> bool:
        return self._enabled
    
    async def detect(self, region: Optional[DetectionRegion] = None) -> DetectionResult:
        """Executa detecção de itens e ações GM."""
        try:
            current_time = time.time()
            
            # Verificar se é hora de fazer scan
            if current_time - self._last_scan_time < self._current_config["scan_interval"]:
                return DetectionResult(
                    detection_type=DetectionType.ITEM,
                    detected=False,
                    confidence=0.0,
                    evidence=[]
                )
            
            self._last_scan_time = current_time
            
            if not region:
                self.logger.warning("No region specified for item detection")
                return DetectionResult(
                    detection_type=DetectionType.ITEM,
                    detected=False,
                    confidence=0.0,
                    evidence=[]
                )
            
            all_evidence = []
            max_confidence = 0.0
            
            # Executar diferentes tipos de detecção
            if self._current_config["check_inventory"]:
                inventory_result = await self.detect_inventory_items(region)
                if inventory_result.evidence:
                    all_evidence.extend(inventory_result.evidence)
                    max_confidence = max(max_confidence, inventory_result.confidence)
            
            if self._current_config["check_commands"]:
                command_result = await self.detect_admin_commands(region)
                if command_result.evidence:
                    all_evidence.extend(command_result.evidence)
                    max_confidence = max(max_confidence, command_result.confidence)
            
            if self._current_config["check_interface"]:
                interface_result = await self.detect_admin_interface(region)
                if interface_result.evidence:
                    all_evidence.extend(interface_result.evidence)
                    max_confidence = max(max_confidence, interface_result.confidence)
            
            if self._current_config["check_effects"]:
                effects_result = await self.detect_admin_effects(region)
                if effects_result.evidence:
                    all_evidence.extend(effects_result.evidence)
                    max_confidence = max(max_confidence, effects_result.confidence)
            
            # Compilar resultado final
            detected = max_confidence > 0.5
            
            return DetectionResult(
                detection_type=DetectionType.ITEM,
                detected=detected,
                confidence=max_confidence,
                evidence=all_evidence,
                metadata={
                    "scan_time": current_time,
                    "region_name": region.name,
                    "checks_performed": {
                        "inventory": self._current_config["check_inventory"],
                        "commands": self._current_config["check_commands"],
                        "interface": self._current_config["check_interface"],
                        "effects": self._current_config["check_effects"]
                    },
                    "item_history_size": len(self._item_history)
                },
                region=region.name
            )
            
        except Exception as e:
            self.logger.error(f"Error in item detection: {e}")
            return DetectionResult(
                detection_type=DetectionType.ITEM,
                detected=False,
                confidence=0.0,
                evidence=[Evidence(
                    type="error",
                    description=f"Item detection error: {str(e)}",
                    confidence=0.0
                )],
                region=region.name if region else None
            )
    
    async def detect_inventory_items(self, region: DetectionRegion) -> DetectionResult:
        """Detecta itens suspeitos no inventário."""
        evidence = []
        max_confidence = 0.0
        
        try:
            # Capturar região de inventário
            image = await self.screen_capture.capture_region(region)
            if image is None:
                return DetectionResult(detection_type=DetectionType.ITEM, detected=False, confidence=0.0)
            
            # OCR para detectar nomes de itens
            ocr_result = await self.ocr_service.extract_text(image)
            detected_text = ocr_result.get("text", "").lower()
            
            # Verificar itens administrativos
            for category, items in self._suspicious_items.items():
                if category in ["admin_tools", "special_items"]:
                    for item in items:
                        if item.lower() in detected_text:
                            confidence = 0.9 if "admin" in item else 0.8
                            evidence.append(Evidence(
                                type="suspicious_inventory_item",
                                description=f"Suspicious item detected in inventory: {item}",
                                confidence=confidence,
                                data={
                                    "item_name": item,
                                    "category": category,
                                    "ocr_confidence": ocr_result.get("confidence", 0.0)
                                }
                            ))
                            max_confidence = max(max_confidence, confidence)
                            
                            # Registrar no histórico
                            self._item_history.append({
                                "item": item,
                                "category": category,
                                "timestamp": time.time(),
                                "location": "inventory"
                            })
            
            # Template matching para ícones de itens especiais
            if self._gm_item_templates:
                template_matches = await self.template_service.match_all_templates(
                    image, self._current_config["template_threshold"]
                )
                
                for template_name, matches in template_matches.items():
                    if matches and "gm" in template_name.lower():
                        best_match = max(matches, key=lambda m: m["confidence"])
                        evidence.append(Evidence(
                            type="gm_item_template",
                            description=f"GM item template matched: {template_name}",
                            confidence=best_match["confidence"],
                            data={
                                "template_name": template_name,
                                "match_count": len(matches),
                                "best_confidence": best_match["confidence"]
                            }
                        ))
                        max_confidence = max(max_confidence, best_match["confidence"])
        
        except Exception as e:
            self.logger.error(f"Error detecting inventory items: {e}")
            evidence.append(Evidence(
                type="error",
                description=f"Inventory detection error: {str(e)}",
                confidence=0.0
            ))
        
        return DetectionResult(
            detection_type=DetectionType.ITEM,
            detected=max_confidence > 0.5,
            confidence=max_confidence,
            evidence=evidence,
            region=region.name
        )
    
    async def detect_admin_commands(self, region: DetectionRegion) -> DetectionResult:
        """Detecta comandos administrativos."""
        evidence = []
        max_confidence = 0.0
        
        try:
            # Capturar região de chat/console
            image = await self.screen_capture.capture_region(region)
            if image is None:
                return DetectionResult(detection_type=DetectionType.ITEM, detected=False, confidence=0.0)
            
            # OCR para detectar texto de comandos
            ocr_result = await self.ocr_service.extract_text(image)
            detected_text = ocr_result.get("text", "").lower()
            
            # Verificar comandos administrativos
            admin_commands = self._suspicious_items["admin_commands"]
            for command in admin_commands:
                if command.lower() in detected_text:
                    # Verificar contexto - deve parecer com uso de comando
                    if any(prefix in detected_text for prefix in ["/", "!", "."]):
                        confidence = 0.95 if command in ["/ban", "/kick", "/teleport"] else 0.8
                        evidence.append(Evidence(
                            type="admin_command_detected",
                            description=f"Admin command detected: {command}",
                            confidence=confidence,
                            data={
                                "command": command,
                                "full_text": detected_text[:100],  # Primeiros 100 chars
                                "ocr_confidence": ocr_result.get("confidence", 0.0)
                            }
                        ))
                        max_confidence = max(max_confidence, confidence)
                        
                        # Registrar no histórico
                        self._action_history.append({
                            "action": "admin_command",
                            "command": command,
                            "timestamp": time.time()
                        })
            
            # Detectar padrões de comando suspeitos
            command_patterns = [
                "give all", "spawn item", "set god", "toggle fly",
                "teleport to", "ban player", "kick user"
            ]
            
            for pattern in command_patterns:
                if pattern.lower() in detected_text:
                    evidence.append(Evidence(
                        type="suspicious_command_pattern",
                        description=f"Suspicious command pattern: {pattern}",
                        confidence=0.7,
                        data={
                            "pattern": pattern,
                            "context": detected_text[:200]
                        }
                    ))
                    max_confidence = max(max_confidence, 0.7)
        
        except Exception as e:
            self.logger.error(f"Error detecting admin commands: {e}")
            evidence.append(Evidence(
                type="error",
                description=f"Command detection error: {str(e)}",
                confidence=0.0
            ))
        
        return DetectionResult(
            detection_type=DetectionType.ITEM,
            detected=max_confidence > 0.5,
            confidence=max_confidence,
            evidence=evidence,
            region=region.name
        )
    
    async def detect_admin_interface(self, region: DetectionRegion) -> DetectionResult:
        """Detecta interface administrativa."""
        evidence = []
        max_confidence = 0.0
        
        try:
            # Capturar região de interface
            image = await self.screen_capture.capture_region(region)
            if image is None:
                return DetectionResult(detection_type=DetectionType.ITEM, detected=False, confidence=0.0)
            
            # OCR para detectar elementos de interface
            ocr_result = await self.ocr_service.extract_text(image)
            detected_text = ocr_result.get("text", "").lower()
            
            # Verificar elementos de interface administrativa
            admin_interface = self._suspicious_items["admin_interface"]
            for interface_element in admin_interface:
                element_words = interface_element.lower().replace("_", " ").split()
                
                # Verificar se todas as palavras do elemento estão presentes
                if all(word in detected_text for word in element_words):
                    confidence = 0.9 if "admin" in interface_element else 0.8
                    evidence.append(Evidence(
                        type="admin_interface_detected",
                        description=f"Admin interface element detected: {interface_element}",
                        confidence=confidence,
                        data={
                            "interface_element": interface_element,
                            "detected_words": element_words,
                            "ocr_confidence": ocr_result.get("confidence", 0.0)
                        }
                    ))
                    max_confidence = max(max_confidence, confidence)
            
            # Detectar botões/controles administrativos
            admin_controls = [
                "ban user", "kick player", "mute player", "server restart",
                "emergency stop", "force disconnect", "admin panel",
                "player management", "server controls"
            ]
            
            for control in admin_controls:
                if control.lower() in detected_text:
                    evidence.append(Evidence(
                        type="admin_control_detected",
                        description=f"Admin control detected: {control}",
                        confidence=0.85,
                        data={
                            "control": control,
                            "context": detected_text[:150]
                        }
                    ))
                    max_confidence = max(max_confidence, 0.85)
        
        except Exception as e:
            self.logger.error(f"Error detecting admin interface: {e}")
            evidence.append(Evidence(
                type="error",
                description=f"Interface detection error: {str(e)}",
                confidence=0.0
            ))
        
        return DetectionResult(
            detection_type=DetectionType.ITEM,
            detected=max_confidence > 0.5,
            confidence=max_confidence,
            evidence=evidence,
            region=region.name
        )
    
    async def detect_admin_effects(self, region: DetectionRegion) -> DetectionResult:
        """Detecta efeitos visuais administrativos."""
        evidence = []
        max_confidence = 0.0
        
        try:
            # Capturar região para análise de efeitos
            image = await self.screen_capture.capture_region(region)
            if image is None:
                return DetectionResult(detection_type=DetectionType.ITEM, detected=False, confidence=0.0)
            
            # OCR para detectar textos de efeitos/badges
            ocr_result = await self.ocr_service.extract_text(image)
            detected_text = ocr_result.get("text", "").lower()
            
            # Verificar badges/títulos administrativos
            admin_badges = [
                "admin", "moderator", "gm", "staff", "developer",
                "vip", "premium", "owner", "administrator"
            ]
            
            for badge in admin_badges:
                if badge in detected_text:
                    # Verificar se é realmente um badge (contexto)
                    badge_contexts = ["[", "]", ":", "-", "★", "♦", "●"]
                    has_context = any(ctx in detected_text for ctx in badge_contexts)
                    
                    if has_context or len(detected_text.strip()) < 20:  # Texto curto indica badge
                        confidence = 0.9 if badge in ["admin", "gm", "moderator"] else 0.7
                        evidence.append(Evidence(
                            type="admin_badge_detected",
                            description=f"Admin badge/title detected: {badge}",
                            confidence=confidence,
                            data={
                                "badge": badge,
                                "context": detected_text,
                                "has_special_chars": has_context
                            }
                        ))
                        max_confidence = max(max_confidence, confidence)
            
            # Detectar auras/efeitos visuais especiais usando análise de cor
            # (implementação básica - em sistema real seria mais sofisticada)
            admin_effects = self._suspicious_items["admin_effects"]
            if any(effect in detected_text for effect in ["glow", "aura", "particles"]):
                evidence.append(Evidence(
                    type="admin_visual_effect",
                    description="Admin visual effect detected in text",
                    confidence=0.6,
                    data={
                        "detected_text": detected_text,
                        "effect_type": "visual"
                    }
                ))
                max_confidence = max(max_confidence, 0.6)
        
        except Exception as e:
            self.logger.error(f"Error detecting admin effects: {e}")
            evidence.append(Evidence(
                type="error",
                description=f"Effects detection error: {str(e)}",
                confidence=0.0
            ))
        
        return DetectionResult(
            detection_type=DetectionType.ITEM,
            detected=max_confidence > 0.5,
            confidence=max_confidence,
            evidence=evidence,
            region=region.name
        )
    
    def add_suspicious_item(self, category: str, item_name: str) -> None:
        """Adiciona item suspeito à lista de detecção."""
        if category not in self._suspicious_items:
            self._suspicious_items[category] = []
        
        if item_name not in self._suspicious_items[category]:
            self._suspicious_items[category].append(item_name)
            self.logger.info(f"Added suspicious item: {item_name} to category {category}")
    
    def remove_suspicious_item(self, category: str, item_name: str) -> None:
        """Remove item suspeito da lista."""
        if category in self._suspicious_items and item_name in self._suspicious_items[category]:
            self._suspicious_items[category].remove(item_name)
            self.logger.info(f"Removed suspicious item: {item_name} from category {category}")
    
    def get_detection_history(self) -> Dict[str, List[Dict[str, Any]]]:
        """Retorna histórico de detecções."""
        return {
            "items": list(self._item_history),
            "actions": list(self._action_history)
        }
    
    def update_config(self, config: Dict[str, Any]) -> None:
        """Atualiza configuração do detector."""
        self.config.update(config)
        self._apply_config()
        self.logger.info("Item detector configuration updated")
    
    async def detect_gm_items(self, region: DetectionRegion) -> DetectionResult:
        """Detecta itens especiais de GM."""
        try:
            # Capturar tela na região
            if not self.screen_capture_service or not self.screen_capture_service.is_available():
                return DetectionResult(
                    detector_name="ItemDetectorV2",
                    detection_type=DetectionType.ITEM,
                    detected=False,
                    confidence=0.0,
                    evidence=[],
                    metadata={"error": "Screen capture não disponível"}
                )
            
            screenshot = await self.screen_capture_service.capture_region(
                region.bounds.x, region.bounds.y, 
                region.bounds.width, region.bounds.height
            )
            
            if screenshot is None:
                return DetectionResult(
                    detector_name="ItemDetectorV2",
                    detection_type=DetectionType.ITEM,
                    detected=False,
                    confidence=0.0,
                    evidence=[],
                    metadata={"error": "Falha na captura"}
                )
            
            evidence = []
            max_confidence = 0.0
            
            # Usar template matching para detectar itens
            if self.template_service and self.template_service.is_available():
                gm_items = await self.template_service.find_gm_items(screenshot)
                
                for item in gm_items:
                    confidence = item.get("confidence", 0.0)
                    if confidence > 0.6:
                        evidence.append(Evidence(
                            type="gm_item_detected",
                            value=f"Item GM: {item.get('template', 'unknown')}",
                            confidence=confidence
                        ))
                        max_confidence = max(max_confidence, confidence)
                        
                        # Adicionar ao histórico
                        self._item_history.append({
                            "timestamp": time.time(),
                            "type": "gm_item",
                            "item": item,
                            "region": region.name
                        })
            
            # Analisar cores suspeitas de itens (círculos vermelhos, etc.)
            if hasattr(screenshot, 'shape') and len(screenshot.shape) >= 2:
                try:
                    import cv2
                    import numpy as np
                    
                    # Converter para HSV para melhor detecção de cores
                    hsv = cv2.cvtColor(screenshot, cv2.COLOR_BGR2HSV)
                    
                    # Detectar círculos vermelhos (indicadores de GM)
                    red_lower1 = np.array([0, 120, 70])
                    red_upper1 = np.array([10, 255, 255])
                    red_lower2 = np.array([170, 120, 70])
                    red_upper2 = np.array([180, 255, 255])
                    
                    mask1 = cv2.inRange(hsv, red_lower1, red_upper1)
                    mask2 = cv2.inRange(hsv, red_lower2, red_upper2)
                    red_mask = cv2.bitwise_or(mask1, mask2)
                    
                    # Encontrar círculos na máscara
                    gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
                    circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, 1, 20,
                                             param1=50, param2=30, minRadius=5, maxRadius=50)
                    
                    if circles is not None:
                        circles = np.round(circles[0, :]).astype("int")
                        for (x, y, r) in circles:
                            # Verificar se círculo está em área vermelha
                            if red_mask[y, x] > 0:
                                confidence = 0.8
                                evidence.append(Evidence(
                                    type="red_circle_indicator",
                                    value=f"Círculo vermelho detectado em ({x}, {y})",
                                    confidence=confidence
                                ))
                                max_confidence = max(max_confidence, confidence)
                                
                except Exception as e:
                    self.logger.warning(f"Erro na análise de cores: {e}")
            
            return DetectionResult(
                detector_name="ItemDetectorV2",
                detection_type=DetectionType.ITEM,
                detected=max_confidence > 0.6,
                confidence=max_confidence,
                evidence=evidence,
                metadata={
                    "region": region.name,
                    "items_detected": len(evidence)
                }
            )
            
        except Exception as e:
            self.logger.error(f"Erro ao detectar itens GM: {e}")
            return DetectionResult(
                detector_name="ItemDetectorV2",
                detection_type=DetectionType.ITEM,
                detected=False,
                confidence=0.0,
                evidence=[],
                metadata={"error": str(e)}
            )
    
    def should_navigate_to_items(self, detected_items: List[Any]) -> bool:
        """Determina se deve navegar para os itens."""
        try:
            if not detected_items:
                return False
            
            # Configurações de navegação
            min_confidence = self.config.get("min_navigation_confidence", 0.8)
            max_items_to_navigate = self.config.get("max_items_to_navigate", 3)
            
            # Filtrar itens com confiança suficiente
            high_confidence_items = [
                item for item in detected_items 
                if item.get("confidence", 0.0) >= min_confidence
            ]
            
            # Verificar se há itens valiosos o suficiente
            if len(high_confidence_items) > 0 and len(high_confidence_items) <= max_items_to_navigate:
                self.logger.info(f"Navegação recomendada para {len(high_confidence_items)} itens")
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Erro ao determinar navegação: {e}")
            return False
    
    def set_movement_system(self, movement_system: Any) -> None:
        """Define sistema de movimento para navegação."""
        try:
            self._movement_system = movement_system
            self.logger.info("Sistema de movimento configurado para ItemDetector")
            
        except Exception as e:
            self.logger.error(f"Erro ao configurar sistema de movimento: {e}")
    
    def update_game_center(self, center_x: int, center_y: int) -> None:
        """Atualiza centro da área do jogo."""
        try:
            self._game_center = {"x": center_x, "y": center_y}
            self.logger.debug(f"Centro do jogo atualizado para: ({center_x}, {center_y})")
            
        except Exception as e:
            self.logger.error(f"Erro ao atualizar centro do jogo: {e}")
    
    def cleanup(self) -> None:
        """Limpa recursos do detector."""
        self._item_history.clear()
        self._action_history.clear()
        self._gm_item_templates.clear()
        self._movement_system = None
        self.logger.info("Item detector cleanup completed")