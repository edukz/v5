"""
Sistema de Heal Principal
========================

Sistema completo de cura integrado ao cavebot.
Funciona em paralelo ao sistema de cave hunting.
"""

import time
import threading
from typing import Optional, Callable
import logging
from utils.logging_factory import get_module_logger
from utils.error_handler import StandardErrorHandler, log_errors, log_operation
from utils.security_validator import validate_key_input, ValidationResult
from .ocr_reader import OCRReader
from .hp_region_selector import HPRegionSelector

class HealSystem(StandardErrorHandler):
    def __init__(self, config_path: str = "config/heal_config.json"):
        """
        Inicializa o sistema de heal.
        
        Args:
            config_path: Caminho para arquivo de configuração
        """
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.config_path = config_path
        self.ocr_reader = OCRReader()
        self.region_selector = HPRegionSelector(config_path)
        
        # Estados do sistema
        self.is_running = False
        self.is_healing = False
        self.heal_thread = None
        
        # Configurações
        self.heal_threshold = 0.3  # 30% HP para ativar heal
        self.check_interval = 2.0  # Intervalo entre verificações (segundos)
        self.heal_cooldown = 5.0   # Cooldown após heal (segundos)
        
        # Callbacks para integração com cavebot
        self.on_heal_start = None
        self.on_heal_complete = None
        self.on_error = None
        
        # Integração com sistemas externos
        self._battle_integration = None
        self._movement_controller = None
        
        # Última verificação
        self.last_heal_time = 0
        self.last_hp_check = 0
        
        self.handle_success("init_heal_system", "Sistema de heal inicializado")
    
    def set_callbacks(self, 
                     on_heal_start: Optional[Callable] = None,
                     on_heal_complete: Optional[Callable] = None,
                     on_error: Optional[Callable] = None):
        """
        Define callbacks para eventos do sistema de heal.
        
        Args:
            on_heal_start: Chamado quando heal inicia
            on_heal_complete: Chamado quando heal termina
            on_error: Chamado em caso de erro
        """
        self.on_heal_start = on_heal_start
        self.on_heal_complete = on_heal_complete
        self.on_error = on_error
    
    def configure_region(self):
        """Abre interface para configurar região do HP."""
        def region_callback(region):
            self.logger.info(f"Nova região HP configurada: {region}")
        
        self.region_selector.open_selector_gui(region_callback)
    
    def start_monitoring(self):
        """Inicia monitoramento de HP em thread separada."""
        if self.is_running:
            self.logger.warning("Sistema de heal já está rodando")
            return
        
        if not self.region_selector.get_hp_region():
            self.logger.error("Região HP não configurada. Configure primeiro.")
            if self.on_error:
                self.on_error("Região HP não configurada")
            return
        
        self.is_running = True
        self.heal_thread = threading.Thread(target=self._monitor_hp, daemon=True)
        self.heal_thread.start()
        self.logger.info("Monitoramento de HP iniciado")
    
    def stop_monitoring(self):
        """Para monitoramento de HP."""
        self.is_running = False
        if self.heal_thread and self.heal_thread.is_alive():
            self.heal_thread.join(timeout=2.0)
        self.logger.info("Monitoramento de HP parado")
    
    def _monitor_hp(self):
        """Loop principal de monitoramento (roda em thread separada)."""
        while self.is_running:
            try:
                current_time = time.time()
                
                # Verificar se está em cooldown
                if current_time - self.last_heal_time < self.heal_cooldown:
                    time.sleep(0.5)
                    continue
                
                # Verificar HP periodicamente
                if current_time - self.last_hp_check >= self.check_interval:
                    self._check_hp()
                    self.last_hp_check = current_time
                
                time.sleep(0.1)  # Pequeno delay para não sobrecarregar CPU
                
            except Exception as e:
                self.logger.error(f"Erro no monitoramento de HP: {e}")
                if self.on_error:
                    self.on_error(f"Erro no monitoramento: {e}")
                time.sleep(1.0)
    
    def _check_hp(self):
        """Verifica HP atual e decide se deve curar."""
        try:
            # Capturar região HP
            hp_image = self.region_selector.capture_hp_region()
            if hp_image is None:
                self.logger.warning("Não foi possível capturar região HP")
                return
            
            # Ler HP via OCR
            hp_values = self.ocr_reader.read_hp_from_region(hp_image)
            if hp_values is None:
                self.logger.debug("HP não detectado na verificação")
                return
            
            current_hp, max_hp = hp_values
            hp_percentage = self.ocr_reader.calculate_hp_percentage(current_hp, max_hp)
            
            self.logger.debug(f"HP atual: {current_hp}/{max_hp} ({hp_percentage*100:.1f}%)")
            
            # Verificar se precisa curar
            if self.ocr_reader.should_heal(current_hp, max_hp, self.heal_threshold):
                self._trigger_heal(current_hp, max_hp)
            
        except Exception as e:
            self.logger.error(f"Erro ao verificar HP: {e}")
    
    def _trigger_heal(self, current_hp: int, max_hp: int):
        """
        Inicia processo de cura.
        
        Args:
            current_hp: HP atual
            max_hp: HP máximo
        """
        if self.is_healing:
            self.logger.debug("Heal já em andamento, ignorando")
            return
        
        self.logger.info(f"Iniciando heal - HP: {current_hp}/{max_hp}")
        self.is_healing = True
        self.last_heal_time = time.time()
        
        try:
            # Callback de início
            if self.on_heal_start:
                self.on_heal_start(current_hp, max_hp)
            
            # Executar sequência de heal
            self._execute_heal_sequence()
            
            # Callback de conclusão
            if self.on_heal_complete:
                self.on_heal_complete()
            
            self.logger.info("Heal concluído com sucesso")
            
        except Exception as e:
            self.logger.error(f"Erro durante heal: {e}")
            if self.on_error:
                self.on_error(f"Erro no heal: {e}")
        finally:
            self.is_healing = False
    
    def _execute_heal_sequence(self):
        """
        Executa a sequência completa de heal.
        
        Sequência:
        1. Parar cavebot
        2. Limpar pokémons selvagens
        3. Verificar se não há batalha ativa
        4. Trocar para pokémon de heal
        5. Usar skill de cura
        6. Usar hotkey para resetar cooldown
        7. Trocar para pokémon de ataque
        8. Retomar cavebot
        """
        self.logger.info("Executando sequência de heal...")
        
        # 1. Parar cavebot
        self._stop_cavebot()
        time.sleep(0.5)
        
        # 2. Limpar pokémons selvagens (atacar até limpar)
        self._clear_wild_pokemon()
        time.sleep(1.0)
        
        # 3. Verificar batalha
        if self._is_in_battle():
            self.logger.warning("Ainda em batalha, aguardando...")
            self._wait_battle_end()
        
        # 4. Trocar para pokémon de heal
        self._switch_to_heal_pokemon()
        time.sleep(1.0)
        
        # 5. Usar skill de cura
        self._use_heal_skill()
        time.sleep(2.0)
        
        # 6. Resetar cooldown
        self._reset_heal_cooldown()
        time.sleep(1.0)
        
        # 7. Trocar para pokémon de ataque
        self._switch_to_attack_pokemon()
        time.sleep(1.0)
        
        # 8. Retomar cavebot
        self._resume_cavebot()
        
        self.logger.info("Sequência de heal finalizada")
    
    def _stop_cavebot(self):
        """Para o sistema de cavebot."""
        self.logger.debug("Parando cavebot...")
        try:
            # Integrar com sistema de batalha/movimento existente
            from utils.battle_integration import BattleIntegration
            
            # Se há integração de batalha ativa, pausar
            battle_integration = getattr(self, '_battle_integration', None)
            if battle_integration and hasattr(battle_integration, 'pause_for_battle'):
                battle_integration.pause_for_battle()
                self.logger.info("Sistema de batalha pausado para heal")
            
            # Tentar parar movimento através do controller se disponível
            from bot_core.controllers.battle_controller import BattleController
            battle_controller = BattleController()
            if hasattr(battle_controller, 'movement_controller'):
                movement_controller = battle_controller.movement_controller
                if movement_controller and hasattr(movement_controller, 'stop'):
                    movement_controller.stop()
                    self.logger.info("Sistema de movimento pausado")
            
            time.sleep(0.5)  # Aguardar estabilização
            
        except ImportError:
            self.logger.warning("Sistema de batalha/movimento não disponível - usando fallback")
            # Fallback: tentar pressionar tecla para parar movimento (ESC ou SPACE)
            self._press_key('SPACE')
            time.sleep(0.2)
        except Exception as e:
            self.logger.error(f"Erro ao parar cavebot: {e}")
            # Fallback em caso de erro
            self._press_key('SPACE')
    
    def _clear_wild_pokemon(self):
        """Limpa pokémons selvagens da tela."""
        self.logger.debug("Limpando pokémons selvagens...")
        try:
            config = self._load_config()
            clear_attack_key = config.get('clear_attack_key', 'R')  # Tecla de ataque para limpar
            max_clear_attempts = config.get('max_clear_attempts', 5)
            clear_interval = config.get('clear_interval', 0.8)
            
            self.logger.info(f"Iniciando limpeza de pokémons selvagens (máx {max_clear_attempts} ataques)")
            
            for attempt in range(max_clear_attempts):
                # Pressionar tecla de ataque
                self._press_key(clear_attack_key)
                self.logger.debug(f"Ataque {attempt + 1}/{max_clear_attempts} executado")
                
                # Aguardar entre ataques
                time.sleep(clear_interval)
                
                # Verificar se ainda está em batalha (se há detector disponível)
                if not self._is_in_battle():
                    self.logger.info(f"Área limpa após {attempt + 1} ataques")
                    break
            else:
                self.logger.warning(f"Limpeza finalizada após {max_clear_attempts} tentativas")
                
            # Aguardar estabilização final
            time.sleep(1.0)
            
        except Exception as e:
            self.logger.error(f"Erro durante limpeza de pokémons: {e}")
            # Fallback: ataque simples
            self._press_key('R')
            time.sleep(1.0)
    
    def _is_in_battle(self) -> bool:
        """
        Verifica se está em batalha.
        
        Returns:
            True se estiver em batalha
        """
        self.logger.debug("Verificando se está em batalha...")
        try:
            # Tentar usar sistema de batalha existente
            from utils.battle_integration import BattleIntegration
            
            # Se há integração de batalha disponível, usar
            battle_integration = getattr(self, '_battle_integration', None)
            if battle_integration and hasattr(battle_integration, 'is_in_battle'):
                in_battle = battle_integration.is_in_battle()
                self.logger.debug(f"Status de batalha via integração: {in_battle}")
                return in_battle
            
            # Fallback: tentar via controller
            from bot_core.controllers.battle_controller import BattleController
            battle_controller = BattleController()
            
            if hasattr(battle_controller, 'get_full_status'):
                status = battle_controller.get_full_status()
                if status and status.get('is_enabled'):
                    state = status.get('current_state', 'IDLE')
                    in_battle = state in ['BATTLE_START', 'BATTLING', 'BATTLE_END', 'DETECTING']
                    self.logger.debug(f"Status de batalha via controller - Estado: {state}, Em batalha: {in_battle}")
                    return in_battle
            
            # Fallback final: assumir que não está em batalha
            self.logger.debug("Sistema de batalha não disponível - assumindo fora de batalha")
            return False
            
        except ImportError:
            self.logger.debug("Sistema de batalha não disponível - assumindo fora de batalha")
            return False
        except Exception as e:
            self.logger.warning(f"Erro ao verificar status de batalha: {e}")
            return False
    
    def _wait_battle_end(self, timeout: float = 30.0):
        """
        Aguarda fim da batalha.
        
        Args:
            timeout: Timeout em segundos
        """
        self.logger.debug("Aguardando fim da batalha...")
        start_time = time.time()
        while self._is_in_battle() and (time.time() - start_time) < timeout:
            time.sleep(0.5)
    
    def _switch_to_heal_pokemon(self):
        """Troca para pokémon de heal."""
        self.logger.debug("Trocando para pokémon de heal...")
        try:
            config = self._load_config()
            heal_key = config.get('heal_pokemon_key', 'F1')
            self._press_key(heal_key)
            self.logger.info(f"Pressionou tecla para pokémon de heal: {heal_key}")
        except Exception as e:
            self.logger.error(f"Erro ao trocar para pokémon de heal: {e}")
    
    def _use_heal_skill(self):
        """Usa skill de cura."""
        self.logger.debug("Usando skill de cura...")
        try:
            config = self._load_config()
            heal_skill_key = config.get('heal_skill_key', 'Q')
            self._press_key(heal_skill_key)
            self.logger.info(f"Pressionou tecla de heal: {heal_skill_key}")
        except Exception as e:
            self.logger.error(f"Erro ao usar skill de heal: {e}")
    
    def _reset_heal_cooldown(self):
        """Reseta cooldown do pokémon de cura."""
        self.logger.debug("Resetando cooldown...")
        try:
            config = self._load_config()
            cooldown_key = config.get('cooldown_reset_key', 'F5')
            self._press_key(cooldown_key)
            self.logger.info(f"Pressionou tecla de reset cooldown: {cooldown_key}")
        except Exception as e:
            self.logger.error(f"Erro ao resetar cooldown: {e}")
    
    def _switch_to_attack_pokemon(self):
        """Troca para pokémon de ataque."""
        self.logger.debug("Trocando para pokémon de ataque...")
        try:
            config = self._load_config()
            attack_key = config.get('attack_pokemon_key', 'F2')
            self._press_key(attack_key)
            self.logger.info(f"Pressionou tecla para pokémon de ataque: {attack_key}")
        except Exception as e:
            self.logger.error(f"Erro ao trocar para pokémon de ataque: {e}")
    
    def _load_config(self) -> dict:
        """Carrega configuração do arquivo JSON."""
        try:
            import json
            with open(self.config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Erro ao carregar configuração: {e}")
            return {
                'heal_pokemon_key': 'F1',
                'attack_pokemon_key': 'F2',
                'heal_skill_key': 'Q',
                'cooldown_reset_key': 'F5',
                'clear_attack_key': 'R',
                'max_clear_attempts': 5,
                'clear_interval': 0.8
            }
    
    def _press_key(self, key: str):
        """
        Pressiona uma tecla de forma segura usando validação.
        
        Args:
            key: Tecla para pressionar (ex: 'F1', 'Q', 'SPACE')
        """
        try:
            import pyautogui
            
            # Mapear teclas especiais
            key_mapping = {
                'SPACE': 'space',
                'ENTER': 'enter',
                'TAB': 'tab',
                'ESC': 'escape',
                'SHIFT': 'shift',
                'CTRL': 'ctrl',
                'ALT': 'alt'
            }
            
            # Converter tecla para formato pyautogui
            mapped_key = key_mapping.get(key.upper(), key.lower())
            
            # Validar tecla usando sistema de segurança
            validation_result = validate_key_input(mapped_key)
            if not validation_result.is_valid:
                self.logger.error(f"Tecla rejeitada por validação de segurança: {key} -> {validation_result.error_message}")
                return
            
            # Usar tecla validada
            validated_key = validation_result.sanitized_value
            
            # Pressionar tecla
            pyautogui.press(validated_key)
            self.logger.debug(f"Tecla pressionada com segurança: {key} -> {validated_key}")
            
        except ImportError:
            self.logger.error("pyautogui não disponível - não é possível pressionar teclas")
        except Exception as e:
            self.logger.error(f"Erro ao pressionar tecla {key}: {e}")
    
    def _resume_cavebot(self):
        """Retoma o sistema de cavebot."""
        self.logger.debug("Retomando cavebot...")
        try:
            # Integrar com sistema de batalha/movimento existente
            from utils.battle_integration import BattleIntegration
            
            # Se há integração de batalha ativa, retomar
            battle_integration = getattr(self, '_battle_integration', None)
            if battle_integration and hasattr(battle_integration, 'resume_after_battle'):
                battle_integration.resume_after_battle()
                self.logger.info("Sistema de batalha retomado após heal")
            
            # Aguardar estabilização
            time.sleep(0.5)
            
            self.logger.info("Sistema retomado com sucesso")
            
        except ImportError:
            self.logger.warning("Sistema de batalha/movimento não disponível")
        except Exception as e:
            self.logger.error(f"Erro ao retomar cavebot: {e}")
    
    def force_heal(self):
        """Força execução de heal manualmente."""
        if self.is_healing:
            self.logger.warning("Heal já em andamento")
            return
        
        self.logger.info("Heal forçado pelo usuário")
        self._trigger_heal(0, 100)  # Valores dummy
    
    def get_status(self) -> dict:
        """
        Retorna status atual do sistema.
        
        Returns:
            Dicionário com informações do sistema
        """
        return {
            'is_running': self.is_running,
            'is_healing': self.is_healing,
            'heal_threshold': self.heal_threshold,
            'check_interval': self.check_interval,
            'region_configured': self.region_selector.get_hp_region() is not None,
            'last_heal_time': self.last_heal_time,
            'last_hp_check': self.last_hp_check
        }
    
    def update_settings(self, heal_threshold: Optional[float] = None,
                       check_interval: Optional[float] = None,
                       heal_cooldown: Optional[float] = None):
        """
        Atualiza configurações do sistema.
        
        Args:
            heal_threshold: Novo threshold de HP (0.0 a 1.0)
            check_interval: Novo intervalo de verificação (segundos)
            heal_cooldown: Novo cooldown de heal (segundos)
        """
        if heal_threshold is not None:
            self.heal_threshold = max(0.0, min(1.0, heal_threshold))
            self.logger.info(f"Threshold de heal atualizado: {self.heal_threshold*100:.1f}%")
        
        if check_interval is not None:
            self.check_interval = max(0.5, check_interval)
            self.logger.info(f"Intervalo de verificação atualizado: {self.check_interval}s")
        
        if heal_cooldown is not None:
            self.heal_cooldown = max(1.0, heal_cooldown)
            self.logger.info(f"Cooldown de heal atualizado: {self.heal_cooldown}s")
    
    def set_battle_integration(self, battle_integration):
        """
        Configura integração com sistema de batalha.
        
        Args:
            battle_integration: Instância de BattleIntegration
        """
        self._battle_integration = battle_integration
        self.logger.info("Integração com sistema de batalha configurada")
    
    def set_movement_controller(self, movement_controller):
        """
        Configura integração com controlador de movimento.
        
        Args:
            movement_controller: Instância de MovementController
        """
        self._movement_controller = movement_controller
        self.logger.info("Integração com sistema de movimento configurada")