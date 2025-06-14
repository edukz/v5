"""
Response Service
===============

Serviço básico de resposta a detecções de GM.
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime

from gm_detection_v2.core.entities.detection_result import DetectionResult
from gm_detection_v2.core.interfaces.services import IResponseService


class BasicResponseService(IResponseService):
    """Implementação básica do serviço de resposta."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.logger = logging.getLogger(f"{__name__}.BasicResponseService")
        self.config = config or {}
        
        # Configurações padrão
        self._default_config = {
            "auto_pause": True,
            "take_screenshot": True,
            "play_alert_sound": False,  # Desabilitado por padrão para evitar problemas
            "show_notification": True,
            "log_detection": True,
            "stealth_mode": False
        }
        
        self._current_config = {**self._default_config, **self.config}
        self._bot_paused = False
    
    async def execute_response(self, detection_result: DetectionResult) -> Dict[str, Any]:
        """Executa resposta à detecção."""
        actions_taken = []
        
        try:
            self.logger.warning(f"🚨 GM DETECTED! Type: {detection_result.detection_type.value}, "
                              f"Confidence: {detection_result.confidence:.2f}")
            
            # Log da detecção
            if self._current_config["log_detection"]:
                await self.log_detection(detection_result)
                actions_taken.append("logged")
            
            # Pausar bot
            if self._current_config["auto_pause"]:
                paused = await self.pause_bot()
                if paused:
                    actions_taken.append("bot_paused")
            
            # Screenshot
            if self._current_config["take_screenshot"]:
                screenshot_path = await self.take_screenshot()
                if screenshot_path:
                    actions_taken.append(f"screenshot:{screenshot_path}")
            
            # Notificação
            if self._current_config["show_notification"]:
                notified = await self.show_notification(
                    "GM Detectado!",
                    f"Detecção {detection_result.detection_type.value} com {detection_result.confidence:.0%} de confiança"
                )
                if notified:
                    actions_taken.append("notification")
            
            # Ações furtivas
            if self._current_config["stealth_mode"]:
                stealth_actions = await self.execute_stealth_actions()
                if stealth_actions:
                    actions_taken.extend([f"stealth:{action}" for action in stealth_actions])
            
            # Som de alerta
            if self._current_config["play_alert_sound"]:
                sound_played = await self.play_alert_sound()
                if sound_played:
                    actions_taken.append("alert_sound")
            
            return {
                "success": True,
                "actions_taken": actions_taken,
                "timestamp": datetime.now().isoformat(),
                "detection_id": detection_result.id
            }
            
        except Exception as e:
            self.logger.error(f"Error executing response: {e}")
            return {
                "success": False,
                "error": str(e),
                "actions_taken": actions_taken,
                "timestamp": datetime.now().isoformat()
            }
    
    async def pause_bot(self) -> bool:
        """Pausa o bot."""
        try:
            # Aqui conectaríamos com o sistema do bot para pausá-lo
            # Por enquanto, apenas simular
            self._bot_paused = True
            self.logger.warning("🛑 BOT PAUSADO devido à detecção de GM")
            
            # Tentar pausar via módulos do bot se disponíveis
            try:
                # Isso seria implementado para se conectar com o sistema real do bot
                # Por enquanto apenas log
                pass
            except:
                pass
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error pausing bot: {e}")
            return False
    
    async def take_screenshot(self, filename: Optional[str] = None) -> str:
        """Tira screenshot."""
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"gm_detection_{timestamp}.png"
            
            # Usar serviço de captura se disponível
            # Por enquanto simular
            self.logger.info(f"📸 Screenshot salvo: {filename}")
            
            # Aqui implementaríamos captura real da tela
            return filename
            
        except Exception as e:
            self.logger.error(f"Error taking screenshot: {e}")
            return ""
    
    async def play_alert_sound(self, sound_type: str = "default") -> bool:
        """Toca som de alerta."""
        try:
            # Som desabilitado por padrão para evitar problemas
            self.logger.info("🔊 Alert sound would play here")
            return True
            
        except Exception as e:
            self.logger.error(f"Error playing alert sound: {e}")
            return False
    
    async def show_notification(self, title: str, message: str) -> bool:
        """Exibe notificação."""
        try:
            # Notificação simples via log por enquanto
            self.logger.warning(f"🔔 NOTIFICATION: {title} - {message}")
            
            # Aqui poderíamos implementar notificações do sistema
            # Por enquanto apenas log
            return True
            
        except Exception as e:
            self.logger.error(f"Error showing notification: {e}")
            return False
    
    async def log_detection(self, detection_result: DetectionResult) -> None:
        """Registra detecção no log."""
        try:
            self.logger.warning("=" * 60)
            self.logger.warning("🚨 GM DETECTION ALERT")
            self.logger.warning("=" * 60)
            self.logger.warning(f"Type: {detection_result.detection_type.value}")
            self.logger.warning(f"Confidence: {detection_result.confidence:.2%}")
            self.logger.warning(f"Region: {detection_result.region or 'Unknown'}")
            self.logger.warning(f"Time: {detection_result.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
            
            if detection_result.evidence:
                self.logger.warning("Evidence:")
                for i, evidence in enumerate(detection_result.evidence[:3]):  # Mostrar apenas primeiras 3
                    self.logger.warning(f"  {i+1}. {evidence.type}: {evidence.description}")
            
            self.logger.warning("=" * 60)
            
        except Exception as e:
            self.logger.error(f"Error logging detection: {e}")
    
    async def execute_stealth_actions(self) -> List[str]:
        """Executa ações furtivas."""
        actions = []
        
        try:
            # Ações furtivas simuladas
            stealth_actions = [
                "random_pause",
                "inventory_check", 
                "status_check"
            ]
            
            for action in stealth_actions:
                # Simular ação
                await asyncio.sleep(0.1)  # Pequena pausa
                self.logger.info(f"🥷 Stealth action: {action}")
                actions.append(action)
            
            return actions
            
        except Exception as e:
            self.logger.error(f"Error executing stealth actions: {e}")
            return actions
    
    def is_bot_paused(self) -> bool:
        """Verifica se o bot está pausado."""
        return self._bot_paused
    
    def update_config(self, config: Dict[str, Any]) -> None:
        """Atualiza configuração do serviço."""
        self.config.update(config)
        self._current_config = {**self._default_config, **self.config}
        self.logger.info("Response service configuration updated")