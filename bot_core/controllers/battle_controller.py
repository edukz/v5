"""
Battle Controller - MVC Controller para Sistema de Batalha
=========================================================

Controller responsável por gerenciar o sistema de batalha dentro da
arquitetura MVC do bot. Conecta a interface do usuário com a lógica
de negócio e mantém o estado centralizado.

Responsabilidades:
- Gerenciar instância única do BattleSystem
- Configurar componentes baseado em config.json
- Fornecer API simplificada para menus
- Integrar com outros controllers (movement, analytics)
- Persistir configurações e estado
"""

import json
import os
import logging
from typing import Dict, Any, Optional, List
from utils.unified_logging import get_module_logger
from utils.error_handler import StandardErrorHandler, log_errors

# Importar componentes de batalha
from battle.battle_system import BattleSystem, BattleConfig, BattleState
from battle.template_capture import TemplateCaptureSystem


class BattleController(StandardErrorHandler):
    """Controller MVC para o sistema de batalha."""
    
    _instance = None
    _battle_system = None
    
    def __new__(cls):
        """Implementa padrão Singleton."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.logger = get_module_logger(__name__, cls.__name__)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Inicializa o controller (apenas uma vez devido ao Singleton)."""
        if self._initialized:
            return
        
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        
        # Estado do controller
        self._initialized = True
        self.config_file = "config/config.json"
        self.templates_dir = "battle/templates"
        
        # Componentes
        self.template_capture = TemplateCaptureSystem(self.templates_dir)
        
        # Integração com outros controllers
        self.movement_controller = None
        self.analytics_controller = None
        self.playback_controller = None
        
        # Carregar configuração
        self.config = self._load_config()
        
        # Inicializar sistema de batalha
        self._battle_system = BattleSystem(self.config)
        
        self.logger.debug("BattleController inicializado")
    
    @property
    def battle_system(self) -> BattleSystem:
        """Retorna a instância do sistema de batalha."""
        return self._battle_system
    
    @log_errors("carregar_configuracao_batalha", reraise=False)
    def _load_config(self) -> BattleConfig:
        """Carrega configuração do arquivo config.json."""
        if not os.path.exists(self.config_file):
            self.handle_warning(
                "carregar_configuracao_batalha", 
                f"Arquivo de configuração não encontrado: {self.config_file}",
                {"config_file": self.config_file}
            )
            return BattleConfig()  # Configuração padrão
        
        with open(self.config_file, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
        
        # Extrair seção de batalha
        battle_config = config_data.get('battle', {})
        
        if not battle_config:
            self.handle_success(
                "carregar_configuracao_batalha",
                "Seção de batalha não encontrada, usando configuração padrão",
                level=logging.INFO
            )
            return BattleConfig()
        
        # Converter para BattleConfig
        config = BattleConfig()
        
        # Detecção
        detection = battle_config.get('detection', {})
        if 'region' in detection:
            config.detection_region = tuple(detection['region'])
        if 'min_pokemon_threshold' in detection:
            config.min_pokemon_threshold = detection['min_pokemon_threshold']
        if 'max_pokemon_threshold' in detection:
            config.max_pokemon_threshold = detection['max_pokemon_threshold']
        if 'detection_interval' in detection:
            config.detection_interval = detection['detection_interval']
        if 'confidence_threshold' in detection:
            config.confidence_threshold = detection['confidence_threshold']
        
        # Combate
        combat = battle_config.get('combat', {})
        if 'attack_keys' in combat:
            config.attack_keys = combat['attack_keys']
        if 'support_keys' in combat:
            config.support_keys = combat['support_keys']
        if 'attack_interval' in combat:
            config.attack_interval = combat['attack_interval']
        if 'cycle_delay' in combat:
            config.cycle_delay = combat['cycle_delay']
        if 'max_battle_duration' in combat:
            config.max_battle_duration = combat['max_battle_duration']
        
        # Integração
        integration = battle_config.get('integration', {})
        if 'pause_movement' in integration:
            config.pause_movement = integration['pause_movement']
        if 'auto_capture_after_battle' in integration:
            config.auto_capture_after_battle = integration['auto_capture_after_battle']
        if 'resume_delay' in integration:
            config.resume_delay = integration['resume_delay']
        
        self.handle_success(
            "carregar_configuracao_batalha",
            "Configuração de batalha carregada com sucesso",
            {"config_sections": list(battle_config.keys())},
            level=logging.DEBUG
        )
        return config
    
    def save_config(self) -> bool:
        """Salva configuração atual no arquivo config.json."""
        try:
            # Carregar config.json existente
            config_data = {}
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
            
            # Criar/atualizar seção de batalha
            battle_config = {
                'enabled': self.is_enabled(),
                'detection': {
                    'region': list(self.config.detection_region),
                    'min_pokemon_threshold': self.config.min_pokemon_threshold,
                    'max_pokemon_threshold': self.config.max_pokemon_threshold,
                    'detection_interval': self.config.detection_interval,
                    'confidence_threshold': self.config.confidence_threshold
                },
                'combat': {
                    'attack_keys': self.config.attack_keys,
                    'support_keys': self.config.support_keys,
                    'attack_interval': self.config.attack_interval,
                    'cycle_delay': self.config.cycle_delay,
                    'max_battle_duration': self.config.max_battle_duration
                },
                'integration': {
                    'pause_movement': self.config.pause_movement,
                    'auto_capture_after_battle': self.config.auto_capture_after_battle,
                    'resume_delay': self.config.resume_delay
                },
                'templates': {
                    'path': self.templates_dir,
                    'auto_scale': True,
                    'cache_enabled': True
                }
            }
            
            config_data['battle'] = battle_config
            
            # Salvar arquivo
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info("Configuração de batalha salva")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar configuração: {e}")
            return False
    
    def set_movement_controller(self, controller):
        """Define o controller de movimento para integração."""
        self.movement_controller = controller
        if self._battle_system:
            self._battle_system.set_movement_controller(controller)
        self.logger.debug("Controller de movimento integrado")
    
    def set_analytics_controller(self, controller):
        """Define o controller de analytics para integração."""
        self.analytics_controller = controller
        if self._battle_system:
            self._battle_system.set_analytics_manager(controller)
        self.logger.debug("Controller de analytics integrado")
    
    def set_playback_controller(self, controller):
        """Define o controller de playback para integração."""
        self.playback_controller = controller
        self.logger.debug("Controller de playback integrado")
    
    # ========== API de Templates ==========
    
    def start_template_capture(self) -> Optional[str]:
        """
        Inicia interface de captura drag-and-slide.
        
        Returns:
            str: Caminho do template capturado ou None se cancelado
        """
        try:
            self.logger.info("Iniciando captura de template")
            result = self.template_capture.start_capture_interface()
            
            if result:
                # Recarregar templates no sistema de batalha
                self._battle_system.detector.reload_templates()
                self.logger.info(f"Template capturado e sistema atualizado: {result}")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Erro na captura de template: {e}")
            return None
    
    def list_templates(self) -> List[Dict[str, Any]]:
        """Lista todos os templates disponíveis."""
        return self.template_capture.list_templates()
    
    def delete_template(self, name: str) -> bool:
        """
        Deleta um template.
        
        Args:
            name: Nome do template
            
        Returns:
            bool: True se deletado com sucesso
        """
        success = self.template_capture.delete_template(name)
        if success:
            # Recarregar templates no sistema
            self._battle_system.detector.reload_templates()
            self.logger.info(f"Template deletado: {name}")
        return success
    
    # ========== API de Configuração ==========
    
    def update_detection_region(self, region: tuple) -> bool:
        """
        Atualiza região de detecção.
        
        Args:
            region: (x, y, width, height)
        """
        try:
            self.config.detection_region = region
            self._battle_system.update_config(self.config)
            self.save_config()
            self.logger.info(f"Região de detecção atualizada: {region}")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao atualizar região: {e}")
            return False
    
    def update_pokemon_thresholds(self, min_threshold: int, max_threshold: int = None) -> bool:
        """
        Atualiza thresholds de quantidade de Pokémon.
        
        Args:
            min_threshold: Mínimo para iniciar batalha
            max_threshold: Máximo para considerar
        """
        try:
            self.config.min_pokemon_threshold = min_threshold
            if max_threshold:
                self.config.max_pokemon_threshold = max_threshold
            
            self._battle_system.update_config(self.config)
            self.save_config()
            self.logger.info(f"Thresholds atualizados: mín={min_threshold}, máx={self.config.max_pokemon_threshold}")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao atualizar thresholds: {e}")
            return False
    
    def update_attack_keys(self, attack_keys: List[str]) -> bool:
        """Atualiza teclas de ataque."""
        try:
            self.config.attack_keys = attack_keys
            self._battle_system.update_config(self.config)
            self.save_config()
            self.logger.info(f"Teclas de ataque atualizadas: {attack_keys}")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao atualizar teclas de ataque: {e}")
            return False
    
    def update_support_keys(self, support_keys: List[str]) -> bool:
        """Atualiza teclas de suporte."""
        try:
            self.config.support_keys = support_keys
            self._battle_system.update_config(self.config)
            self.save_config()
            self.logger.info(f"Teclas de suporte atualizadas: {support_keys}")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao atualizar teclas de suporte: {e}")
            return False
    
    def update_timings(self, attack_interval: float, cycle_delay: float) -> bool:
        """Atualiza timings de ataque."""
        try:
            self.config.attack_interval = attack_interval
            self.config.cycle_delay = cycle_delay
            self._battle_system.update_config(self.config)
            self.save_config()
            self.logger.info(f"Timings atualizados: ataque={attack_interval}s, ciclo={cycle_delay}s")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao atualizar timings: {e}")
            return False
    
    def update_integration_settings(self, pause_movement: bool = True, 
                                  auto_capture: bool = False, 
                                  resume_delay: float = 2.0) -> bool:
        """Atualiza configurações de integração."""
        try:
            self.config.pause_movement = pause_movement
            self.config.auto_capture_after_battle = auto_capture
            self.config.resume_delay = resume_delay
            self._battle_system.update_config(self.config)
            self.save_config()
            self.logger.info("Configurações de integração atualizadas")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao atualizar configurações de integração: {e}")
            return False
    
    # ========== API de Controle ==========
    
    def enable_battle_system(self) -> bool:
        """Ativa o sistema de batalha."""
        try:
            # Verificar se há templates
            templates = self.list_templates()
            if not templates:
                self.logger.warning("Nenhum template encontrado. Capture templates antes de ativar.")
                return False
            
            self._battle_system.enable()
            self.save_config()  # Salvar estado ativado
            self.logger.info("Sistema de batalha ativado")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao ativar sistema: {e}")
            return False
    
    def disable_battle_system(self) -> bool:
        """Desativa o sistema de batalha."""
        try:
            self._battle_system.disable()
            self.save_config()  # Salvar estado desativado
            self.logger.info("Sistema de batalha desativado")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao desativar sistema: {e}")
            return False
    
    def pause_battle_system(self) -> bool:
        """Pausa o sistema temporariamente."""
        try:
            self._battle_system.pause()
            self.logger.info("Sistema de batalha pausado")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao pausar sistema: {e}")
            return False
    
    def resume_battle_system(self) -> bool:
        """Retoma o sistema pausado."""
        try:
            self._battle_system.resume()
            self.logger.info("Sistema de batalha retomado")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao retomar sistema: {e}")
            return False
    
    def enable_background_mode(self, window_title: str = "PokeAlliance") -> bool:
        """Ativa modo background para hotkeys."""
        try:
            self._battle_system.hotkey_system.enable_background_mode(window_title)
            self.logger.info("Modo background ativado")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao ativar modo background: {e}")
            return False
    
    def disable_background_mode(self) -> bool:
        """Desativa modo background."""
        try:
            self._battle_system.hotkey_system.disable_background_mode()
            self.logger.info("Modo background desativado")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao desativar modo background: {e}")
            return False
    
    # ========== API de Status ==========
    
    def is_enabled(self) -> bool:
        """Verifica se o sistema está ativado."""
        return self._battle_system.is_enabled
    
    def is_running(self) -> bool:
        """Verifica se o sistema está executando."""
        return self._battle_system.is_running
    
    def get_current_state(self) -> str:
        """Retorna o estado atual do sistema."""
        return self._battle_system.current_state.name
    
    def get_full_status(self) -> Dict[str, Any]:
        """Retorna status completo do sistema."""
        status = self._battle_system.get_current_status()
        
        # Adicionar informações específicas do controller
        status.update({
            'controller_info': {
                'config_file': self.config_file,
                'templates_dir': self.templates_dir,
                'templates_count': len(self.list_templates()),
                'movement_integrated': self.movement_controller is not None,
                'analytics_integrated': self.analytics_controller is not None,
                'playback_integrated': self.playback_controller is not None
            },
            'config': {
                'detection_region': self.config.detection_region,
                'min_pokemon_threshold': self.config.min_pokemon_threshold,
                'attack_keys': self.config.attack_keys,
                'support_keys': self.config.support_keys,
                'attack_interval': self.config.attack_interval,
                'cycle_delay': self.config.cycle_delay,
                'pause_movement': self.config.pause_movement,
                'auto_capture': self.config.auto_capture_after_battle
            }
        })
        
        return status
    
    def get_recent_sessions(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Retorna sessões recentes de batalha."""
        return self._battle_system.get_recent_sessions(limit)
    
    def get_detection_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de detecção."""
        return self._battle_system.detector.get_detection_stats()
    
    def get_hotkey_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de hotkeys."""
        return self._battle_system.hotkey_system.get_execution_stats()
    
    # ========== API de Callbacks ==========
    
    def add_state_change_callback(self, callback):
        """Adiciona callback para mudanças de estado."""
        self._battle_system.add_state_change_callback(callback)
    
    def add_battle_start_callback(self, callback):
        """Adiciona callback para início de batalha."""
        self._battle_system.add_battle_start_callback(callback)
    
    def add_battle_end_callback(self, callback):
        """Adiciona callback para fim de batalha."""
        self._battle_system.add_battle_end_callback(callback)
    
    def add_error_callback(self, callback):
        """Adiciona callback para erros."""
        self._battle_system.add_error_callback(callback)
    
    # ========== API de Diagnóstico ==========
    
    def run_diagnostic(self) -> Dict[str, Any]:
        """Executa diagnóstico completo do sistema."""
        diagnostic = {
            'timestamp': '2025-06-03T14:30:00Z',  # Seria timestamp atual
            'overall_health': 'unknown',
            'components': {},
            'recommendations': []
        }
        
        try:
            # Verificar templates
            templates = self.list_templates()
            diagnostic['components']['templates'] = {
                'status': 'ok' if templates else 'warning',
                'count': len(templates),
                'message': f"{len(templates)} templates disponíveis" if templates else "Nenhum template encontrado"
            }
            
            if not templates:
                diagnostic['recommendations'].append("Capture templates usando o sistema drag-and-slide")
            
            # Verificar configuração
            diagnostic['components']['config'] = {
                'status': 'ok',
                'message': "Configuração carregada",
                'region': self.config.detection_region,
                'thresholds': f"{self.config.min_pokemon_threshold}-{self.config.max_pokemon_threshold}"
            }
            
            # Verificar sistema de batalha
            battle_status = self.get_full_status()
            diagnostic['components']['battle_system'] = {
                'status': 'ok' if not battle_status['stats']['errors_count'] else 'warning',
                'enabled': battle_status['enabled'],
                'running': battle_status['running'],
                'state': battle_status['current_state'],
                'errors': battle_status['stats']['errors_count']
            }
            
            # Verificar integrações
            integrations = []
            if self.movement_controller:
                integrations.append("movement")
            if self.analytics_controller:
                integrations.append("analytics")
            if self.playback_controller:
                integrations.append("playback")
            
            diagnostic['components']['integrations'] = {
                'status': 'ok',
                'active': integrations,
                'count': len(integrations)
            }
            
            # Determinar saúde geral
            error_count = sum(1 for comp in diagnostic['components'].values() 
                            if comp.get('status') == 'error')
            warning_count = sum(1 for comp in diagnostic['components'].values() 
                              if comp.get('status') == 'warning')
            
            if error_count > 0:
                diagnostic['overall_health'] = 'error'
            elif warning_count > 0:
                diagnostic['overall_health'] = 'warning'
            else:
                diagnostic['overall_health'] = 'ok'
            
        except Exception as e:
            diagnostic['overall_health'] = 'error'
            diagnostic['components']['diagnostic'] = {
                'status': 'error',
                'message': f"Erro durante diagnóstico: {e}"
            }
        
        return diagnostic


def main():
    """Função de teste do controller."""
    print("🎮 Testando Battle Controller...")
    
    controller = BattleController()
    
    # Mostrar status inicial
    status = controller.get_full_status()
    print(f"✅ Controller inicializado")
    print(f"   Estado: {status['current_state']}")
    print(f"   Templates: {status['controller_info']['templates_count']}")
    print(f"   Configuração: {status['config']['detection_region']}")
    
    # Testar diagnóstico
    diagnostic = controller.run_diagnostic()
    print(f"\n🏥 Diagnóstico:")
    print(f"   Saúde geral: {diagnostic['overall_health']}")
    print(f"   Componentes: {len(diagnostic['components'])}")
    
    if diagnostic['recommendations']:
        print(f"   Recomendações:")
        for rec in diagnostic['recommendations']:
            print(f"     • {rec}")


if __name__ == "__main__":
    main()