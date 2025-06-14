"""
Event Service
=============

Serviço para coordenação de eventos e comunicação entre componentes.
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any, Callable, Set
from enum import Enum
from dataclasses import dataclass
from collections import defaultdict, deque

from gm_detection_v2.core.interfaces.services import IEventService


class EventType(Enum):
    """Tipos de eventos do sistema."""
    # Eventos de detecção
    DETECTION_STARTED = "detection_started"
    DETECTION_COMPLETED = "detection_completed"
    DETECTION_FAILED = "detection_failed"
    
    # Eventos de GM
    GM_DETECTED = "gm_detected"
    GM_SUSPICIOUS_ACTIVITY = "gm_suspicious_activity"
    GM_CONFIRMED = "gm_confirmed"
    
    # Eventos de sistema
    SYSTEM_STARTED = "system_started"
    SYSTEM_STOPPED = "system_stopped"
    SYSTEM_ERROR = "system_error"
    
    # Eventos de cache
    CACHE_HIT = "cache_hit"
    CACHE_MISS = "cache_miss"
    CACHE_UPDATED = "cache_updated"
    
    # Eventos de configuração
    CONFIG_UPDATED = "config_updated"
    DETECTOR_ENABLED = "detector_enabled"
    DETECTOR_DISABLED = "detector_disabled"
    
    # Eventos de resposta
    RESPONSE_TRIGGERED = "response_triggered"
    SCREENSHOT_TAKEN = "screenshot_taken"
    ALERT_SENT = "alert_sent"


@dataclass
class Event:
    """Representa um evento do sistema."""
    type: EventType
    data: Dict[str, Any]
    timestamp: float
    source: str
    priority: int = 0  # 0 = normal, 1 = high, 2 = critical
    
    def __post_init__(self):
        if self.timestamp == 0:
            self.timestamp = time.time()


class EventServiceV2(IEventService):
    """Serviço de eventos para coordenação do sistema."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.logger = logging.getLogger(f"{__name__}.EventServiceV2")
        
        # Subscribers para cada tipo de evento
        self._subscribers: Dict[EventType, List[Callable]] = defaultdict(list)
        
        # Filas de eventos por prioridade
        self._event_queues = {
            0: deque(),  # Normal
            1: deque(),  # High
            2: deque()   # Critical
        }
        
        # Histórico de eventos
        self._event_history = deque(maxlen=1000)
        
        # Controles de processamento
        self._processing = False
        self._processing_task = None
        self._shutdown_event = asyncio.Event()
        
        # Estatísticas
        self._stats = {
            "events_published": 0,
            "events_processed": 0,
            "events_failed": 0,
            "subscribers_count": 0,
            "start_time": time.time()
        }
        
        # Configurações padrão
        self._default_config = {
            "max_queue_size": 1000,
            "processing_interval": 0.1,  # Segundos
            "enable_history": True,
            "enable_metrics": True,
            "auto_start": True
        }
        
        self._apply_config()
        
        if self._current_config.get("auto_start", True):
            asyncio.create_task(self.start())
    
    def _apply_config(self) -> None:
        """Aplica configuração mesclando com padrões."""
        self._current_config = {**self._default_config, **self.config}
    
    async def start(self) -> None:
        """Inicia o serviço de eventos."""
        if self._processing:
            self.logger.warning("Event service already running")
            return
        
        self._processing = True
        self._shutdown_event.clear()
        self._processing_task = asyncio.create_task(self._process_events())
        
        # Publicar evento de início
        await self.publish(Event(
            type=EventType.SYSTEM_STARTED,
            data={"service": "event_service"},
            source="event_service",
            timestamp=time.time()
        ))
        
        self.logger.info("Event service started")
    
    async def stop(self) -> None:
        """Para o serviço de eventos."""
        if not self._processing:
            return
        
        # Publicar evento de parada
        await self.publish(Event(
            type=EventType.SYSTEM_STOPPED,
            data={"service": "event_service"},
            source="event_service",
            timestamp=time.time()
        ))
        
        self._processing = False
        self._shutdown_event.set()
        
        if self._processing_task:
            try:
                await asyncio.wait_for(self._processing_task, timeout=5.0)
            except asyncio.TimeoutError:
                self.logger.warning("Event processing task did not stop gracefully")
                self._processing_task.cancel()
        
        self.logger.info("Event service stopped")
    
    async def publish(self, event: Event) -> None:
        """Publica um evento."""
        try:
            # Verificar tamanho da fila
            queue = self._event_queues[event.priority]
            if len(queue) >= self._current_config["max_queue_size"]:
                # Remove evento mais antigo se a fila estiver cheia
                queue.popleft()
                self.logger.warning(f"Event queue full, dropped oldest event for priority {event.priority}")
            
            # Adicionar à fila apropriada
            queue.append(event)
            
            # Atualizar estatísticas
            self._stats["events_published"] += 1
            
            # Adicionar ao histórico se habilitado
            if self._current_config["enable_history"]:
                self._event_history.append(event)
            
            self.logger.debug(f"Published event: {event.type.value} from {event.source}")
            
        except Exception as e:
            self.logger.error(f"Error publishing event: {e}")
            self._stats["events_failed"] += 1
    
    async def subscribe(self, event_type: EventType, callback: Callable[[Event], None]) -> None:
        """Inscreve um callback para um tipo de evento."""
        try:
            self._subscribers[event_type].append(callback)
            self._stats["subscribers_count"] = sum(len(subs) for subs in self._subscribers.values())
            
            self.logger.debug(f"Subscribed callback to event type: {event_type.value}")
            
        except Exception as e:
            self.logger.error(f"Error subscribing to event {event_type.value}: {e}")
    
    async def unsubscribe(self, event_type: EventType, callback: Callable[[Event], None]) -> None:
        """Remove inscrição de um callback."""
        try:
            if callback in self._subscribers[event_type]:
                self._subscribers[event_type].remove(callback)
                self._stats["subscribers_count"] = sum(len(subs) for subs in self._subscribers.values())
                
                self.logger.debug(f"Unsubscribed callback from event type: {event_type.value}")
            
        except Exception as e:
            self.logger.error(f"Error unsubscribing from event {event_type.value}: {e}")
    
    async def _process_events(self) -> None:
        """Loop principal de processamento de eventos."""
        self.logger.info("Started event processing loop")
        
        while self._processing and not self._shutdown_event.is_set():
            try:
                # Processar eventos por prioridade (crítico primeiro)
                event_processed = False
                
                for priority in [2, 1, 0]:  # Critical, High, Normal
                    queue = self._event_queues[priority]
                    
                    if queue:
                        event = queue.popleft()
                        await self._handle_event(event)
                        event_processed = True
                        break
                
                # Se não há eventos, aguardar um pouco
                if not event_processed:
                    await asyncio.sleep(self._current_config["processing_interval"])
                
            except asyncio.CancelledError:
                self.logger.info("Event processing cancelled")
                break
            except Exception as e:
                self.logger.error(f"Error in event processing loop: {e}")
                await asyncio.sleep(1.0)  # Aguardar antes de tentar novamente
        
        self.logger.info("Event processing loop stopped")
    
    async def _handle_event(self, event: Event) -> None:
        """Processa um evento individual."""
        try:
            # Obter subscribers para este tipo de evento
            subscribers = self._subscribers.get(event.type, [])
            
            if not subscribers:
                self.logger.debug(f"No subscribers for event type: {event.type.value}")
                return
            
            # Notificar todos os subscribers
            for callback in subscribers:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(event)
                    else:
                        callback(event)
                except Exception as e:
                    self.logger.error(f"Error in event callback for {event.type.value}: {e}")
                    self._stats["events_failed"] += 1
            
            self._stats["events_processed"] += 1
            self.logger.debug(f"Processed event: {event.type.value} with {len(subscribers)} subscribers")
            
        except Exception as e:
            self.logger.error(f"Error handling event {event.type.value}: {e}")
            self._stats["events_failed"] += 1
    
    async def emit_gm_detection(self, detection_data: Dict[str, Any], source: str) -> None:
        """Emite evento de detecção de GM."""
        await self.publish(Event(
            type=EventType.GM_DETECTED,
            data=detection_data,
            source=source,
            priority=2  # Critical
        ))
    
    async def emit_suspicious_activity(self, activity_data: Dict[str, Any], source: str) -> None:
        """Emite evento de atividade suspeita."""
        await self.publish(Event(
            type=EventType.GM_SUSPICIOUS_ACTIVITY,
            data=activity_data,
            source=source,
            priority=1  # High
        ))
    
    async def emit_detection_completed(self, detection_result: Dict[str, Any], source: str) -> None:
        """Emite evento de detecção completada."""
        await self.publish(Event(
            type=EventType.DETECTION_COMPLETED,
            data=detection_result,
            source=source,
            priority=0  # Normal
        ))
    
    async def emit_system_error(self, error_data: Dict[str, Any], source: str) -> None:
        """Emite evento de erro do sistema."""
        await self.publish(Event(
            type=EventType.SYSTEM_ERROR,
            data=error_data,
            source=source,
            priority=1  # High
        ))
    
    async def emit_cache_event(self, cache_event_type: str, cache_data: Dict[str, Any], source: str) -> None:
        """Emite evento relacionado ao cache."""
        event_type_mapping = {
            "hit": EventType.CACHE_HIT,
            "miss": EventType.CACHE_MISS,
            "updated": EventType.CACHE_UPDATED
        }
        
        event_type = event_type_mapping.get(cache_event_type, EventType.CACHE_UPDATED)
        
        await self.publish(Event(
            type=event_type,
            data=cache_data,
            source=source,
            priority=0  # Normal
        ))
    
    async def emit_response_triggered(self, response_data: Dict[str, Any], source: str) -> None:
        """Emite evento de resposta acionada."""
        await self.publish(Event(
            type=EventType.RESPONSE_TRIGGERED,
            data=response_data,
            source=source,
            priority=1  # High
        ))
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas do serviço de eventos."""
        current_time = time.time()
        uptime = current_time - self._stats["start_time"]
        
        # Estatísticas das filas
        queue_stats = {}
        for priority, queue in self._event_queues.items():
            queue_stats[f"priority_{priority}"] = len(queue)
        
        # Estatísticas de tipos de eventos no histórico
        event_type_counts = defaultdict(int)
        if self._current_config["enable_history"]:
            for event in self._event_history:
                event_type_counts[event.type.value] += 1
        
        return {
            "uptime_seconds": uptime,
            "events_published": self._stats["events_published"],
            "events_processed": self._stats["events_processed"],
            "events_failed": self._stats["events_failed"],
            "subscribers_count": self._stats["subscribers_count"],
            "processing": self._processing,
            "queue_sizes": queue_stats,
            "history_size": len(self._event_history),
            "event_type_counts": dict(event_type_counts),
            "events_per_second": self._stats["events_processed"] / max(uptime, 1)
        }
    
    def get_recent_events(self, count: int = 50, event_type: Optional[EventType] = None) -> List[Event]:
        """Retorna eventos recentes."""
        if not self._current_config["enable_history"]:
            return []
        
        events = list(self._event_history)
        
        # Filtrar por tipo se especificado
        if event_type:
            events = [e for e in events if e.type == event_type]
        
        # Ordenar por timestamp (mais recente primeiro) e limitar
        events.sort(key=lambda e: e.timestamp, reverse=True)
        return events[:count]
    
    def get_event_types(self) -> List[str]:
        """Retorna todos os tipos de eventos disponíveis."""
        return [event_type.value for event_type in EventType]
    
    async def wait_for_event(self, event_type: EventType, timeout: Optional[float] = None) -> Optional[Event]:
        """Aguarda por um evento específico."""
        event_received = asyncio.Event()
        received_event = None
        
        async def event_waiter(event: Event):
            nonlocal received_event
            received_event = event
            event_received.set()
        
        # Inscrever temporariamente
        await self.subscribe(event_type, event_waiter)
        
        try:
            # Aguardar pelo evento
            await asyncio.wait_for(event_received.wait(), timeout=timeout)
            return received_event
        except asyncio.TimeoutError:
            return None
        finally:
            # Remover inscrição
            await self.unsubscribe(event_type, event_waiter)
    
    def clear_history(self) -> None:
        """Limpa o histórico de eventos."""
        self._event_history.clear()
        self.logger.info("Event history cleared")
    
    def clear_queues(self) -> None:
        """Limpa todas as filas de eventos."""
        for queue in self._event_queues.values():
            queue.clear()
        self.logger.info("Event queues cleared")
    
    async def update_config(self, config: Dict[str, Any]) -> None:
        """Atualiza configuração do serviço."""
        self.config.update(config)
        self._apply_config()
        
        # Emitir evento de configuração atualizada
        await self.publish(Event(
            type=EventType.CONFIG_UPDATED,
            data={"service": "event_service", "config": config},
            source="event_service",
            priority=0
        ))
        
        self.logger.info("Event service configuration updated")
    
    async def cleanup(self) -> None:
        """Limpa recursos do serviço."""
        await self.stop()
        
        # Limpar tudo
        self._subscribers.clear()
        self.clear_queues()
        self.clear_history()
        
        # Reset estatísticas
        self._stats = {
            "events_published": 0,
            "events_processed": 0,
            "events_failed": 0,
            "subscribers_count": 0,
            "start_time": time.time()
        }
        
        self.logger.info("Event service cleanup completed")
    
    def is_running(self) -> bool:
        """Verifica se o serviço está em execução."""
        return self._processing