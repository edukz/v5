"""
GM Profile Entities
==================

Entidades para representar perfis e comportamentos de GM.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Pattern
import re
import uuid


class GMBehaviorType(Enum):
    """Tipos de comportamento de GM."""
    TELEPORT = "teleport"
    SPEED_HACK = "speed_hack"
    WALL_WALK = "wall_walk"
    INVISIBILITY = "invisibility"
    FOLLOWING = "following"
    SURVEILLANCE = "surveillance"
    QUESTIONING = "questioning"


class GMVisualIndicator(Enum):
    """Indicadores visuais de GM."""
    COLORED_NAME = "colored_name"
    SPECIAL_OUTFIT = "special_outfit"
    AURA_EFFECT = "aura_effect"
    PARTICLES = "particles"
    BRIGHT_COLORS = "bright_colors"
    UNIQUE_SPRITE = "unique_sprite"


@dataclass(frozen=True)
class ColorPattern:
    """Padrão de cor para detecção."""
    name: str
    rgb_values: List[tuple]  # Lista de tuplas (R, G, B)
    tolerance: int = 20
    
    def matches_color(self, rgb: tuple) -> bool:
        """Verifica se uma cor corresponde ao padrão."""
        r, g, b = rgb
        for target_r, target_g, target_b in self.rgb_values:
            if (abs(r - target_r) <= self.tolerance and
                abs(g - target_g) <= self.tolerance and
                abs(b - target_b) <= self.tolerance):
                return True
        return False


@dataclass(frozen=True)
class ChatPattern:
    """Padrão de chat para detecção."""
    pattern: str
    regex: Pattern = field(init=False)
    case_sensitive: bool = False
    whole_word: bool = False
    
    def __post_init__(self):
        flags = 0 if self.case_sensitive else re.IGNORECASE
        pattern = self.pattern
        
        if self.whole_word:
            pattern = rf"\b{re.escape(pattern)}\b"
        
        object.__setattr__(self, 'regex', re.compile(pattern, flags))
    
    def matches(self, text: str) -> bool:
        """Verifica se o texto corresponde ao padrão."""
        return bool(self.regex.search(text))
    
    def find_matches(self, text: str) -> List[str]:
        """Encontra todas as correspondências no texto."""
        return self.regex.findall(text)


@dataclass(frozen=True)
class BehaviorSignature:
    """Assinatura comportamental de GM."""
    behavior_type: GMBehaviorType
    threshold_value: float
    time_window: timedelta
    description: str
    confidence_weight: float = 1.0
    
    def evaluate(self, observed_value: float, time_elapsed: timedelta) -> float:
        """Avalia se o comportamento observado corresponde à assinatura."""
        if time_elapsed > self.time_window:
            return 0.0
        
        if observed_value >= self.threshold_value:
            # Calcular confiança baseada na diferença do threshold
            excess_ratio = observed_value / self.threshold_value
            base_confidence = min(1.0, excess_ratio)
            return base_confidence * self.confidence_weight
        
        return 0.0


@dataclass
class GMProfile:
    """Perfil completo de detecção de GM."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    
    # Padrões visuais
    color_patterns: List[ColorPattern] = field(default_factory=list)
    visual_indicators: Set[GMVisualIndicator] = field(default_factory=set)
    
    # Padrões de chat
    chat_keywords: List[ChatPattern] = field(default_factory=list)
    command_patterns: List[ChatPattern] = field(default_factory=list)
    bot_question_patterns: List[ChatPattern] = field(default_factory=list)
    
    # Assinaturas comportamentais
    behavior_signatures: List[BehaviorSignature] = field(default_factory=list)
    
    # Configurações
    confidence_threshold: float = 0.7
    enabled: bool = True
    priority: int = 1
    
    def __post_init__(self):
        if not 0.0 <= self.confidence_threshold <= 1.0:
            raise ValueError("Confidence threshold must be between 0.0 and 1.0")
        
        # Adicionar padrões padrão se vazio
        if not self.color_patterns:
            self._add_default_color_patterns()
        
        if not self.chat_keywords:
            self._add_default_chat_patterns()
        
        if not self.behavior_signatures:
            self._add_default_behavior_signatures()
    
    def _add_default_color_patterns(self):
        """Adiciona padrões de cor padrão."""
        default_colors = [
            ColorPattern("GM Red", [(255, 0, 0), (220, 20, 20)]),
            ColorPattern("GM Orange", [(255, 165, 0), (255, 140, 0)]),
            ColorPattern("GM Yellow", [(255, 255, 0), (255, 215, 0)]),
            ColorPattern("GM Pink", [(255, 20, 147), (255, 105, 180)]),
            ColorPattern("GM Purple", [(138, 43, 226), (147, 112, 219)])
        ]
        self.color_patterns.extend(default_colors)
    
    def _add_default_chat_patterns(self):
        """Adiciona padrões de chat padrão."""
        # Palavras-chave de GM
        gm_keywords = [
            ChatPattern(r"\[GM\]", whole_word=False),
            ChatPattern(r"\[ADM\]", whole_word=False),
            ChatPattern(r"\[MOD\]", whole_word=False),
            ChatPattern(r"\[STAFF\]", whole_word=False),
            ChatPattern("game master", whole_word=True),
            ChatPattern("gamemaster", whole_word=True),
            ChatPattern("administrator", whole_word=True),
            ChatPattern("moderator", whole_word=True)
        ]
        self.chat_keywords.extend(gm_keywords)
        
        # Comandos suspeitos
        command_patterns = [
            ChatPattern(r"/goto\s+\w+"),
            ChatPattern(r"/teleport\s+\w+"),
            ChatPattern(r"/tp\s+\w+"),
            ChatPattern(r"/kick\s+\w+"),
            ChatPattern(r"/ban\s+\w+"),
            ChatPattern(r"/mute\s+\w+"),
            ChatPattern(r"/invisible"),
            ChatPattern(r"/god")
        ]
        self.command_patterns.extend(command_patterns)
        
        # Perguntas sobre bot
        bot_patterns = [
            ChatPattern(r"(está|esta|tá|ta)\s+(usando|com)\s+(bot|macro|auto)"),
            ChatPattern(r"(é|e)\s+(bot|macro|player)"),
            ChatPattern(r"responde\s+(aí|ai|se|pra)"),
            ChatPattern(r"(vc|você|voce|tu)\s+(está|esta|tá|ta)\s+(aí|ai|jogando)")
        ]
        self.bot_question_patterns.extend(bot_patterns)
    
    def _add_default_behavior_signatures(self):
        """Adiciona assinaturas comportamentais padrão."""
        default_behaviors = [
            BehaviorSignature(
                GMBehaviorType.TELEPORT,
                threshold_value=10.0,  # 10+ tiles em movimento instantâneo
                time_window=timedelta(seconds=1),
                description="Teleporte detectado",
                confidence_weight=0.9
            ),
            BehaviorSignature(
                GMBehaviorType.SPEED_HACK,
                threshold_value=8.0,  # 8+ tiles por segundo
                time_window=timedelta(seconds=5),
                description="Velocidade anormal detectada",
                confidence_weight=0.8
            ),
            BehaviorSignature(
                GMBehaviorType.FOLLOWING,
                threshold_value=30.0,  # 30+ segundos seguindo
                time_window=timedelta(minutes=2),
                description="Seguimento persistente detectado",
                confidence_weight=0.7
            )
        ]
        self.behavior_signatures.extend(default_behaviors)
    
    def evaluate_color(self, rgb: tuple) -> Optional[ColorPattern]:
        """Avalia se uma cor corresponde a algum padrão de GM."""
        for pattern in self.color_patterns:
            if pattern.matches_color(rgb):
                return pattern
        return None
    
    def evaluate_chat_message(self, message: str) -> Dict[str, List[str]]:
        """Avalia mensagem de chat contra todos os padrões."""
        results = {
            "keywords": [],
            "commands": [],
            "bot_questions": []
        }
        
        # Verificar palavras-chave
        for pattern in self.chat_keywords:
            if pattern.matches(message):
                results["keywords"].extend(pattern.find_matches(message))
        
        # Verificar comandos
        for pattern in self.command_patterns:
            if pattern.matches(message):
                results["commands"].extend(pattern.find_matches(message))
        
        # Verificar perguntas sobre bot
        for pattern in self.bot_question_patterns:
            if pattern.matches(message):
                results["bot_questions"].extend(pattern.find_matches(message))
        
        return results
    
    def evaluate_behavior(self, behavior_type: GMBehaviorType, 
                         observed_value: float, 
                         time_elapsed: timedelta) -> float:
        """Avalia comportamento observado."""
        max_confidence = 0.0
        
        for signature in self.behavior_signatures:
            if signature.behavior_type == behavior_type:
                confidence = signature.evaluate(observed_value, time_elapsed)
                max_confidence = max(max_confidence, confidence)
        
        return max_confidence
    
    def add_color_pattern(self, pattern: ColorPattern) -> 'GMProfile':
        """Adiciona novo padrão de cor."""
        new_patterns = list(self.color_patterns) + [pattern]
        return self._update_field("color_patterns", new_patterns)
    
    def add_chat_pattern(self, pattern: ChatPattern, pattern_type: str = "keywords") -> 'GMProfile':
        """Adiciona novo padrão de chat."""
        if pattern_type == "keywords":
            new_patterns = list(self.chat_keywords) + [pattern]
            return self._update_field("chat_keywords", new_patterns)
        elif pattern_type == "commands":
            new_patterns = list(self.command_patterns) + [pattern]
            return self._update_field("command_patterns", new_patterns)
        elif pattern_type == "bot_questions":
            new_patterns = list(self.bot_question_patterns) + [pattern]
            return self._update_field("bot_question_patterns", new_patterns)
        else:
            raise ValueError(f"Unknown pattern type: {pattern_type}")
    
    def add_behavior_signature(self, signature: BehaviorSignature) -> 'GMProfile':
        """Adiciona nova assinatura comportamental."""
        new_signatures = list(self.behavior_signatures) + [signature]
        return self._update_field("behavior_signatures", new_signatures)
    
    def _update_field(self, field_name: str, new_value: Any) -> 'GMProfile':
        """Helper para atualizar campo específico."""
        kwargs = {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at,
            "color_patterns": self.color_patterns,
            "visual_indicators": self.visual_indicators,
            "chat_keywords": self.chat_keywords,
            "command_patterns": self.command_patterns,
            "bot_question_patterns": self.bot_question_patterns,
            "behavior_signatures": self.behavior_signatures,
            "confidence_threshold": self.confidence_threshold,
            "enabled": self.enabled,
            "priority": self.priority
        }
        kwargs[field_name] = new_value
        return GMProfile(**kwargs)
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário para serialização."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
            "color_patterns": [
                {
                    "name": cp.name,
                    "rgb_values": cp.rgb_values,
                    "tolerance": cp.tolerance
                }
                for cp in self.color_patterns
            ],
            "visual_indicators": [vi.value for vi in self.visual_indicators],
            "chat_keywords": [{
                "pattern": ck.pattern,
                "case_sensitive": ck.case_sensitive,
                "whole_word": ck.whole_word
            } for ck in self.chat_keywords],
            "confidence_threshold": self.confidence_threshold,
            "enabled": self.enabled,
            "priority": self.priority
        }
