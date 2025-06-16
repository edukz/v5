"""
Battle Integration for Cave Hunting
===================================

Integra o sistema de batalha automática com o cave hunting,
permitindo detecção e combate automático durante a execução
de caminhos.
"""

import time
import threading
from typing import Optional, Dict, Any
from utils.unified_logging import get_logger
from bot_core.controllers.battle_controller import BattleController


class BattleIntegration:
    """Gerencia a integração do sistema de batalha com cave hunting."""
    
    def __init__(self):
        """Inicializa a integração de batalha."""
        self.logger = get_logger(__name__)
        self.battle_controller = BattleController()
        self.is_active = False
        self.movement_paused = False
        self.battle_thread = None
        
        # Verificar se há templates configurados
        templates = self.battle_controller.list_templates()
        if not templates:
            self.logger.warning("⚠️ Nenhum template de batalha configurado!")
            self.logger.info("Configure templates no Menu Principal → 3 → 1")
        else:
            self.logger.debug(f"✅ {len(templates)} templates de batalha carregados")
            
            # Verificar se o sistema está habilitado no config
            config = self.battle_controller.config
            if config and hasattr(config, 'enabled') and config.enabled:
                self.logger.debug("⚔️ Sistema de batalha já está ativo")
            else:
                self.logger.debug("⚔️ Sistema de batalha disponível (inativo)")
    
    def start(self, movement_manager=None):
        """
        Inicia o sistema de batalha integrado.
        
        Args:
            movement_manager: Gerenciador de movimento para pausar durante batalhas
        """
        if self.is_active:
            self.logger.warning("Sistema de batalha já está ativo")
            return
            
        try:
            # Verificar se há templates
            if not self.battle_controller.list_templates():
                self.logger.warning("Não é possível iniciar sem templates configurados")
                return
                
            # Integrar com movimento se disponível
            if movement_manager:
                self.battle_controller.set_movement_controller(movement_manager)
                self.logger.debug("✅ Integração com movimento configurada")
            
            # Ativar sistema de batalha
            if self.battle_controller.enable_battle_system():
                self.is_active = True
                self.logger.info("⚔️ Sistema de batalha ATIVADO para cave hunting")
                
                # Iniciar thread de monitoramento
                self.battle_thread = threading.Thread(
                    target=self._monitor_battles,
                    daemon=True
                )
                self.battle_thread.start()
            else:
                self.logger.error("❌ Falha ao ativar sistema de batalha")
                
        except Exception as e:
            self.logger.error(f"Erro ao iniciar integração de batalha: {e}")
    
    def stop(self):
        """Para o sistema de batalha integrado."""
        if not self.is_active:
            return
            
        try:
            self.is_active = False
            
            # Desativar sistema de batalha
            if self.battle_controller.disable_battle_system():
                self.logger.info("⚔️ Sistema de batalha DESATIVADO")
            
            # Aguardar thread terminar
            if self.battle_thread and self.battle_thread.is_alive():
                self.battle_thread.join(timeout=2.0)
                
        except Exception as e:
            self.logger.error(f"Erro ao parar integração de batalha: {e}")
    
    def _monitor_battles(self):
        """Thread de monitoramento de batalhas."""
        self.logger.debug("Thread de monitoramento de batalhas iniciada")
        
        while self.is_active:
            try:
                # Obter status do sistema
                status = self.battle_controller.get_full_status()
                
                if status and status.get('is_enabled'):
                    state = status.get('current_state', 'IDLE')
                    
                    # Log de estado periodicamente (a cada 30s)
                    if int(time.time()) % 30 == 0:
                        stats = status.get('stats', {})
                        self.logger.debug(
                            f"Battle Status - Estado: {state}, "
                            f"Batalhas: {stats.get('battles_started', 0)}, "
                            f"Detecções: {stats.get('pokemon_detected', 0)}"
                        )
                
                # Pequeno delay para não sobrecarregar
                time.sleep(1.0)
                
            except Exception as e:
                self.logger.error(f"Erro no monitoramento de batalhas: {e}")
                time.sleep(5.0)  # Delay maior em caso de erro
    
    def pause_for_battle(self):
        """Callback para quando uma batalha iniciar."""
        self.movement_paused = True
        self.logger.info("🛑 Movimento pausado para batalha")
    
    def resume_after_battle(self):
        """Callback para quando uma batalha terminar."""
        self.movement_paused = False
        self.logger.info("▶️ Movimento retomado após batalha")
    
    def get_status(self) -> Dict[str, Any]:
        """
        Retorna status da integração de batalha.
        
        Returns:
            Dicionário com informações de status
        """
        try:
            controller_status = self.battle_controller.get_full_status()
            
            return {
                'integration_active': self.is_active,
                'movement_paused': self.movement_paused,
                'battle_system': controller_status
            }
        except Exception as e:
            self.logger.error(f"Erro ao obter status: {e}")
            return {
                'integration_active': self.is_active,
                'movement_paused': self.movement_paused,
                'error': str(e)
            }
    
    def is_in_battle(self) -> bool:
        """
        Verifica se está em batalha no momento.
        
        Returns:
            True se em batalha, False caso contrário
        """
        try:
            status = self.battle_controller.get_full_status()
            if status and status.get('is_enabled'):
                state = status.get('current_state', 'IDLE')
                return state in ['BATTLE_START', 'BATTLING', 'BATTLE_END']
            return False
        except:
            return False