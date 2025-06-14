"""
Factory for Detection System
===========================

Factory para criar instâncias do sistema de detecção.
"""

import logging
from typing import Optional

from gm_detection_v2.core.interfaces.detectors import IDetectorFactory, IVisualDetector, IChatDetector, IBehaviorDetector, IItemDetector, ICompositeDetector
from gm_detection_v2.core.interfaces.repositories import IAreaRepository, IGMProfileRepository, IDetectionHistoryRepository
from gm_detection_v2.core.interfaces.services import IResponseService, IEventService
from gm_detection_v2.core.entities.gm_profile import GMProfile

from gm_detection_v2.application.detection_engine import DetectionEngine, DetectionConfig
from gm_detection_v2.integration.cache_integration import create_cache_integration
from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
from gm_detection_v2.infrastructure.services.ocr_service import BasicOCRService
from gm_detection_v2.infrastructure.services.response_service import BasicResponseService
from gm_detection_v2.infrastructure.detectors.visual_detector_v2 import VisualDetectorV2
from gm_detection_v2.infrastructure.detectors.chat_detector_v2 import ChatDetectorV2


# Repositórios temporários em memória
class InMemoryAreaRepository(IAreaRepository):
    """Repositório temporário de áreas em memória."""
    def __init__(self):
        self.areas = {}
        self.profiles = {}
        self.active_profile_id = None
        self._create_default_profile()
    
    async def save_region(self, region): pass
    async def get_region(self, region_id): return None
    async def get_regions_by_type(self, area_type): return []
    async def get_all_regions(self): return []
    async def delete_region(self, region_id): return False
    async def save_profile(self, profile): 
        self.profiles[profile.id] = profile
    async def get_profile(self, profile_id): 
        return self.profiles.get(profile_id)
    async def get_active_profile(self): 
        if self.active_profile_id:
            return self.profiles.get(self.active_profile_id)
        return None
    async def set_active_profile(self, profile_id): 
        self.active_profile_id = profile_id
        return True
    async def get_all_profiles(self): 
        return list(self.profiles.values())
    
    def _create_default_profile(self):
        """Cria perfil padrão com áreas de teste."""
        try:
            from gm_detection_v2.core.entities.detection_area import AreaProfile, DetectionRegion, AreaType, Bounds
            
            # Criar regiões padrão para teste
            chat_region = DetectionRegion(
                id="default_chat",
                name="Chat Principal",
                area_type=AreaType.CHAT,
                bounds=Bounds(x=10, y=400, width=400, height=200),
                enabled=True,
                priority=1
            )
            
            visual_region = DetectionRegion(
                id="default_visual",
                name="Área Visual",
                area_type=AreaType.VISUAL,
                bounds=Bounds(x=100, y=100, width=800, height=600),
                enabled=True,
                priority=1
            )
            
            # Criar perfil padrão
            default_profile = AreaProfile(
                id="default",
                name="Perfil Padrão",
                description="Perfil padrão com áreas básicas",
                regions=[chat_region, visual_region],
                active=True
            )
            
            self.profiles["default"] = default_profile
            self.active_profile_id = "default"
            
        except Exception as e:
            print(f"Erro ao criar perfil padrão: {e}")


class InMemoryGMProfileRepository(IGMProfileRepository):
    """Repositório temporário de perfis GM em memória."""
    def __init__(self):
        self.profiles = {}
        # Adicionar perfil padrão
        default_profile = GMProfile(id="default", name="Default GM Profile", enabled=True)
        self.profiles["default"] = default_profile
    
    async def save_profile(self, profile): 
        self.profiles[profile.id] = profile
    async def get_profile(self, profile_id): 
        return self.profiles.get(profile_id)
    async def get_all_profiles(self): 
        return list(self.profiles.values())
    async def get_enabled_profiles(self): 
        return [p for p in self.profiles.values() if p.enabled]
    async def delete_profile(self, profile_id): 
        if profile_id in self.profiles:
            del self.profiles[profile_id]
            return True
        return False
    async def update_profile(self, profile): 
        self.profiles[profile.id] = profile


class InMemoryDetectionHistoryRepository(IDetectionHistoryRepository):
    """Repositório temporário de histórico em memória."""
    def __init__(self):
        self.results = {}
        self.sessions = {}
        self.active_session_id = None
    
    async def save_result(self, result):
        self.results[result.id] = result
    async def get_result(self, result_id):
        return self.results.get(result_id)
    async def get_results_by_date_range(self, start_date, end_date):
        return [r for r in self.results.values() 
                if start_date <= r.timestamp <= end_date]
    async def get_recent_results(self, limit=100):
        sorted_results = sorted(self.results.values(), 
                               key=lambda r: r.timestamp, reverse=True)
        return sorted_results[:limit]
    async def get_positive_detections(self, limit=50):
        positive = [r for r in self.results.values() if r.detected]
        sorted_positive = sorted(positive, 
                                key=lambda r: r.timestamp, reverse=True)
        return sorted_positive[:limit]
    async def delete_old_results(self, older_than):
        to_delete = [id for id, r in self.results.items() 
                     if r.timestamp < older_than]
        for id in to_delete:
            del self.results[id]
        return len(to_delete)
    async def save_session(self, session):
        self.sessions[session.id] = session
        if session.is_active:
            self.active_session_id = session.id
    async def get_session(self, session_id):
        return self.sessions.get(session_id)
    async def get_active_session(self):
        if self.active_session_id:
            return self.sessions.get(self.active_session_id)
        return None


