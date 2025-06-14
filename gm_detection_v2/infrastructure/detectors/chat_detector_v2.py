"""
Chat Detector v2
================

Detector de GM via análise de chat com Clean Architecture.
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import numpy as np

from gm_detection_v2.core.entities.detection_result import DetectionResult, Evidence, DetectionType
from gm_detection_v2.core.entities.detection_area import DetectionRegion
from gm_detection_v2.core.entities.gm_profile import GMProfile
from gm_detection_v2.core.interfaces.detectors import IChatDetector
from gm_detection_v2.core.interfaces.services import (
    IScreenCaptureService, IOCRService, ICacheService
)


class ChatDetectorV2(IChatDetector):
    """Detector de GM via chat refatorado."""
    
    def __init__(self,
                 screen_capture_service: IScreenCaptureService,
                 ocr_service: IOCRService,
                 cache_service: Optional[ICacheService] = None,
                 gm_profile: Optional[GMProfile] = None,
                 config: Optional[Dict[str, Any]] = None):
        
        self.screen_capture = screen_capture_service
        self.ocr_service = ocr_service
        self.cache_service = cache_service
        self.gm_profile = gm_profile or GMProfile(name="default")
        self.config = config or {}
        
        self.logger = logging.getLogger(f"{__name__}.ChatDetectorV2")
        self._enabled = True
        self._message_history = []
        
        # Configurações padrão
        self._default_config = {
            "check_gm_keywords": True,
            "check_suspicious_commands": True,
            "check_bot_questions": True,
            "ocr_confidence_threshold": 0.6,
            "cache_enabled": True,
            "max_history": 50
        }
        
        self._apply_config()
    
    def _apply_config(self) -> None:
        """Aplica configuração mesclando com padrões."""
        self._current_config = {**self._default_config, **self.config}
    
    def get_name(self) -> str:
        return "chat_detector_v2"
    
    def is_enabled(self) -> bool:
        return self._enabled
    
    async def detect(self, region: Optional[DetectionRegion] = None) -> DetectionResult:
        """Executa detecção completa no chat."""
        try:
            if not region:
                self.logger.warning("No chat region specified for detection")
                return DetectionResult(
                    detection_type=DetectionType.CHAT,
                    detected=False,
                    confidence=0.0,
                    evidence=[]
                )
            
            all_evidence = []
            max_confidence = 0.0
            
            # Capturar e analisar região do chat
            chat_text = await self._extract_chat_text(region)
            
            if not chat_text:
                return DetectionResult(
                    detection_type=DetectionType.CHAT,
                    detected=False,
                    confidence=0.0,
                    evidence=[Evidence(
                        type="info",
                        description="No text extracted from chat region",
                        confidence=0.0
                    )],
                    region=region.name
                )
            
            # Adicionar ao histórico
            self._add_to_history(chat_text, region.name)
            
            # Executar diferentes tipos de detecção
            if self._current_config["check_gm_keywords"]:
                keyword_result = await self.detect_gm_keywords(region)
                if keyword_result.evidence:
                    all_evidence.extend(keyword_result.evidence)
                    max_confidence = max(max_confidence, keyword_result.confidence)
            
            if self._current_config["check_suspicious_commands"]:
                command_result = await self.detect_suspicious_commands(region)
                if command_result.evidence:
                    all_evidence.extend(command_result.evidence)
                    max_confidence = max(max_confidence, command_result.confidence)
            
            if self._current_config["check_bot_questions"]:
                bot_result = await self.detect_bot_questions(region)
                if bot_result.evidence:
                    all_evidence.extend(bot_result.evidence)
                    max_confidence = max(max_confidence, bot_result.confidence)
            
            # Compilar resultado final
            detected = max_confidence > 0.5
            
            return DetectionResult(
                detection_type=DetectionType.CHAT,
                detected=detected,
                confidence=max_confidence,
                evidence=all_evidence,
                metadata={
                    "region_name": region.name,
                    "chat_text": chat_text[:100] + "..." if len(chat_text) > 100 else chat_text,
                    "text_length": len(chat_text),
                    "checks_performed": {
                        "keywords": self._current_config["check_gm_keywords"],
                        "commands": self._current_config["check_suspicious_commands"],
                        "bot_questions": self._current_config["check_bot_questions"]
                    }
                },
                region=region.name
            )
            
        except Exception as e:
            self.logger.error(f"Error in chat detection: {e}")
            return DetectionResult(
                detection_type=DetectionType.CHAT,
                detected=False,
                confidence=0.0,
                evidence=[Evidence(
                    type="error",
                    description=f"Chat detection error: {str(e)}",
                    confidence=0.0
                )],
                region=region.name if region else None
            )
    
    async def _extract_chat_text(self, region: DetectionRegion) -> str:
        """Extrai texto da região do chat."""
        try:
            # Tentar cache primeiro
            if self.cache_service and self._current_config["cache_enabled"]:
                cache_key = f"chat_text_{region.cache_key}"
                cached_text = await self.cache_service.get("ocr", cache_key)
                if cached_text:
                    self.logger.debug(f"Chat OCR cache hit for {region.name}")
                    return cached_text
            
            # Capturar região
            image = await self.screen_capture.capture_region(region)
            if image is None:
                return ""
            
            # Extrair texto via OCR
            text = await self.ocr_service.extract_text(image, {
                'lang': 'eng+por',
                'config': '--psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789[]():.,!?/@# \n'
            })
            
            # Armazenar em cache
            if self.cache_service and self._current_config["cache_enabled"] and text:
                cache_key = f"chat_text_{region.cache_key}"
                await self.cache_service.put("ocr", cache_key, text)
                self.logger.debug(f"Chat OCR cached for {region.name}")
            
            return text
            
        except Exception as e:
            self.logger.error(f"Error extracting chat text: {e}")
            return ""
    
    async def detect_gm_keywords(self, region: DetectionRegion) -> DetectionResult:
        """Detecta palavras-chave de GM no chat."""
        evidence = []
        max_confidence = 0.0
        
        try:
            # Obter texto mais recente
            recent_text = await self._extract_chat_text(region)
            if not recent_text:
                return DetectionResult(detection_type=DetectionType.CHAT, detected=False, confidence=0.0)
            
            # Analisar contra perfil de GM
            chat_analysis = self.gm_profile.evaluate_chat_message(recent_text)
            
            # Verificar palavras-chave
            if chat_analysis.get("keywords"):
                confidence = 0.9
                evidence.append(Evidence(
                    type="gm_keywords",
                    description=f"GM keywords detected: {', '.join(chat_analysis['keywords'][:3])}",
                    confidence=confidence,
                    data={
                        "keywords_found": chat_analysis["keywords"],
                        "text_sample": recent_text[:100]
                    }
                ))
                max_confidence = max(max_confidence, confidence)
            
            # Verificar comandos
            if chat_analysis.get("commands"):
                confidence = 0.85
                evidence.append(Evidence(
                    type="gm_commands",
                    description=f"GM commands detected: {', '.join(chat_analysis['commands'][:2])}",
                    confidence=confidence,
                    data={
                        "commands_found": chat_analysis["commands"],
                        "text_sample": recent_text[:100]
                    }
                ))
                max_confidence = max(max_confidence, confidence)
                
        except Exception as e:
            self.logger.error(f"Error in GM keyword detection: {e}")
            evidence.append(Evidence(
                type="error",
                description=f"GM keyword detection error: {str(e)}",
                confidence=0.0
            ))
        
        return DetectionResult(
            detection_type=DetectionType.CHAT,
            detected=max_confidence > 0.5,
            confidence=max_confidence,
            evidence=evidence,
            region=region.name
        )
    
    async def detect_suspicious_commands(self, region: DetectionRegion) -> DetectionResult:
        """Detecta comandos suspeitos de GM."""
        evidence = []
        max_confidence = 0.0
        
        try:
            recent_text = await self._extract_chat_text(region)
            if not recent_text:
                return DetectionResult(detection_type=DetectionType.CHAT, detected=False, confidence=0.0)
            
            # Lista de comandos suspeitos
            suspicious_commands = [
                "/goto", "/tp", "/teleport", "/kick", "/ban", "/mute", 
                "/invisible", "/god", "/vanish", "!goto", "!tp"
            ]
            
            text_lower = recent_text.lower()
            found_commands = []
            
            for command in suspicious_commands:
                if command in text_lower:
                    found_commands.append(command)
            
            if found_commands:
                confidence = 0.8
                evidence.append(Evidence(
                    type="suspicious_commands",
                    description=f"Suspicious commands detected: {', '.join(found_commands[:3])}",
                    confidence=confidence,
                    data={
                        "commands_found": found_commands,
                        "text_sample": recent_text[:100]
                    }
                ))
                max_confidence = confidence
                
        except Exception as e:
            self.logger.error(f"Error in suspicious command detection: {e}")
        
        return DetectionResult(
            detection_type=DetectionType.CHAT,
            detected=max_confidence > 0.5,
            confidence=max_confidence,
            evidence=evidence,
            region=region.name
        )
    
    async def detect_bot_questions(self, region: DetectionRegion) -> DetectionResult:
        """Detecta perguntas sobre bot/macro."""
        evidence = []
        max_confidence = 0.0
        
        try:
            recent_text = await self._extract_chat_text(region)
            if not recent_text:
                return DetectionResult(detection_type=DetectionType.CHAT, detected=False, confidence=0.0)
            
            # Analisar contra perfil de GM
            chat_analysis = self.gm_profile.evaluate_chat_message(recent_text)
            
            if chat_analysis.get("bot_questions"):
                confidence = 0.75
                evidence.append(Evidence(
                    type="bot_questions",
                    description=f"Bot-related questions detected",
                    confidence=confidence,
                    data={
                        "questions_found": chat_analysis["bot_questions"],
                        "text_sample": recent_text[:100]
                    }
                ))
                max_confidence = confidence
            
            # Verificar padrões adicionais
            text_lower = recent_text.lower()
            bot_indicators = ["bot", "macro", "auto", "afk", "script", "programa"]
            question_indicators = ["?", "responde", "está aí", "ta ai"]
            
            has_bot_word = any(word in text_lower for word in bot_indicators)
            has_question = any(word in text_lower for word in question_indicators)
            
            if has_bot_word and has_question:
                confidence = 0.7
                evidence.append(Evidence(
                    type="bot_investigation",
                    description="Possible bot investigation detected",
                    confidence=confidence,
                    data={"text_sample": recent_text[:100]}
                ))
                max_confidence = max(max_confidence, confidence)
                
        except Exception as e:
            self.logger.error(f"Error in bot question detection: {e}")
        
        return DetectionResult(
            detection_type=DetectionType.CHAT,
            detected=max_confidence > 0.5,
            confidence=max_confidence,
            evidence=evidence,
            region=region.name
        )
    
    def get_recent_messages(self, seconds_back: int = 30) -> List[str]:
        """Obtém mensagens recentes do chat."""
        cutoff_time = datetime.now().timestamp() - seconds_back
        recent = [
            msg["text"] for msg in self._message_history 
            if msg["timestamp"] >= cutoff_time
        ]
        return recent
    
    def clear_message_history(self) -> None:
        """Limpa histórico de mensagens."""
        self._message_history.clear()
        self.logger.info("Chat message history cleared")
    
    def _add_to_history(self, text: str, region_name: str) -> None:
        """Adiciona texto ao histórico."""
        entry = {
            "text": text,
            "region": region_name,
            "timestamp": datetime.now().timestamp()
        }
        
        self._message_history.append(entry)
        
        # Limitar tamanho do histórico
        max_history = self._current_config["max_history"]
        if len(self._message_history) > max_history:
            self._message_history = self._message_history[-max_history:]
    
    def update_config(self, config: Dict[str, Any]) -> None:
        """Atualiza configuração do detector."""
        self.config.update(config)
        self._apply_config()
        self.logger.info("Chat detector configuration updated")
    
    def cleanup(self) -> None:
        """Limpa recursos do detector."""
        self.clear_message_history()
        self.logger.info("Chat detector cleanup completed")