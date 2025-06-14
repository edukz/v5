"""
Detection Result Entities
========================

Entidades para representar resultados de detecção de GM.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Union
import uuid


class DetectionType(Enum):
    """Tipos de detecção de GM."""
    VISUAL = "visual"
    CHAT = "chat"
    BEHAVIOR = "behavior"
    ITEM = "item"
    COMBINED = "combined"


class ConfidenceLevel(Enum):
    """Níveis de confiança."""
    VERY_LOW = 0.2
    LOW = 0.4
    MEDIUM = 0.6
    HIGH = 0.8
    VERY_HIGH = 0.95


@dataclass(frozen=True)
class Evidence:
    """Evidência de detecção de GM."""
    type: str
    description: str
    confidence: float
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Confidence must be between 0.0 and 1.0")


@dataclass(frozen=True)
class DetectionResult:
    """Resultado de uma detecção de GM."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    detection_type: DetectionType = DetectionType.VISUAL
    detected: bool = False
    confidence: float = 0.0
    evidence: List[Evidence] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    region: Optional[str] = None
    
    def __post_init__(self):
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Confidence must be between 0.0 and 1.0")
    
    @property
    def confidence_level(self) -> ConfidenceLevel:
        """Retorna nível de confiança categorizado."""
        if self.confidence >= 0.9:
            return ConfidenceLevel.VERY_HIGH
        elif self.confidence >= 0.7:
            return ConfidenceLevel.HIGH
        elif self.confidence >= 0.5:
            return ConfidenceLevel.MEDIUM
        elif self.confidence >= 0.3:
            return ConfidenceLevel.LOW
        else:
            return ConfidenceLevel.VERY_LOW
    
    @property
    def primary_evidence(self) -> Optional[Evidence]:
        """Retorna a evidência com maior confiança."""
        if not self.evidence:
            return None
        return max(self.evidence, key=lambda e: e.confidence)
    
    def add_evidence(self, evidence: Evidence) -> 'DetectionResult':
        """Adiciona nova evidência (retorna nova instância)."""
        new_evidence = list(self.evidence) + [evidence]
        new_confidence = max(self.confidence, evidence.confidence)
        
        return DetectionResult(
            id=self.id,
            detection_type=self.detection_type,
            detected=self.detected or evidence.confidence > 0.5,
            confidence=new_confidence,
            evidence=new_evidence,
            metadata=self.metadata.copy(),
            timestamp=self.timestamp,
            region=self.region
        )
    
    def merge_with(self, other: 'DetectionResult') -> 'DetectionResult':
        """Combina com outro resultado de detecção."""
        combined_evidence = list(self.evidence) + list(other.evidence)
        combined_confidence = max(self.confidence, other.confidence)
        combined_metadata = {**self.metadata, **other.metadata}
        
        return DetectionResult(
            id=f"{self.id}+{other.id}",
            detection_type=DetectionType.COMBINED,
            detected=self.detected or other.detected,
            confidence=combined_confidence,
            evidence=combined_evidence,
            metadata=combined_metadata,
            timestamp=min(self.timestamp, other.timestamp),
            region=self.region or other.region
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário para serialização."""
        return {
            "id": self.id,
            "detection_type": self.detection_type.value,
            "detected": self.detected,
            "confidence": self.confidence,
            "confidence_level": self.confidence_level.name,
            "evidence": [{
                "type": e.type,
                "description": e.description,
                "confidence": e.confidence,
                "data": e.data,
                "timestamp": e.timestamp.isoformat()
            } for e in self.evidence],
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat(),
            "region": self.region
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DetectionResult':
        """Cria instância a partir de dicionário."""
        evidence = [
            Evidence(
                type=e["type"],
                description=e["description"],
                confidence=e["confidence"],
                data=e["data"],
                timestamp=datetime.fromisoformat(e["timestamp"])
            )
            for e in data.get("evidence", [])
        ]
        
        return cls(
            id=data["id"],
            detection_type=DetectionType(data["detection_type"]),
            detected=data["detected"],
            confidence=data["confidence"],
            evidence=evidence,
            metadata=data["metadata"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            region=data.get("region")
        )


@dataclass(frozen=True)
class DetectionSession:
    """Sessão de detecção com múltiplos resultados."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    results: List[DetectionResult] = field(default_factory=list)
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None
    
    @property
    def is_active(self) -> bool:
        """Verifica se a sessão está ativa."""
        return self.ended_at is None
    
    @property
    def total_detections(self) -> int:
        """Número total de detecções."""
        return len([r for r in self.results if r.detected])
    
    @property
    def highest_confidence(self) -> float:
        """Maior confiança detectada na sessão."""
        if not self.results:
            return 0.0
        return max(r.confidence for r in self.results)
    
    @property
    def detection_types_seen(self) -> List[DetectionType]:
        """Tipos de detecção vistos nesta sessão."""
        return list(set(r.detection_type for r in self.results if r.detected))
    
    def add_result(self, result: DetectionResult) -> 'DetectionSession':
        """Adiciona resultado à sessão."""
        new_results = list(self.results) + [result]
        return DetectionSession(
            id=self.id,
            results=new_results,
            started_at=self.started_at,
            ended_at=self.ended_at
        )
    
    def close_session(self) -> 'DetectionSession':
        """Fecha a sessão."""
        return DetectionSession(
            id=self.id,
            results=self.results,
            started_at=self.started_at,
            ended_at=datetime.now()
        )
