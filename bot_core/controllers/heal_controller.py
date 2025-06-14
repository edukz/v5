"""
Heal Controller
===============

Controlador para integração do sistema de heal com o bot principal.
"""

import time
from typing import Optional
import logging
from utils.logging_factory import get_module_logger
from heal.heal_system import HealSystem
from battle.battle_system import BattleSystem

class HealController:
    def __init__(self, battle_system: Optional[BattleSystem] = None):
        """
        Inicializa o controlador de heal.
        
        Args:
            battle_system: Sistema de batalha para integração
        """
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.heal_system = HealSystem()
        self.battle_system = battle_system
        self.is_integrated = False
        
        # Setup callbacks para integração com cavebot
        self.heal_system.set_callbacks(
            on_heal_start=self.on_heal_start,
            on_heal_complete=self.on_heal_complete,
            on_error=self.on_heal_error
        )
        
        self.logger.info("Heal Controller inicializado")
    
    def integrate_with_battle_system(self, battle_system: BattleSystem):
        """
        Integra com o sistema de batalha.
        
        Args:
            battle_system: Sistema de batalha
        """
        self.battle_system = battle_system
        self.is_integrated = True
        self.logger.info("Heal integrado com sistema de batalha")
    
    def configure_heal_region(self):
        """Abre interface para configurar região do HP."""
        try:
            self.heal_system.configure_region()
            return True
        except Exception as e:
            self.logger.error(f"Erro ao configurar região HP: {e}")
            return False
    
    def start_heal_monitoring(self):
        """Inicia monitoramento de HP."""
        try:
            if not self.heal_system.region_selector.get_hp_region():
                self.logger.warning("Região HP não configurada")
                return False
            
            self.heal_system.start_monitoring()
            self.logger.info("Monitoramento de heal iniciado pelo controller")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao iniciar monitoramento: {e}")
            return False
    
    def stop_heal_monitoring(self):
        """Para monitoramento de HP."""
        try:
            self.heal_system.stop_monitoring()
            self.logger.info("Monitoramento de heal parado pelo controller")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao parar monitoramento: {e}")
            return False
    
    def force_heal(self):
        """Força execução de heal."""
        try:
            self.heal_system.force_heal()
            self.logger.info("Heal forçado pelo controller")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao forçar heal: {e}")
            return False
    
    def get_heal_status(self) -> dict:
        """
        Retorna status do sistema de heal.
        
        Returns:
            Dicionário com status detalhado
        """
        try:
            base_status = self.heal_system.get_status()
            base_status.update({
                'controller_integrated': self.is_integrated,
                'battle_system_available': self.battle_system is not None
            })
            return base_status
        except Exception as e:
            logger.error(f"Erro ao obter status: {e}")
            return {'error': str(e)}
    
    def update_heal_settings(self, **kwargs):
        """
        Atualiza configurações do heal.
        
        Args:
            **kwargs: Configurações para atualizar
        """
        try:
            self.heal_system.update_settings(**kwargs)
            logger.info(f"Configurações de heal atualizadas: {kwargs}")
            return True
        except Exception as e:
            logger.error(f"Erro ao atualizar configurações: {e}")
            return False
    
    def test_heal_system(self):
        """
        Testa sistema de heal.
        
        Returns:
            Resultado do teste
        """
        try:
            from heal.heal_tester import HealTester, TKINTER_AVAILABLE
            
            if not TKINTER_AVAILABLE:
                logger.warning("Interface gráfica não disponível para teste")
                return False
            
            tester = HealTester()
            
            # Executar em thread separada para não bloquear
            import threading
            test_thread = threading.Thread(target=tester.run, daemon=True)
            test_thread.start()
            
            return True
        except Exception as e:
            logger.error(f"Erro ao abrir testador: {e}")
            return False
    
    def on_heal_start(self, current_hp: int, max_hp: int):
        """
        Callback quando heal inicia.
        
        Args:
            current_hp: HP atual
            max_hp: HP máximo
        """
        logger.info(f"HEAL INICIADO - HP: {current_hp}/{max_hp}")
        
        # Integração com sistema de batalha
        if self.battle_system and hasattr(self.battle_system, 'pause_battle'):
            try:
                self.battle_system.pause_battle()
                logger.debug("Sistema de batalha pausado para heal")
            except Exception as e:
                logger.warning(f"Erro ao pausar batalha: {e}")
    
    def on_heal_complete(self):
        """Callback quando heal completa."""
        logger.info("HEAL COMPLETADO")
        
        # Integração com sistema de batalha
        if self.battle_system and hasattr(self.battle_system, 'resume_battle'):
            try:
                # Aguardar um pouco antes de retomar
                time.sleep(1.0)
                self.battle_system.resume_battle()
                logger.debug("Sistema de batalha retomado após heal")
            except Exception as e:
                logger.warning(f"Erro ao retomar batalha: {e}")
    
    def on_heal_error(self, error_msg: str):
        """
        Callback para erros no heal.
        
        Args:
            error_msg: Mensagem de erro
        """
        logger.error(f"ERRO NO HEAL: {error_msg}")
        
        # Tentar retomar batalha mesmo com erro
        if self.battle_system and hasattr(self.battle_system, 'resume_battle'):
            try:
                self.battle_system.resume_battle()
                logger.debug("Sistema de batalha retomado após erro no heal")
            except Exception as e:
                logger.warning(f"Erro ao retomar batalha após erro: {e}")
    
    def is_heal_needed(self) -> Optional[bool]:
        """
        Verifica se heal é necessário no momento.
        
        Returns:
            True se heal necessário, False se não, None se não conseguir verificar
        """
        try:
            hp_image = self.heal_system.region_selector.capture_hp_region()
            if hp_image is None:
                return None
            
            hp_values = self.heal_system.ocr_reader.read_hp_from_region(hp_image)
            if hp_values is None:
                return None
            
            current_hp, max_hp = hp_values
            return self.heal_system.ocr_reader.should_heal(
                current_hp, max_hp, self.heal_system.heal_threshold
            )
        except Exception as e:
            logger.error(f"Erro ao verificar necessidade de heal: {e}")
            return None
    
    def get_current_hp(self) -> Optional[tuple]:
        """
        Obtém HP atual via OCR.
        
        Returns:
            Tupla (HP atual, HP máximo) ou None se não conseguir ler
        """
        try:
            hp_image = self.heal_system.region_selector.capture_hp_region()
            if hp_image is None:
                return None
            
            return self.heal_system.ocr_reader.read_hp_from_region(hp_image)
        except Exception as e:
            logger.error(f"Erro ao obter HP atual: {e}")
            return None