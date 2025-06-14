"""
Detector Interfaces
==================

Interfaces para diferentes tipos de detectores de GM.
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Any, Dict
from ..entities.detection_result import DetectionResult
from ..entities.detection_area import DetectionRegion
from ..entities.gm_profile import GMProfile


class IDetector(ABC):
    """Interface base para detectores de GM."""
    
    @abstractmethod
    async def detect(self, region: Optional[DetectionRegion] = None) -> DetectionResult:
        """Executa detecção de GM em uma região."""
        pass
    
    @abstractmethod
    def is_enabled(self) -> bool:
        """Verifica se o detector está habilitado."""
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """Retorna nome do detector."""
        pass
    
    @abstractmethod
    def update_config(self, config: Dict[str, Any]) -> None:
        """Atualiza configuração do detector."""
        pass
    
    @abstractmethod
    def cleanup(self) -> None:
        """Limpa recursos do detector."""
        pass


class IVisualDetector(IDetector):
    """Interface para detecção visual de GM."""
    
    @abstractmethod
    async def detect_colored_names(self, region: DetectionRegion) -> DetectionResult:
        """Detecta nomes coloridos de GM."""
        pass
    
    @abstractmethod
    async def detect_special_outfits(self, region: DetectionRegion) -> DetectionResult:
        """Detecta outfits especiais de GM."""
        pass
    
    @abstractmethod
    async def detect_visual_effects(self, region: DetectionRegion) -> DetectionResult:
        """Detecta efeitos visuais de GM."""
        pass
    
    @abstractmethod
    def add_template(self, template_name: str, template_data: bytes) -> None:
        """Adiciona template para detecção."""
        pass
    
    @abstractmethod
    def remove_template(self, template_name: str) -> None:
        """Remove template de detecção."""
        pass


class IChatDetector(IDetector):
    """Interface para detecção de GM via chat."""
    
    @abstractmethod
    async def detect_gm_keywords(self, region: DetectionRegion) -> DetectionResult:
        """Detecta palavras-chave de GM no chat."""
        pass
    
    @abstractmethod
    async def detect_suspicious_commands(self, region: DetectionRegion) -> DetectionResult:
        """Detecta comandos suspeitos de GM."""
        pass
    
    @abstractmethod
    async def detect_bot_questions(self, region: DetectionRegion) -> DetectionResult:
        """Detecta perguntas sobre bot/macro."""
        pass
    
    @abstractmethod
    def get_recent_messages(self, seconds_back: int = 30) -> List[str]:
        """Obtém mensagens recentes do chat."""
        pass
    
    @abstractmethod
    def clear_message_history(self) -> None:
        """Limpa histórico de mensagens."""
        pass


class IBehaviorDetector(IDetector):
    """Interface para detecção comportamental de GM."""
    
    @abstractmethod
    async def detect_teleports(self) -> DetectionResult:
        """Detecta teleportes súbitos."""
        pass
    
    @abstractmethod
    async def detect_abnormal_speed(self) -> DetectionResult:
        """Detecta velocidade anormal de movimento."""
        pass
    
    @abstractmethod
    async def detect_wall_walking(self) -> DetectionResult:
        """Detecta movimento através de paredes."""
        pass
    
    @abstractmethod
    async def detect_following_behavior(self) -> DetectionResult:
        """Detecta comportamento de seguimento."""
        pass
    
    @abstractmethod
    def update_player_position(self, player_id: str, x: int, y: int) -> None:
        """Atualiza posição de um jogador."""
        pass
    
    @abstractmethod
    def reset_tracking(self) -> None:
        """Reseta rastreamento de jogadores."""
        pass


class IItemDetector(IDetector):
    """Interface para detecção de itens de GM."""
    
    @abstractmethod
    async def detect_gm_items(self, region: DetectionRegion) -> DetectionResult:
        """Detecta itens especiais de GM."""
        pass
    
    @abstractmethod
    def should_navigate_to_items(self, detected_items: List[Any]) -> bool:
        """Determina se deve navegar para os itens."""
        pass
    
    @abstractmethod
    def set_movement_system(self, movement_system: Any) -> None:
        """Define sistema de movimento para navegação."""
        pass
    
    @abstractmethod
    def update_game_center(self, center_x: int, center_y: int) -> None:
        """Atualiza centro da área do jogo."""
        pass


class ICompositeDetector(IDetector):
    """Interface para detector composto que combina múltiplos detectores."""
    
    @abstractmethod
    def add_detector(self, detector: IDetector) -> None:
        """Adiciona detector ao conjunto."""
        pass
    
    @abstractmethod
    def remove_detector(self, detector_name: str) -> None:
        """Remove detector do conjunto."""
        pass
    
    @abstractmethod
    def get_detectors(self) -> List[IDetector]:
        """Retorna lista de detectores ativos."""
        pass
    
    @abstractmethod
    async def detect_parallel(self, region: Optional[DetectionRegion] = None) -> List[DetectionResult]:
        """Executa detecção paralela em todos os detectores."""
        pass
    
    @abstractmethod
    async def detect_sequential(self, region: Optional[DetectionRegion] = None) -> List[DetectionResult]:
        """Executa detecção sequencial em todos os detectores."""
        pass


class IDetectorFactory(ABC):
    """Interface para fábrica de detectores."""
    
    @abstractmethod
    def create_visual_detector(self, config: Dict[str, Any], gm_profile: GMProfile) -> IVisualDetector:
        """Cria detector visual."""
        pass
    
    @abstractmethod
    def create_chat_detector(self, config: Dict[str, Any], gm_profile: GMProfile) -> IChatDetector:
        """Cria detector de chat."""
        pass
    
    @abstractmethod
    def create_behavior_detector(self, config: Dict[str, Any], gm_profile: GMProfile) -> IBehaviorDetector:
        """Cria detector comportamental."""
        pass
    
    @abstractmethod
    def create_item_detector(self, config: Dict[str, Any], gm_profile: GMProfile) -> IItemDetector:
        """Cria detector de itens."""
        pass
    
    @abstractmethod
    def create_composite_detector(self, detectors: List[IDetector]) -> ICompositeDetector:
        """Cria detector composto."""
        pass