class MinimalDetectorFactory(IDetectorFactory):
    """Factory mínimo para criar detectores."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.MinimalDetectorFactory")
        # Criar serviços básicos
        self.screen_capture = BasicScreenCaptureService()
        self.ocr_service = BasicOCRService()
        self.response_service = BasicResponseService()
        
        # Cache
        cache_adapter, cache_helper = create_cache_integration()
        self.cache_service = cache_adapter if cache_adapter.is_available() else None
        
        self.logger.info(f"Factory initialized - Screen: {self.screen_capture.is_available()}, OCR: {self.ocr_service.is_available()}, Cache: {self.cache_service is not None}, Response: True")
    
    def create_visual_detector(self, config, gm_profile):
        """Cria detector visual funcional."""
        try:
            # Importar serviços que implementei
            from gm_detection_v2.infrastructure.services.color_analysis_service import BasicColorAnalysisService
            from gm_detection_v2.infrastructure.services.template_matching_service import BasicTemplateMatchingService
            from gm_detection_v2.infrastructure.services.image_processing_service import BasicImageProcessingService
            
            # Criar serviços necessários
            color_service = BasicColorAnalysisService()
            template_service = BasicTemplateMatchingService()
            image_service = BasicImageProcessingService()
            
            # Verificar se serviços estão disponíveis
            if not color_service.is_available():
                self.logger.warning("Color analysis service não disponível - requer OpenCV")
                return None
            
            detector = VisualDetectorV2(
                screen_capture_service=self.screen_capture,
                ocr_service=self.ocr_service,
                template_service=template_service,
                color_service=color_service,
                image_service=image_service,
                cache_service=self.cache_service,
                gm_profile=gm_profile,
                config=config
            )
            
            self.logger.info("Visual detector criado com sucesso")
            return detector
            
        except Exception as e:
            self.logger.error(f"Erro ao criar visual detector: {e}")
            return None
    
    def create_chat_detector(self, config, gm_profile):
        """Cria detector de chat funcional."""
        try:
            if not self.screen_capture.is_available():
                self.logger.warning("Screen capture não disponível - chat detector limitado")
                return None
            
            detector = ChatDetectorV2(
                screen_capture_service=self.screen_capture,
                ocr_service=self.ocr_service,
                cache_service=self.cache_service,
                gm_profile=gm_profile,
                config=config
            )
            
            self.logger.info("Chat detector criado com sucesso")
            return detector
            
        except Exception as e:
            self.logger.error(f"Erro ao criar chat detector: {e}")
            return None
    
    def create_behavior_detector(self, config, gm_profile):
        """Cria detector comportamental funcional."""
        try:
            from gm_detection_v2.infrastructure.detectors.behavior_detector import BehaviorDetectorV2
            
            detector = BehaviorDetectorV2(
                cache_service=self.cache_service,
                gm_profile=gm_profile,
                config=config
            )
            
            self.logger.info("Behavior detector criado com sucesso")
            return detector
            
        except Exception as e:
            self.logger.error(f"Erro ao criar behavior detector: {e}")
            return None
    
    def create_item_detector(self, config, gm_profile):
        """Cria detector de itens funcional."""
        try:
            from gm_detection_v2.infrastructure.detectors.item_detector import ItemDetectorV2
            from gm_detection_v2.infrastructure.services.template_matching_service import BasicTemplateMatchingService
            
            template_service = BasicTemplateMatchingService()
            
            detector = ItemDetectorV2(
                screen_capture_service=self.screen_capture,
                template_service=template_service,
                ocr_service=self.ocr_service,
                cache_service=self.cache_service,
                gm_profile=gm_profile,
                config=config
            )
            
            self.logger.info("Item detector criado com sucesso")
            return detector
            
        except Exception as e:
            self.logger.error(f"Erro ao criar item detector: {e}")
            return None
    
    def create_composite_detector(self, detectors):
        """Cria detector composto funcional."""
        try:
            from gm_detection_v2.infrastructure.detectors.composite_detector import CompositeDetectorV2
            
            # Separar detectores por tipo
            chat_detector = None
            visual_detector = None
            behavior_detector = None
            item_detector = None
            
            for detector in detectors:
                if detector and hasattr(detector, 'get_name'):
                    name = detector.get_name()
                    if 'chat' in name:
                        chat_detector = detector
                    elif 'visual' in name:
                        visual_detector = detector
                    elif 'behavior' in name:
                        behavior_detector = detector
                    elif 'item' in name:
                        item_detector = detector
            
            composite = CompositeDetectorV2(
                chat_detector=chat_detector,
                visual_detector=visual_detector,
                behavior_detector=behavior_detector,
                item_detector=item_detector,
                cache_service=self.cache_service,
                config={}
            )
            
            self.logger.info("Composite detector criado com sucesso")
            return composite
            
        except Exception as e:
            self.logger.error(f"Erro ao criar composite detector: {e}")
            return None


def create_minimal_detection_engine() -> DetectionEngine:
    """Cria engine de detecção mínimo para testes."""
    
    # Criar factory e repositórios
    detector_factory = MinimalDetectorFactory()
    area_repository = InMemoryAreaRepository()
    gm_profile_repository = InMemoryGMProfileRepository()
    detection_history_repository = InMemoryDetectionHistoryRepository()
    
    # Cache
    cache_adapter, _ = create_cache_integration()
    cache_service = cache_adapter if cache_adapter.is_available() else None
    
    # Configuração
    config = DetectionConfig(
        detection_interval=2.0,
        confidence_threshold=0.7,
        parallel_detection=True,
        cache_enabled=True
    )
    
    # Criar engine
    engine = DetectionEngine(
        detector_factory=detector_factory,
        area_repository=area_repository,
        gm_profile_repository=gm_profile_repository,
        detection_history_repository=detection_history_repository,
        event_service=None,
        cache_service=cache_service,
        response_service=detector_factory.response_service,
        config=config
    )
    
    return engine