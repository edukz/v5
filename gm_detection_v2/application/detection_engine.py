"""
Detection Engine
===============

Motor principal de detecção que coordena todos os detectores e gerencia sessões.
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field

from gm_detection_v2.core.entities.detection_result import DetectionResult, DetectionSession, DetectionType
from gm_detection_v2.core.entities.detection_area import DetectionRegion, AreaProfile
from gm_detection_v2.core.entities.gm_profile import GMProfile
from gm_detection_v2.core.interfaces.detectors import IDetector, IDetectorFactory
from gm_detection_v2.core.interfaces.repositories import IAreaRepository, IGMProfileRepository, IDetectionHistoryRepository
from gm_detection_v2.core.interfaces.services import IEventService, ICacheService, IResponseService
from utils.logging_factory import get_module_logger
from utils.error_handler import StandardErrorHandler, log_errors


@dataclass
class DetectionConfig:
    """Configuração do motor de detecção."""
    detection_interval: float = 1.0
    confidence_threshold: float = 0.7
    parallel_detection: bool = True
    max_concurrent_detections: int = 5
    session_timeout: timedelta = field(default_factory=lambda: timedelta(hours=1))
    auto_response_enabled: bool = True
    cache_enabled: bool = True
    event_broadcasting: bool = True


class DetectionEngine(StandardErrorHandler):
    """Motor principal de detecção de GM com arquitetura limpa e cache integrado."""
    
    def __init__(self,
                 detector_factory: IDetectorFactory,
                 area_repository: IAreaRepository,
                 gm_profile_repository: IGMProfileRepository,
                 detection_history_repository: IDetectionHistoryRepository,
                 event_service: Optional[IEventService] = None,
                 cache_service: Optional[ICacheService] = None,
                 response_service: Optional[IResponseService] = None,
                 config: Optional[DetectionConfig] = None):
        
        self.detector_factory = detector_factory
        self.area_repository = area_repository
        self.gm_profile_repository = gm_profile_repository
        self.detection_history_repository = detection_history_repository
        self.event_service = event_service
        self.cache_service = cache_service
        self.response_service = response_service
        self.config = config or DetectionConfig()
        
        # Estado interno
        self._detectors: Dict[str, IDetector] = {}
        self._active_session: Optional[DetectionSession] = None
        self._is_running = False
        self._detection_task: Optional[asyncio.Task] = None
        self._callbacks: List[Callable[[DetectionResult], None]] = []
        
        # Logging padronizado
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        
        # Estatísticas
        self._stats = {
            "total_detections": 0,
            "positive_detections": 0,
            "last_detection_time": None,
            "session_start_time": None,
            "cache_hits": 0,
            "cache_misses": 0
        }
    
    async def initialize(self) -> None:
        """Inicializa o motor de detecção."""
        self.logger.info("Initializing GM Detection Engine v2...")
        
        # Carregar perfis de GM ativos
        gm_profiles = await self.gm_profile_repository.get_enabled_profiles()
        if not gm_profiles:
            self.logger.warning("No active GM profiles found, using default")
            gm_profiles = [GMProfile(name="default")]
        
        # Carregar perfil de áreas ativo
        area_profile = await self.area_repository.get_active_profile()
        if not area_profile:
            self.logger.warning("No active area profile found")
            area_profile = AreaProfile(name="default")
        
        # Criar detectores para cada perfil de GM
        await self._create_detectors(gm_profiles[0], area_profile)
        
        # Inicializar sessão
        await self._start_new_session()
        
        self.logger.info(f"Detection Engine initialized with {len(self._detectors)} detectors")
    
    async def _create_detectors(self, gm_profile: GMProfile, area_profile: AreaProfile) -> None:
        """Cria detectores baseados nos perfis."""
        try:
            # Criar detectores por tipo de área
            regions_by_type = area_profile.regions_by_type
            
            if regions_by_type.get("visual"):
                visual_detector = self.detector_factory.create_visual_detector(
                    config={"cache_enabled": self.config.cache_enabled},
                    gm_profile=gm_profile
                )
                self._detectors["visual"] = visual_detector
            
            if regions_by_type.get("chat"):
                chat_detector = self.detector_factory.create_chat_detector(
                    config={"cache_enabled": self.config.cache_enabled},
                    gm_profile=gm_profile
                )
                self._detectors["chat"] = chat_detector
            
            # Detector comportamental sempre ativo
            behavior_detector = self.detector_factory.create_behavior_detector(
                config={"cache_enabled": self.config.cache_enabled},
                gm_profile=gm_profile
            )
            self._detectors["behavior"] = behavior_detector
            
            # Detector de itens se configurado
            if regions_by_type.get("game_area"):
                item_detector = self.detector_factory.create_item_detector(
                    config={"cache_enabled": self.config.cache_enabled},
                    gm_profile=gm_profile
                )
                self._detectors["item"] = item_detector
                
        except Exception as e:
            self.logger.error(f"Error creating detectors: {e}")
            raise
    
    async def start_detection(self) -> None:
        """Inicia o processo de detecção."""
        if self._is_running:
            self.logger.warning("Detection already running")
            return
        
        self._is_running = True
        self._stats["session_start_time"] = datetime.now()
        
        # Iniciar loop de detecção
        self._detection_task = asyncio.create_task(self._detection_loop())
        
        self.logger.info("GM Detection started")
        
        # Emitir evento se disponível
        if self.event_service:
            await self.event_service.emit_system_event("detection_started", {"timestamp": datetime.now()})
    
    async def stop_detection(self) -> None:
        """Para o processo de detecção."""
        self._is_running = False
        
        if self._detection_task:
            self._detection_task.cancel()
            try:
                await self._detection_task
            except asyncio.CancelledError:
                pass
        
        # Fechar sessão ativa
        if self._active_session:
            closed_session = self._active_session.close_session()
            await self.detection_history_repository.save_session(closed_session)
            self._active_session = None
        
        # Limpar detectores
        for detector in self._detectors.values():
            detector.cleanup()
        
        self.logger.info("GM Detection stopped")
        
        # Emitir evento
        if self.event_service:
            await self.event_service.emit_system_event("detection_stopped", {"timestamp": datetime.now()})
    
    async def _detection_loop(self) -> None:
        """Loop principal de detecção."""
        self.logger.info("Detection loop started")
        
        while self._is_running:
            try:
                # Executar ciclo de detecção
                results = await self._execute_detection_cycle()
                
                # Processar resultados
                for result in results:
                    await self._process_detection_result(result)
                
                # Aguardar próximo ciclo
                await asyncio.sleep(self.config.detection_interval)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error in detection loop: {e}")
                await asyncio.sleep(1)  # Evitar loop de erro
        
        self.logger.info("Detection loop ended")
    
    async def _execute_detection_cycle(self) -> List[DetectionResult]:
        """Executa um ciclo completo de detecção."""
        results = []
        
        # Obter regiões ativas
        area_profile = await self.area_repository.get_active_profile()
        if not area_profile:
            return results
        
        active_regions = area_profile.enabled_regions
        
        if self.config.parallel_detection:
            # Detecção paralela
            tasks = []
            for detector_name, detector in self._detectors.items():
                if detector and detector.is_enabled():
                    # Encontrar regiões relevantes para este detector
                    relevant_regions = self._get_relevant_regions(detector_name, active_regions)
                    for region in relevant_regions:
                        task = asyncio.create_task(self._detect_with_cache(detector, region))
                        tasks.append(task)
            
            # Limitar concorrência
            if len(tasks) > self.config.max_concurrent_detections:
                tasks = tasks[:self.config.max_concurrent_detections]
            
            # Aguardar resultados
            if tasks:
                results = await asyncio.gather(*tasks, return_exceptions=True)
                results = [r for r in results if isinstance(r, DetectionResult)]
        else:
            # Detecção sequencial
            for detector_name, detector in self._detectors.items():
                if detector and detector.is_enabled():
                    relevant_regions = self._get_relevant_regions(detector_name, active_regions)
                    for region in relevant_regions:
                        result = await self._detect_with_cache(detector, region)
                        if result:
                            results.append(result)
        
        return results
    
    def _get_relevant_regions(self, detector_name: str, regions: List[DetectionRegion]) -> List[DetectionRegion]:
        """Obtém regiões relevantes para um detector específico."""
        detector_type_mapping = {
            "visual": ["visual", "game_area"],
            "chat": ["chat"],
            "behavior": ["game_area", "visual"],
            "item": ["game_area"]
        }
        
        relevant_types = detector_type_mapping.get(detector_name, [])
        return [r for r in regions if r.area_type.value in relevant_types]
    
    async def _detect_with_cache(self, detector: IDetector, region: DetectionRegion) -> Optional[DetectionResult]:
        """Executa detecção com suporte a cache."""
        try:
            # Tentar cache primeiro se habilitado
            if self.cache_service and self.config.cache_enabled:
                cache_key = f"detection_{detector.get_name()}_{region.cache_key}"
                cached_result = await self.cache_service.get("gm_detection", cache_key)
                
                if cached_result:
                    self._stats["cache_hits"] += 1
                    self.logger.debug(f"Cache hit for {detector.get_name()} in {region.name}")
                    return DetectionResult.from_dict(cached_result)
                else:
                    self._stats["cache_misses"] += 1
            
            # Executar detecção
            result = await detector.detect(region)
            
            # Armazenar em cache se habilitado
            if self.cache_service and self.config.cache_enabled and result:
                cache_key = f"detection_{detector.get_name()}_{region.cache_key}"
                await self.cache_service.put("gm_detection", cache_key, result.to_dict())
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in detection for {detector.get_name()}: {e}")
            return None
    
    async def _process_detection_result(self, result: DetectionResult) -> None:
        """Processa resultado de detecção."""
        # Atualizar estatísticas
        self._stats["total_detections"] += 1
        self._stats["last_detection_time"] = datetime.now()
        
        if result.detected and result.confidence >= self.config.confidence_threshold:
            self._stats["positive_detections"] += 1
            
            # Adicionar à sessão ativa
            if self._active_session:
                self._active_session = self._active_session.add_result(result)
            
            # Salvar no histórico
            await self.detection_history_repository.save_result(result)
            
            # Executar resposta automática
            if self.response_service and self.config.auto_response_enabled:
                try:
                    await self.response_service.execute_response(result)
                except Exception as e:
                    self.logger.error(f"Error executing response: {e}")
            
            # Emitir evento
            if self.event_service and self.config.event_broadcasting:
                await self.event_service.emit_detection_event(result)
            
            # Notificar callbacks
            for callback in self._callbacks:
                try:
                    callback(result)
                except Exception as e:
                    self.logger.error(f"Error in detection callback: {e}")
            
            self.logger.warning(f"GM DETECTED! Type: {result.detection_type.value}, "
                              f"Confidence: {result.confidence:.2f}, Region: {result.region}")
    
    async def _start_new_session(self) -> None:
        """Inicia nova sessão de detecção."""
        if self._active_session:
            # Fechar sessão atual
            closed_session = self._active_session.close_session()
            await self.detection_history_repository.save_session(closed_session)
        
        # Criar nova sessão
        self._active_session = DetectionSession()
        await self.detection_history_repository.save_session(self._active_session)
        
        self.logger.info(f"New detection session started: {self._active_session.id}")
    
    async def manual_detection(self, region: Optional[DetectionRegion] = None) -> List[DetectionResult]:
        """Executa detecção manual."""
        self.logger.info("Manual detection triggered")
        
        results = []
        
        if region:
            # Detecção em região específica
            for detector in self._detectors.values():
                if detector and detector.is_enabled():
                    result = await detector.detect(region)
                    if result:
                        results.append(result)
                        await self._process_detection_result(result)
        else:
            # Detecção completa
            results = await self._execute_detection_cycle()
            for result in results:
                await self._process_detection_result(result)
        
        return results
    
    def add_detection_callback(self, callback: Callable[[DetectionResult], None]) -> None:
        """Adiciona callback para detecções."""
        self._callbacks.append(callback)
    
    def remove_detection_callback(self, callback: Callable[[DetectionResult], None]) -> None:
        """Remove callback de detecções."""
        if callback in self._callbacks:
            self._callbacks.remove(callback)
    
    async def update_config(self, new_config: Dict[str, Any]) -> None:
        """Atualiza configuração do motor."""
        # Atualizar configuração
        for key, value in new_config.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        
        # Propagar para detectores
        for detector in self._detectors.values():
            detector.update_config(new_config)
        
        self.logger.info("Detection engine configuration updated")
    
    def get_status(self) -> Dict[str, Any]:
        """Obtém status atual do motor."""
        return {
            "is_running": self._is_running,
            "active_detectors": [name for name, detector in self._detectors.items() if detector and detector.is_enabled()],
            "active_session": self._active_session.id if self._active_session else None,
            "stats": self._stats.copy(),
            "config": {
                "detection_interval": self.config.detection_interval,
                "confidence_threshold": self.config.confidence_threshold,
                "parallel_detection": self.config.parallel_detection,
                "cache_enabled": self.config.cache_enabled
            }
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Obtém estatísticas detalhadas."""
        stats = self._stats.copy()
        
        # Calcular estatísticas derivadas
        if stats["total_detections"] > 0:
            stats["positive_detection_rate"] = stats["positive_detections"] / stats["total_detections"]
        else:
            stats["positive_detection_rate"] = 0.0
        
        if stats["cache_hits"] + stats["cache_misses"] > 0:
            stats["cache_hit_rate"] = stats["cache_hits"] / (stats["cache_hits"] + stats["cache_misses"])
        else:
            stats["cache_hit_rate"] = 0.0
        
        # Tempo de sessão
        if stats["session_start_time"]:
            stats["session_duration"] = (datetime.now() - stats["session_start_time"]).total_seconds()
        
        return stats
