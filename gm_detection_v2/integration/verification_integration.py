"""
Integração do Sistema de Verificação com DirectPlayer
======================================================

Integra o VerificationItemHandler com o sistema de reprodução de caminhos,
permitindo resposta automática a verificações GM durante cave hunting.
"""

import logging
import time
from typing import Optional, Dict, Any

from gm_detection_v2.infrastructure.detectors.verification_handler import VerificationItemHandler
from gm_detection_v2.infrastructure.services.screen_capture_service import ScreenCaptureService
from gm_detection_v2.infrastructure.services.template_matching_service import TemplateMatchingService


class VerificationIntegration:
    """Integra sistema de verificação com DirectPlayer e BattleIntegration."""
    
    def __init__(self, 
                 direct_player=None,
                 battle_integration=None,
                 config: Optional[Dict[str, Any]] = None):
        
        self.direct_player = direct_player
        self.battle_integration = battle_integration
        self.config = config or {}
        
        self.logger = logging.getLogger(f"{__name__}.VerificationIntegration")
        
        # Inicializar serviços
        self.screen_capture = ScreenCaptureService()
        self.template_service = TemplateMatchingService()
        
        # Inicializar handler de verificação
        self.verification_handler = VerificationItemHandler(
            screen_capture_service=self.screen_capture,
            template_service=self.template_service,
            battle_integration=self.battle_integration,
            movement_manager=self.direct_player,
            config=self.config.get('verification_handler', {})
        )
        
        # Estado da integração
        self.monitoring_active = False
        self.scan_interval = self.config.get('scan_interval', 2.0)
        
        self.logger.info("🏹 VerificationIntegration inicializada")
    
    def start_monitoring(self) -> None:
        """Inicia monitoramento de verificações durante execução de caminhos."""
        if self.monitoring_active:
            self.logger.warning("Monitoramento já está ativo")
            return
        
        self.monitoring_active = True
        self.verification_handler.enable()
        
        self.logger.info("🔍 Monitoramento de verificações GM iniciado")
        self.logger.info(f"⏱️ Intervalo de scan: {self.scan_interval}s")
    
    def stop_monitoring(self) -> None:
        """Para monitoramento de verificações."""
        self.monitoring_active = False
        self.verification_handler.disable()
        
        self.logger.info("🛑 Monitoramento de verificações parado")
    
    def check_for_verification(self) -> bool:
        """
        Verifica se há itens de verificação na tela.
        Deve ser chamado periodicamente durante execução de caminhos.
        
        Returns:
            True se verificação foi detectada e protocolo iniciado
        """
        if not self.monitoring_active:
            return False
        
        try:
            # Detectar itens de verificação
            detection = self.verification_handler.detect_verification_items()
            
            if detection:
                self.logger.warning(f"🚨 VERIFICAÇÃO GM DETECTADA: {detection['type']}")
                
                # Iniciar protocolo de verificação
                success = self.verification_handler.handle_verification_detected(detection)
                
                if success:
                    self.logger.info("✅ Protocolo de verificação iniciado automaticamente")
                    return True
                else:
                    self.logger.error("❌ Falha ao iniciar protocolo de verificação")
            
            return False
            
        except Exception as e:
            self.logger.error(f"Erro ao verificar itens de verificação: {e}")
            return False
    
    def is_verification_active(self) -> bool:
        """Retorna se uma verificação está ativa."""
        return self.verification_handler.is_verification_active()
    
    def get_status(self) -> Dict[str, Any]:
        """Retorna status da integração de verificação."""
        return {
            'monitoring_active': self.monitoring_active,
            'verification_active': self.verification_handler.is_verification_active(),
            'handler_stats': self.verification_handler.get_statistics(),
            'scan_interval': self.scan_interval
        }
    
    def emergency_stop(self) -> None:
        """Para verificação em andamento (emergência)."""
        self.verification_handler.stop_verification()
        self.logger.warning("🚨 Verificação parada por emergência")


# Hook para integração com DirectPlayer
class DirectPlayerVerificationHook:
    """Hook para integrar verificação com DirectPlayer."""
    
    def __init__(self, direct_player):
        self.direct_player = direct_player
        self.verification_integration = None
        self.logger = logging.getLogger(f"{__name__}.DirectPlayerVerificationHook")
    
    def setup_verification(self, battle_integration=None, config=None):
        """Configura sistema de verificação no DirectPlayer."""
        try:
            self.verification_integration = VerificationIntegration(
                direct_player=self.direct_player,
                battle_integration=battle_integration,
                config=config
            )
            
            # Iniciar monitoramento
            self.verification_integration.start_monitoring()
            
            self.logger.info("🏹 Sistema de verificação configurado no DirectPlayer")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao configurar verificação: {e}")
            return False
    
    def check_verification_during_execution(self):
        """Verifica verificações durante execução de caminho."""
        if self.verification_integration:
            return self.verification_integration.check_for_verification()
        return False
    
    def cleanup_verification(self):
        """Limpa sistema de verificação."""
        if self.verification_integration:
            self.verification_integration.stop_monitoring()
            self.verification_integration = None
            self.logger.info("🧹 Sistema de verificação limpo")