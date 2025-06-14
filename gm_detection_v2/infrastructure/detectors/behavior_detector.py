"""
Behavior Detector
=================

Detector para padrões comportamentais suspeitos de GM.
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any
from collections import deque, defaultdict
from datetime import datetime, timedelta

from gm_detection_v2.core.entities.detection_result import DetectionResult, Evidence, DetectionType
from gm_detection_v2.core.entities.detection_area import DetectionRegion
from gm_detection_v2.core.entities.gm_profile import GMProfile
from gm_detection_v2.core.interfaces.detectors import IBehaviorDetector
from gm_detection_v2.core.interfaces.services import ICacheService


class BehaviorDetectorV2(IBehaviorDetector):
    """Detector de comportamentos suspeitos de GM."""
    
    def __init__(self,
                 cache_service: Optional[ICacheService] = None,
                 gm_profile: Optional[GMProfile] = None,
                 config: Optional[Dict[str, Any]] = None):
        
        self.cache_service = cache_service
        self.gm_profile = gm_profile or GMProfile(name="default")
        self.config = config or {}
        
        self.logger = logging.getLogger(f"{__name__}.BehaviorDetectorV2")
        self._enabled = True
        
        # Histórico de comportamentos para análise
        self._movement_history = deque(maxlen=100)
        self._action_history = deque(maxlen=50)
        self._teleport_history = deque(maxlen=20)
        self._speed_history = deque(maxlen=30)
        
        # Contadores de comportamentos suspeitos
        self._suspicious_counters = defaultdict(int)
        self._last_analysis_time = time.time()
        
        # Configurações padrão
        self._default_config = {
            "analysis_interval": 5.0,  # Segundos entre análises
            "max_speed_threshold": 1000,  # Velocidade máxima normal
            "teleport_distance_threshold": 500,  # Distância mínima para considerar teleporte
            "suspicious_action_limit": 5,  # Ações suspeitas por minuto
            "pattern_detection_enabled": True,
            "speed_monitoring_enabled": True,
            "teleport_detection_enabled": True,
            "impossible_actions_detection": True
        }
        
        self._apply_config()
    
    def _apply_config(self) -> None:
        """Aplica configuração mesclando com padrões."""
        self._current_config = {**self._default_config, **self.config}
    
    def get_name(self) -> str:
        return "behavior_detector_v2"
    
    def is_enabled(self) -> bool:
        return self._enabled
    
    async def detect(self, region: Optional[DetectionRegion] = None) -> DetectionResult:
        """Executa detecção de comportamentos suspeitos."""
        try:
            current_time = time.time()
            
            # Verificar se é hora de fazer análise
            if current_time - self._last_analysis_time < self._current_config["analysis_interval"]:
                return DetectionResult(
                    detection_type=DetectionType.BEHAVIOR,
                    detected=False,
                    confidence=0.0,
                    evidence=[]
                )
            
            self._last_analysis_time = current_time
            
            all_evidence = []
            max_confidence = 0.0
            
            # Analisar diferentes aspectos do comportamento
            if self._current_config["speed_monitoring_enabled"]:
                speed_evidence = await self._analyze_speed_patterns()
                if speed_evidence:
                    all_evidence.extend(speed_evidence)
                    max_confidence = max(max_confidence, max(e.confidence for e in speed_evidence))
            
            if self._current_config["teleport_detection_enabled"]:
                teleport_evidence = await self._analyze_teleport_patterns()
                if teleport_evidence:
                    all_evidence.extend(teleport_evidence)
                    max_confidence = max(max_confidence, max(e.confidence for e in teleport_evidence))
            
            if self._current_config["impossible_actions_detection"]:
                impossible_evidence = await self._analyze_impossible_actions()
                if impossible_evidence:
                    all_evidence.extend(impossible_evidence)
                    max_confidence = max(max_confidence, max(e.confidence for e in impossible_evidence))
            
            if self._current_config["pattern_detection_enabled"]:
                pattern_evidence = await self._analyze_behavioral_patterns()
                if pattern_evidence:
                    all_evidence.extend(pattern_evidence)
                    max_confidence = max(max_confidence, max(e.confidence for e in pattern_evidence))
            
            # Análise de frequência de ações suspeitas
            frequency_evidence = await self._analyze_action_frequency()
            if frequency_evidence:
                all_evidence.extend(frequency_evidence)
                max_confidence = max(max_confidence, max(e.confidence for e in frequency_evidence))
            
            # Compilar resultado final
            detected = max_confidence > 0.6
            
            return DetectionResult(
                detection_type=DetectionType.BEHAVIOR,
                detected=detected,
                confidence=max_confidence,
                evidence=all_evidence,
                metadata={
                    "analysis_time": current_time,
                    "movement_samples": len(self._movement_history),
                    "action_samples": len(self._action_history),
                    "teleport_samples": len(self._teleport_history),
                    "suspicious_counters": dict(self._suspicious_counters)
                },
                region=region.name if region else None
            )
            
        except Exception as e:
            self.logger.error(f"Error in behavior detection: {e}")
            return DetectionResult(
                detection_type=DetectionType.BEHAVIOR,
                detected=False,
                confidence=0.0,
                evidence=[Evidence(
                    type="error",
                    description=f"Behavior detection error: {str(e)}",
                    confidence=0.0
                )],
                region=region.name if region else None
            )
    
    async def _analyze_speed_patterns(self) -> List[Evidence]:
        """Analisa padrões de velocidade suspeitos."""
        evidence = []
        
        if len(self._speed_history) < 3:
            return evidence
        
        try:
            # Calcular velocidades médias recentes
            recent_speeds = list(self._speed_history)[-10:]  # Últimas 10 amostras
            avg_speed = sum(recent_speeds) / len(recent_speeds)
            max_speed = max(recent_speeds)
            
            # Detectar velocidade impossível
            if max_speed > self._current_config["max_speed_threshold"]:
                evidence.append(Evidence(
                    type="impossible_speed",
                    description=f"Impossible movement speed detected: {max_speed:.1f}",
                    confidence=0.9,
                    data={
                        "max_speed": max_speed,
                        "avg_speed": avg_speed,
                        "threshold": self._current_config["max_speed_threshold"]
                    }
                ))
                self._suspicious_counters["impossible_speed"] += 1
            
            # Detectar mudanças súbitas de velocidade
            if len(recent_speeds) >= 5:
                speed_changes = [abs(recent_speeds[i] - recent_speeds[i-1]) for i in range(1, len(recent_speeds))]
                max_change = max(speed_changes) if speed_changes else 0
                
                if max_change > 500:  # Mudança súbita muito grande
                    evidence.append(Evidence(
                        type="sudden_speed_change",
                        description=f"Sudden speed change detected: {max_change:.1f}",
                        confidence=0.7,
                        data={
                            "max_change": max_change,
                            "recent_speeds": recent_speeds
                        }
                    ))
                    self._suspicious_counters["sudden_speed_change"] += 1
            
            # Detectar velocidade constantemente alta
            if avg_speed > self._current_config["max_speed_threshold"] * 0.8:
                evidence.append(Evidence(
                    type="consistently_high_speed",
                    description=f"Consistently high speed: {avg_speed:.1f}",
                    confidence=0.8,
                    data={
                        "avg_speed": avg_speed,
                        "sample_count": len(recent_speeds)
                    }
                ))
                self._suspicious_counters["consistently_high_speed"] += 1
        
        except Exception as e:
            self.logger.error(f"Error analyzing speed patterns: {e}")
        
        return evidence
    
    async def _analyze_teleport_patterns(self) -> List[Evidence]:
        """Analisa padrões de teletransporte."""
        evidence = []
        
        if len(self._teleport_history) < 2:
            return evidence
        
        try:
            # Analisar frequência de teleportes
            recent_teleports = list(self._teleport_history)[-10:]
            current_time = time.time()
            
            # Teleportes nos últimos 60 segundos
            recent_teleports_count = sum(1 for tp_time in recent_teleports if current_time - tp_time < 60)
            
            if recent_teleports_count > 3:  # Mais de 3 teleportes por minuto
                evidence.append(Evidence(
                    type="frequent_teleports",
                    description=f"Frequent teleportation detected: {recent_teleports_count} in 60s",
                    confidence=0.8,
                    data={
                        "teleports_per_minute": recent_teleports_count,
                        "total_teleports": len(self._teleport_history)
                    }
                ))
                self._suspicious_counters["frequent_teleports"] += 1
            
            # Detectar padrão de teleporte repetitivo
            if len(recent_teleports) >= 5:
                # Calcular intervalos entre teleportes
                intervals = [recent_teleports[i] - recent_teleports[i-1] for i in range(1, len(recent_teleports))]
                
                # Verificar se os intervalos são muito regulares (possível bot)
                if len(intervals) >= 3:
                    avg_interval = sum(intervals) / len(intervals)
                    interval_variance = sum((x - avg_interval) ** 2 for x in intervals) / len(intervals)
                    
                    if interval_variance < 1.0 and avg_interval < 10:  # Intervalos muito regulares e curtos
                        evidence.append(Evidence(
                            type="regular_teleport_pattern",
                            description=f"Regular teleport pattern detected (bot-like behavior)",
                            confidence=0.9,
                            data={
                                "avg_interval": avg_interval,
                                "variance": interval_variance,
                                "intervals": intervals
                            }
                        ))
                        self._suspicious_counters["regular_teleport_pattern"] += 1
        
        except Exception as e:
            self.logger.error(f"Error analyzing teleport patterns: {e}")
        
        return evidence
    
    async def _analyze_impossible_actions(self) -> List[Evidence]:
        """Analisa ações impossíveis para jogadores normais."""
        evidence = []
        
        if len(self._action_history) < 3:
            return evidence
        
        try:
            recent_actions = list(self._action_history)[-20:]
            current_time = time.time()
            
            # Lista de ações suspeitas de GM
            gm_actions = [
                "god_mode_activated", "noclip_movement", "unlimited_items",
                "instant_kill", "mass_teleport", "weather_change",
                "time_manipulation", "invisible_mode", "fly_mode"
            ]
            
            # Detectar ações de GM
            gm_action_count = sum(1 for action in recent_actions if any(gm_act in str(action) for gm_act in gm_actions))
            
            if gm_action_count > 0:
                evidence.append(Evidence(
                    type="gm_actions_detected",
                    description=f"GM-specific actions detected: {gm_action_count}",
                    confidence=0.95,
                    data={
                        "gm_actions_count": gm_action_count,
                        "total_actions": len(recent_actions),
                        "detected_actions": [action for action in recent_actions if any(gm_act in str(action) for gm_act in gm_actions)]
                    }
                ))
                self._suspicious_counters["gm_actions"] += gm_action_count
            
            # Detectar ações simultâneas impossíveis
            simultaneous_actions = []
            for i in range(len(recent_actions) - 1):
                action1 = recent_actions[i]
                action2 = recent_actions[i + 1]
                
                # Verificar se são ações que não podem ser simultâneas
                if self._are_actions_incompatible(action1, action2):
                    simultaneous_actions.append((action1, action2))
            
            if simultaneous_actions:
                evidence.append(Evidence(
                    type="impossible_simultaneous_actions",
                    description=f"Impossible simultaneous actions detected: {len(simultaneous_actions)}",
                    confidence=0.8,
                    data={
                        "simultaneous_count": len(simultaneous_actions),
                        "action_pairs": simultaneous_actions
                    }
                ))
                self._suspicious_counters["impossible_actions"] += len(simultaneous_actions)
        
        except Exception as e:
            self.logger.error(f"Error analyzing impossible actions: {e}")
        
        return evidence
    
    def _are_actions_incompatible(self, action1: Any, action2: Any) -> bool:
        """Verifica se duas ações são incompatíveis entre si."""
        # Implementação simplificada - em um sistema real seria mais complexa
        action1_str = str(action1).lower()
        action2_str = str(action2).lower()
        
        incompatible_pairs = [
            ("attack", "heal"),
            ("move_north", "move_south"),
            ("move_east", "move_west"),
            ("cast_spell", "physical_attack"),
            ("use_item", "cast_spell")
        ]
        
        for pair in incompatible_pairs:
            if (pair[0] in action1_str and pair[1] in action2_str) or \
               (pair[1] in action1_str and pair[0] in action2_str):
                return True
        
        return False
    
    async def _analyze_behavioral_patterns(self) -> List[Evidence]:
        """Analisa padrões comportamentais gerais."""
        evidence = []
        
        try:
            current_time = time.time()
            
            # Analisar atividade em horários suspeitos
            hour = datetime.fromtimestamp(current_time).hour
            if 2 <= hour <= 6:  # Madrugada
                activity_level = len(self._action_history)
                if activity_level > 20:  # Muita atividade na madrugada
                    evidence.append(Evidence(
                        type="suspicious_time_activity",
                        description=f"High activity during suspicious hours: {hour}:00",
                        confidence=0.6,
                        data={
                            "hour": hour,
                            "activity_level": activity_level
                        }
                    ))
                    self._suspicious_counters["suspicious_time_activity"] += 1
            
            # Detectar comportamento robótico
            if len(self._movement_history) >= 10:
                # Verificar se os movimentos são muito regulares
                recent_movements = list(self._movement_history)[-10:]
                
                # Calcular variação nos movimentos
                movement_variance = self._calculate_movement_variance(recent_movements)
                
                if movement_variance < 0.1:  # Movimentos muito regulares
                    evidence.append(Evidence(
                        type="robotic_behavior",
                        description="Highly regular movement patterns (bot-like)",
                        confidence=0.7,
                        data={
                            "movement_variance": movement_variance,
                            "sample_size": len(recent_movements)
                        }
                    ))
                    self._suspicious_counters["robotic_behavior"] += 1
        
        except Exception as e:
            self.logger.error(f"Error analyzing behavioral patterns: {e}")
        
        return evidence
    
    def _calculate_movement_variance(self, movements: List[Any]) -> float:
        """Calcula a variância dos movimentos."""
        if len(movements) < 2:
            return 1.0
        
        # Implementação simplificada
        # Em um sistema real, analisaria coordenadas, direções, etc.
        movement_strings = [str(m) for m in movements]
        unique_movements = set(movement_strings)
        
        # Quanto menor a diversidade, menor a variância
        variance = len(unique_movements) / len(movements)
        return variance
    
    async def _analyze_action_frequency(self) -> List[Evidence]:
        """Analisa frequência de ações."""
        evidence = []
        
        try:
            current_time = time.time()
            
            # Contar ações suspeitas por minuto
            suspicious_actions_per_minute = sum(self._suspicious_counters.values())
            
            if suspicious_actions_per_minute > self._current_config["suspicious_action_limit"]:
                evidence.append(Evidence(
                    type="high_suspicious_activity",
                    description=f"High frequency of suspicious actions: {suspicious_actions_per_minute}/min",
                    confidence=0.8,
                    data={
                        "actions_per_minute": suspicious_actions_per_minute,
                        "threshold": self._current_config["suspicious_action_limit"],
                        "counters": dict(self._suspicious_counters)
                    }
                ))
            
            # Reset counters periodicamente
            if current_time % 60 < 5:  # A cada minuto
                self._suspicious_counters.clear()
        
        except Exception as e:
            self.logger.error(f"Error analyzing action frequency: {e}")
        
        return evidence
    
    def record_movement(self, position: Dict[str, float], speed: float, timestamp: Optional[float] = None) -> None:
        """Registra movimento para análise."""
        if timestamp is None:
            timestamp = time.time()
        
        movement_data = {
            "position": position,
            "speed": speed,
            "timestamp": timestamp
        }
        
        self._movement_history.append(movement_data)
        self._speed_history.append(speed)
        
        # Detectar possível teleporte
        if len(self._movement_history) >= 2:
            prev_movement = self._movement_history[-2]
            distance = self._calculate_distance(prev_movement["position"], position)
            time_diff = timestamp - prev_movement["timestamp"]
            
            if time_diff > 0 and distance / time_diff > self._current_config["teleport_distance_threshold"]:
                self._teleport_history.append(timestamp)
    
    def record_action(self, action: str, timestamp: Optional[float] = None) -> None:
        """Registra ação para análise."""
        if timestamp is None:
            timestamp = time.time()
        
        action_data = {
            "action": action,
            "timestamp": timestamp
        }
        
        self._action_history.append(action_data)
    
    def _calculate_distance(self, pos1: Dict[str, float], pos2: Dict[str, float]) -> float:
        """Calcula distância entre duas posições."""
        dx = pos2.get("x", 0) - pos1.get("x", 0)
        dy = pos2.get("y", 0) - pos1.get("y", 0)
        return (dx ** 2 + dy ** 2) ** 0.5
    
    def update_config(self, config: Dict[str, Any]) -> None:
        """Atualiza configuração do detector."""
        self.config.update(config)
        self._apply_config()
        self.logger.info("Behavior detector configuration updated")
    
    async def detect_teleports(self) -> DetectionResult:
        """Detecta teleportes súbitos."""
        try:
            current_time = time.time()
            teleport_threshold = self.config.get("teleport_distance_threshold", 500)
            time_threshold = self.config.get("teleport_time_threshold", 1.0)
            
            # Verificar se temos histórico suficiente
            if len(self._movement_history) < 2:
                return DetectionResult(
                    detector_name="BehaviorDetectorV2",
                    detection_type=DetectionType.BEHAVIOR,
                    detected=False,
                    confidence=0.0,
                    evidence=[],
                    metadata={"reason": "Histórico insuficiente"}
                )
            
            # Pegar últimos dois movimentos
            last_movement = self._movement_history[-1]
            prev_movement = self._movement_history[-2]
            
            # Calcular distância e tempo
            distance = self._calculate_distance(prev_movement, last_movement)
            time_diff = last_movement.get("timestamp", current_time) - prev_movement.get("timestamp", current_time)
            
            # Detectar teleporte
            is_teleport = distance > teleport_threshold and time_diff < time_threshold
            
            if is_teleport:
                self._teleport_history.append({
                    "timestamp": current_time,
                    "distance": distance,
                    "time_diff": time_diff,
                    "from": prev_movement,
                    "to": last_movement
                })
                
                self._suspicious_counters["teleports"] += 1
            
            evidence = []
            if is_teleport:
                evidence.append(Evidence(
                    type="teleport_detected",
                    value=f"Distância: {distance:.1f}, Tempo: {time_diff:.2f}s",
                    confidence=min(1.0, distance / teleport_threshold)
                ))
            
            return DetectionResult(
                detector_name="BehaviorDetectorV2",
                detection_type=DetectionType.BEHAVIOR,
                detected=is_teleport,
                confidence=min(1.0, distance / teleport_threshold) if is_teleport else 0.0,
                evidence=evidence,
                metadata={
                    "distance": distance,
                    "time_diff": time_diff,
                    "teleport_count": self._suspicious_counters["teleports"]
                }
            )
            
        except Exception as e:
            self.logger.error(f"Erro ao detectar teleportes: {e}")
            return DetectionResult(
                detector_name="BehaviorDetectorV2",
                detection_type=DetectionType.BEHAVIOR,
                detected=False,
                confidence=0.0,
                evidence=[],
                metadata={"error": str(e)}
            )
    
    async def detect_abnormal_speed(self) -> DetectionResult:
        """Detecta velocidade anormal de movimento."""
        try:
            max_speed = self.config.get("max_speed_threshold", 1000)
            
            if len(self._movement_history) < 2:
                return DetectionResult(
                    detector_name="BehaviorDetectorV2",
                    detection_type=DetectionType.BEHAVIOR,
                    detected=False,
                    confidence=0.0,
                    evidence=[],
                    metadata={"reason": "Histórico insuficiente"}
                )
            
            # Calcular velocidade atual
            last_movement = self._movement_history[-1]
            prev_movement = self._movement_history[-2]
            
            distance = self._calculate_distance(prev_movement, last_movement)
            time_diff = last_movement.get("timestamp", time.time()) - prev_movement.get("timestamp", time.time())
            
            if time_diff <= 0:
                return DetectionResult(
                    detector_name="BehaviorDetectorV2",
                    detection_type=DetectionType.BEHAVIOR,
                    detected=False,
                    confidence=0.0,
                    evidence=[],
                    metadata={"reason": "Tempo inválido"}
                )
            
            speed = distance / time_diff
            is_abnormal = speed > max_speed
            
            if is_abnormal:
                self._speed_history.append({
                    "timestamp": time.time(),
                    "speed": speed,
                    "distance": distance,
                    "time_diff": time_diff
                })
                
                self._suspicious_counters["abnormal_speed"] += 1
            
            evidence = []
            if is_abnormal:
                evidence.append(Evidence(
                    type="abnormal_speed",
                    value=f"Velocidade: {speed:.1f} pixels/s",
                    confidence=min(1.0, speed / max_speed)
                ))
            
            return DetectionResult(
                detector_name="BehaviorDetectorV2",
                detection_type=DetectionType.BEHAVIOR,
                detected=is_abnormal,
                confidence=min(1.0, speed / max_speed) if is_abnormal else 0.0,
                evidence=evidence,
                metadata={
                    "speed": speed,
                    "max_allowed": max_speed,
                    "speed_violations": self._suspicious_counters["abnormal_speed"]
                }
            )
            
        except Exception as e:
            self.logger.error(f"Erro ao detectar velocidade anormal: {e}")
            return DetectionResult(
                detector_name="BehaviorDetectorV2",
                detection_type=DetectionType.BEHAVIOR,
                detected=False,
                confidence=0.0,
                evidence=[],
                metadata={"error": str(e)}
            )
    
    async def detect_wall_walking(self) -> DetectionResult:
        """Detecta movimento através de paredes."""
        try:
            # Implementação básica - pode ser expandida com mapas de obstáculos
            wall_detection_threshold = self.config.get("wall_detection_threshold", 0.8)
            
            if len(self._movement_history) < 3:
                return DetectionResult(
                    detector_name="BehaviorDetectorV2",
                    detection_type=DetectionType.BEHAVIOR,
                    detected=False,
                    confidence=0.0,
                    evidence=[],
                    metadata={"reason": "Histórico insuficiente"}
                )
            
            # Verificar padrões de movimento suspeitos
            recent_movements = list(self._movement_history)[-3:]
            
            # Calcular mudanças bruscas de direção (possível indicador de wall walking)
            direction_changes = 0
            for i in range(len(recent_movements) - 1):
                curr = recent_movements[i]
                next_mov = recent_movements[i + 1]
                
                # Calcular ângulo de movimento
                dx1 = curr.get("x", 0)
                dy1 = curr.get("y", 0)
                dx2 = next_mov.get("x", 0) - curr.get("x", 0)
                dy2 = next_mov.get("y", 0) - curr.get("y", 0)
                
                # Se mudança de direção muito brusca, pode ser wall walking
                if abs(dx2) > 50 or abs(dy2) > 50:
                    direction_changes += 1
            
            is_wall_walking = direction_changes >= 2
            confidence = direction_changes / len(recent_movements) if is_wall_walking else 0.0
            
            if is_wall_walking:
                self._suspicious_counters["wall_walking"] += 1
            
            evidence = []
            if is_wall_walking:
                evidence.append(Evidence(
                    type="wall_walking",
                    value=f"Mudanças bruscas de direção: {direction_changes}",
                    confidence=confidence
                ))
            
            return DetectionResult(
                detector_name="BehaviorDetectorV2",
                detection_type=DetectionType.BEHAVIOR,
                detected=is_wall_walking,
                confidence=confidence,
                evidence=evidence,
                metadata={
                    "direction_changes": direction_changes,
                    "wall_walking_count": self._suspicious_counters["wall_walking"]
                }
            )
            
        except Exception as e:
            self.logger.error(f"Erro ao detectar wall walking: {e}")
            return DetectionResult(
                detector_name="BehaviorDetectorV2",
                detection_type=DetectionType.BEHAVIOR,
                detected=False,
                confidence=0.0,
                evidence=[],
                metadata={"error": str(e)}
            )
    
    async def detect_following_behavior(self) -> DetectionResult:
        """Detecta comportamento de seguimento."""
        try:
            following_threshold = self.config.get("following_distance_threshold", 100)
            min_following_time = self.config.get("min_following_time", 10.0)
            
            # Verificar se temos histórico de outros jogadores sendo rastreados
            # Por enquanto, implementação básica que detecta padrões suspeitos
            
            if len(self._movement_history) < 5:
                return DetectionResult(
                    detector_name="BehaviorDetectorV2",
                    detection_type=DetectionType.BEHAVIOR,
                    detected=False,
                    confidence=0.0,
                    evidence=[],
                    metadata={"reason": "Histórico insuficiente"}
                )
            
            # Analisar padrões de movimento repetitivos (possível seguimento)
            recent_movements = list(self._movement_history)[-5:]
            
            # Calcular variação de posições
            positions = [(m.get("x", 0), m.get("y", 0)) for m in recent_movements]
            
            # Se posições são muito próximas por muito tempo, pode ser seguimento
            avg_x = sum(p[0] for p in positions) / len(positions)
            avg_y = sum(p[1] for p in positions) / len(positions)
            
            variance = sum((p[0] - avg_x)**2 + (p[1] - avg_y)**2 for p in positions) / len(positions)
            
            is_following = variance < following_threshold
            confidence = max(0.0, 1.0 - (variance / following_threshold)) if is_following else 0.0
            
            if is_following:
                self._suspicious_counters["following"] += 1
            
            evidence = []
            if is_following:
                evidence.append(Evidence(
                    type="following_behavior",
                    value=f"Variação de movimento baixa: {variance:.1f}",
                    confidence=confidence
                ))
            
            return DetectionResult(
                detector_name="BehaviorDetectorV2",
                detection_type=DetectionType.BEHAVIOR,
                detected=is_following,
                confidence=confidence,
                evidence=evidence,
                metadata={
                    "movement_variance": variance,
                    "following_count": self._suspicious_counters["following"]
                }
            )
            
        except Exception as e:
            self.logger.error(f"Erro ao detectar comportamento de seguimento: {e}")
            return DetectionResult(
                detector_name="BehaviorDetectorV2",
                detection_type=DetectionType.BEHAVIOR,
                detected=False,
                confidence=0.0,
                evidence=[],
                metadata={"error": str(e)}
            )
    
    def update_player_position(self, player_id: str, x: int, y: int) -> None:
        """Atualiza posição de um jogador."""
        try:
            current_time = time.time()
            
            movement_data = {
                "player_id": player_id,
                "x": x,
                "y": y,
                "timestamp": current_time
            }
            
            self._movement_history.append(movement_data)
            
            # Manter apenas histórico recente
            if len(self._movement_history) > 100:
                self._movement_history.popleft()
            
            self.logger.debug(f"Posição atualizada para {player_id}: ({x}, {y})")
            
        except Exception as e:
            self.logger.error(f"Erro ao atualizar posição do jogador: {e}")
    
    def reset_tracking(self) -> None:
        """Reseta rastreamento de jogadores."""
        try:
            self._movement_history.clear()
            self._action_history.clear()
            self._teleport_history.clear()
            self._speed_history.clear()
            self._suspicious_counters.clear()
            self._last_analysis_time = time.time()
            
            self.logger.info("Rastreamento de comportamento resetado")
            
        except Exception as e:
            self.logger.error(f"Erro ao resetar rastreamento: {e}")
    
    def cleanup(self) -> None:
        """Limpa recursos do detector."""
        self.reset_tracking()
        self.logger.info("Behavior detector cleanup completed")