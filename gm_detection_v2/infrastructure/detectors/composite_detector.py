"""
Composite Detector
==================

Detector que combina múltiplos detectores para uma análise completa.
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any, Union
from datetime import datetime

from gm_detection_v2.core.entities.detection_result import DetectionResult, Evidence, DetectionType
from gm_detection_v2.core.entities.detection_area import DetectionRegion
from gm_detection_v2.core.entities.gm_profile import GMProfile
from gm_detection_v2.core.interfaces.detectors import (
    ICompositeDetector, IChatDetector, IVisualDetector, 
    IBehaviorDetector, IItemDetector
)
from gm_detection_v2.core.interfaces.services import ICacheService


class CompositeDetectorV2(ICompositeDetector):
    """Detector composto que coordena múltiplos detectores."""
    
    def __init__(self,
                 chat_detector: Optional[IChatDetector] = None,
                 visual_detector: Optional[IVisualDetector] = None,
                 behavior_detector: Optional[IBehaviorDetector] = None,
                 item_detector: Optional[IItemDetector] = None,
                 cache_service: Optional[ICacheService] = None,
                 gm_profile: Optional[GMProfile] = None,
                 config: Optional[Dict[str, Any]] = None):
        
        self.chat_detector = chat_detector
        self.visual_detector = visual_detector
        self.behavior_detector = behavior_detector
        self.item_detector = item_detector
        self.cache_service = cache_service
        self.gm_profile = gm_profile or GMProfile(name="default")
        self.config = config or {}
        
        self.logger = logging.getLogger(f"{__name__}.CompositeDetectorV2")
        self._enabled = True
        
        # Histórico de detecções para análise
        self._detection_history = []
        self._last_full_analysis = 0
        
        # Configurações padrão
        self._default_config = {
            "full_analysis_interval": 10.0,  # Segundos entre análises completas
            "parallel_detection": True,  # Executar detectores em paralelo
            "correlation_analysis": True,  # Analisar correlações entre detectores
            "confidence_weights": {  # Pesos para cada tipo de detector
                "chat": 1.0,
                "visual": 0.9,
                "behavior": 0.8,
                "item": 0.85
            },
            "minimum_confidence_threshold": 0.6,
            "correlation_boost": 0.2,  # Boost quando múltiplos detectores concordam
            "enabled_detectors": {
                "chat": True,
                "visual": True,
                "behavior": True,
                "item": True
            }
        }
        
        self._apply_config()
    
    def _apply_config(self) -> None:
        """Aplica configuração mesclando com padrões."""
        self._current_config = {**self._default_config, **self.config}
    
    def get_name(self) -> str:
        return "composite_detector_v2"
    
    def is_enabled(self) -> bool:
        return self._enabled
    
    async def detect(self, region: Optional[DetectionRegion] = None) -> DetectionResult:
        """Executa detecção usando todos os detectores disponíveis."""
        try:
            current_time = time.time()
            
            # Verificar se é hora de fazer análise completa
            if current_time - self._last_full_analysis < self._current_config["full_analysis_interval"]:
                # Executar apenas detecção rápida
                return await self._quick_detection(region)
            
            self._last_full_analysis = current_time
            
            # Executar análise completa
            return await self._full_detection(region)
            
        except Exception as e:
            self.logger.error(f"Error in composite detection: {e}")
            return DetectionResult(
                detection_type=DetectionType.COMPOSITE,
                detected=False,
                confidence=0.0,
                evidence=[Evidence(
                    type="error",
                    description=f"Composite detection error: {str(e)}",
                    confidence=0.0
                )],
                region=region.name if region else None
            )
    
    async def _quick_detection(self, region: Optional[DetectionRegion]) -> DetectionResult:
        """Executa detecção rápida com apenas alguns detectores."""
        all_evidence = []
        max_confidence = 0.0
        detectors_used = []
        
        # Usar apenas chat detector para detecção rápida (mais eficiente)
        if (self.chat_detector and 
            self._current_config["enabled_detectors"]["chat"] and 
            self.chat_detector.is_enabled()):
            
            chat_result = await self.chat_detector.detect(region)
            if chat_result.evidence:
                # Aplicar peso do detector
                weight = self._current_config["confidence_weights"]["chat"]
                weighted_evidence = self._apply_weight_to_evidence(chat_result.evidence, weight)
                all_evidence.extend(weighted_evidence)
                max_confidence = max(max_confidence, chat_result.confidence * weight)
                detectors_used.append("chat")
        
        return DetectionResult(
            detection_type=DetectionType.COMPOSITE,
            detected=max_confidence > self._current_config["minimum_confidence_threshold"],
            confidence=max_confidence,
            evidence=all_evidence,
            metadata={
                "detection_mode": "quick",
                "detectors_used": detectors_used,
                "analysis_time": time.time()
            },
            region=region.name if region else None
        )
    
    async def _full_detection(self, region: Optional[DetectionRegion]) -> DetectionResult:
        """Executa detecção completa com todos os detectores."""
        all_evidence = []
        detection_results = {}
        detectors_used = []
        
        # Preparar tarefas de detecção
        detection_tasks = []
        
        # Chat detector
        if (self.chat_detector and 
            self._current_config["enabled_detectors"]["chat"] and 
            self.chat_detector.is_enabled()):
            detection_tasks.append(("chat", self.chat_detector.detect(region)))
            detectors_used.append("chat")
        
        # Visual detector
        if (self.visual_detector and 
            self._current_config["enabled_detectors"]["visual"] and 
            self.visual_detector.is_enabled()):
            detection_tasks.append(("visual", self.visual_detector.detect(region)))
            detectors_used.append("visual")
        
        # Behavior detector
        if (self.behavior_detector and 
            self._current_config["enabled_detectors"]["behavior"] and 
            self.behavior_detector.is_enabled()):
            detection_tasks.append(("behavior", self.behavior_detector.detect(region)))
            detectors_used.append("behavior")
        
        # Item detector
        if (self.item_detector and 
            self._current_config["enabled_detectors"]["item"] and 
            self.item_detector.is_enabled()):
            detection_tasks.append(("item", self.item_detector.detect(region)))
            detectors_used.append("item")
        
        # Executar detectores
        if self._current_config["parallel_detection"]:
            # Execução paralela
            results = await asyncio.gather(*[task[1] for task in detection_tasks], return_exceptions=True)
            
            for i, (detector_name, _) in enumerate(detection_tasks):
                result = results[i]
                if isinstance(result, Exception):
                    self.logger.error(f"Error in {detector_name} detector: {result}")
                    continue
                detection_results[detector_name] = result
        else:
            # Execução sequencial
            for detector_name, task in detection_tasks:
                try:
                    result = await task
                    detection_results[detector_name] = result
                except Exception as e:
                    self.logger.error(f"Error in {detector_name} detector: {e}")
        
        # Processar resultados e aplicar pesos
        weighted_confidences = []
        
        for detector_name, result in detection_results.items():
            if result.evidence:
                weight = self._current_config["confidence_weights"].get(detector_name, 1.0)
                weighted_evidence = self._apply_weight_to_evidence(result.evidence, weight)
                all_evidence.extend(weighted_evidence)
                weighted_confidences.append(result.confidence * weight)
        
        # Calcular confiança final
        if weighted_confidences:
            base_confidence = max(weighted_confidences)
            
            # Aplicar boost de correlação se múltiplos detectores concordam
            if self._current_config["correlation_analysis"] and len(detection_results) > 1:
                correlation_boost = self._calculate_correlation_boost(detection_results)
                final_confidence = min(1.0, base_confidence + correlation_boost)
            else:
                final_confidence = base_confidence
        else:
            final_confidence = 0.0
        
        # Armazenar no histórico
        detection_record = {
            "timestamp": time.time(),
            "detectors_used": detectors_used,
            "results": {name: {"detected": r.detected, "confidence": r.confidence, "evidence_count": len(r.evidence)} 
                       for name, r in detection_results.items()},
            "final_confidence": final_confidence,
            "detected": final_confidence > self._current_config["minimum_confidence_threshold"]
        }
        self._detection_history.append(detection_record)
        
        # Manter apenas últimos 100 registros
        if len(self._detection_history) > 100:
            self._detection_history.pop(0)
        
        return DetectionResult(
            detection_type=DetectionType.COMPOSITE,
            detected=final_confidence > self._current_config["minimum_confidence_threshold"],
            confidence=final_confidence,
            evidence=all_evidence,
            metadata={
                "detection_mode": "full",
                "detectors_used": detectors_used,
                "individual_results": {name: {"confidence": r.confidence, "detected": r.detected} 
                                     for name, r in detection_results.items()},
                "correlation_analysis": self._current_config["correlation_analysis"],
                "analysis_time": time.time(),
                "history_size": len(self._detection_history)
            },
            region=region.name if region else None
        )
    
    def _apply_weight_to_evidence(self, evidence_list: List[Evidence], weight: float) -> List[Evidence]:
        """Aplica peso às evidências."""
        weighted_evidence = []
        
        for evidence in evidence_list:
            # Criar nova evidência com confiança ajustada
            weighted_evidence.append(Evidence(
                type=evidence.type,
                description=f"[Weighted {weight:.1f}x] {evidence.description}",
                confidence=evidence.confidence * weight,
                data=evidence.data,
                timestamp=evidence.timestamp
            ))
        
        return weighted_evidence
    
    def _calculate_correlation_boost(self, detection_results: Dict[str, DetectionResult]) -> float:
        """Calcula boost baseado na correlação entre detectores."""
        detected_count = sum(1 for result in detection_results.values() if result.detected)
        total_detectors = len(detection_results)
        
        if detected_count <= 1:
            return 0.0
        
        # Boost proporcional ao número de detectores que concordam
        correlation_ratio = detected_count / total_detectors
        max_boost = self._current_config["correlation_boost"]
        
        return max_boost * correlation_ratio
    
    async def analyze_detection_patterns(self) -> Dict[str, Any]:
        """Analisa padrões nas detecções históricas."""
        if len(self._detection_history) < 5:
            return {"analysis": "insufficient_data", "sample_size": len(self._detection_history)}
        
        try:
            recent_detections = self._detection_history[-20:]  # Últimas 20 detecções
            
            # Estatísticas básicas
            total_detections = len(recent_detections)
            positive_detections = sum(1 for d in recent_detections if d["detected"])
            avg_confidence = sum(d["final_confidence"] for d in recent_detections) / total_detections
            
            # Análise por detector
            detector_stats = {}
            for detector_name in ["chat", "visual", "behavior", "item"]:
                detector_detections = [d for d in recent_detections if detector_name in d["detectors_used"]]
                if detector_detections:
                    detector_positive = sum(1 for d in detector_detections 
                                          if d["results"].get(detector_name, {}).get("detected", False))
                    detector_stats[detector_name] = {
                        "total": len(detector_detections),
                        "positive": detector_positive,
                        "detection_rate": detector_positive / len(detector_detections),
                        "avg_confidence": sum(d["results"].get(detector_name, {}).get("confidence", 0) 
                                            for d in detector_detections) / len(detector_detections)
                    }
            
            # Tendências temporais
            current_time = time.time()
            recent_trend = sum(1 for d in recent_detections[-5:] if d["detected"])  # Últimas 5
            older_trend = sum(1 for d in recent_detections[-10:-5] if d["detected"])  # 5 anteriores
            
            trend_direction = "stable"
            if recent_trend > older_trend * 1.5:
                trend_direction = "increasing"
            elif recent_trend < older_trend * 0.5:
                trend_direction = "decreasing"
            
            return {
                "analysis": "complete",
                "sample_size": total_detections,
                "detection_rate": positive_detections / total_detections,
                "avg_confidence": avg_confidence,
                "detector_stats": detector_stats,
                "trend": {
                    "direction": trend_direction,
                    "recent_detections": recent_trend,
                    "older_detections": older_trend
                },
                "analysis_timestamp": current_time
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing detection patterns: {e}")
            return {"analysis": "error", "error": str(e)}
    
    def add_detector(self, detector_type: str, detector: Union[IChatDetector, IVisualDetector, IBehaviorDetector, IItemDetector]) -> None:
        """Adiciona um detector ao sistema composto."""
        if detector_type == "chat" and hasattr(detector, 'detect'):
            self.chat_detector = detector
        elif detector_type == "visual" and hasattr(detector, 'detect'):
            self.visual_detector = detector
        elif detector_type == "behavior" and hasattr(detector, 'detect'):
            self.behavior_detector = detector
        elif detector_type == "item" and hasattr(detector, 'detect'):
            self.item_detector = detector
        else:
            raise ValueError(f"Invalid detector type: {detector_type}")
        
        self.logger.info(f"Added {detector_type} detector to composite system")
    
    def remove_detector(self, detector_type: str) -> None:
        """Remove um detector do sistema."""
        if detector_type == "chat":
            self.chat_detector = None
        elif detector_type == "visual":
            self.visual_detector = None
        elif detector_type == "behavior":
            self.behavior_detector = None
        elif detector_type == "item":
            self.item_detector = None
        else:
            raise ValueError(f"Invalid detector type: {detector_type}")
        
        self.logger.info(f"Removed {detector_type} detector from composite system")
    
    def get_detector_status(self) -> Dict[str, Dict[str, Any]]:
        """Retorna status de todos os detectores."""
        status = {}
        
        detectors = {
            "chat": self.chat_detector,
            "visual": self.visual_detector,
            "behavior": self.behavior_detector,
            "item": self.item_detector
        }
        
        for name, detector in detectors.items():
            if detector:
                status[name] = {
                    "available": True,
                    "enabled": detector.is_enabled(),
                    "name": detector.get_name(),
                    "weight": self._current_config["confidence_weights"].get(name, 1.0)
                }
            else:
                status[name] = {
                    "available": False,
                    "enabled": False,
                    "name": None,
                    "weight": 0.0
                }
        
        return status
    
    def update_config(self, config: Dict[str, Any]) -> None:
        """Atualiza configuração do detector composto."""
        self.config.update(config)
        self._apply_config()
        self.logger.info("Composite detector configuration updated")
    
    def get_detection_history(self) -> List[Dict[str, Any]]:
        """Retorna histórico de detecções."""
        return self._detection_history.copy()
    
    def cleanup(self) -> None:
        """Limpa recursos do detector."""
        self._detection_history.clear()
        
        # Limpar detectores individuais se eles suportam cleanup
        for detector in [self.chat_detector, self.visual_detector, self.behavior_detector, self.item_detector]:
            if detector and hasattr(detector, 'cleanup'):
                try:
                    detector.cleanup()
                except Exception as e:
                    self.logger.error(f"Error cleaning up detector: {e}")
        
        self.logger.info("Composite detector cleanup completed")