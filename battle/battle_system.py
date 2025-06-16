"""
Sistema Central de Batalha Automática
=====================================

Coordenador central que orquestra todos os componentes do sistema de batalha.
Implementa máquina de estados robusta, integração com movimento e analytics
avançados de performance.

Estados do Sistema:
- IDLE: Aguardando condições para batalha
- DETECTING: Monitorando e contando Pokémon
- BATTLE_START: Iniciando procedimentos de batalha
- BATTLING: Executando sequências de ataque
- BATTLE_END: Finalizando batalha e limpeza
- ERROR: Estado de erro com recovery automático

Integração:
- VisualBattleDetector: Detecção de Pokémon
- HotkeySystem: Execução de ataques
- MovementSystem: Pausa/retoma movimento
- Analytics: Coleta de métricas
"""

import time
import threading
import logging
import numpy as np
from enum import Enum, auto
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import json
from contextlib import contextmanager

from battle.battle_detector import VisualBattleDetector, DetectionResult
from battle.fallback_detector import SmartBattleDetector
from battle.hotkey_system import HotkeySystem
from utils.unified_logging import get_module_logger
from utils.error_handler import StandardErrorHandler, log_errors, log_operation


class BattleState(Enum):
    """Estados possíveis do sistema de batalha."""
    IDLE = auto()           # Aguardando
    DETECTING = auto()      # Monitorando Pokémon
    BATTLE_START = auto()   # Iniciando batalha
    BATTLING = auto()       # Em batalha
    BATTLE_END = auto()     # Finalizando batalha
    ERROR = auto()          # Estado de erro
    PAUSED = auto()         # Sistema pausado


@dataclass
class BattleConfig:
    """Configurações do sistema de batalha."""
    # Detecção
    detection_region: tuple = (1727, 375, 175, 380)
    min_pokemon_threshold: int = 8
    max_pokemon_threshold: int = 20
    detection_interval: float = 0.5
    confidence_threshold: float = 0.75
    
    # Combate
    attack_keys: List[str] = field(default_factory=lambda: ["F1", "F2", "F3", "F4", "F5"])
    support_keys: List[str] = field(default_factory=lambda: ["space"])
    attack_interval: float = 0.8
    cycle_delay: float = 1.0
    max_battle_duration: float = 300.0  # 5 minutos
    
    # Integração
    pause_movement: bool = True
    auto_capture_after_battle: bool = False
    resume_delay: float = 2.0
    
    # Recovery
    max_consecutive_errors: int = 5
    error_recovery_delay: float = 10.0
    auto_restart_after_error: bool = True


@dataclass
class BattleStats:
    """Estatísticas de batalha."""
    battles_started: int = 0
    battles_completed: int = 0
    battles_failed: int = 0
    total_battle_time: float = 0.0
    avg_battle_duration: float = 0.0
    pokemon_detected_total: int = 0
    hotkeys_sent_total: int = 0
    auto_captures_total: int = 0
    errors_count: int = 0
    uptime: float = 0.0
    start_time: Optional[datetime] = None


@dataclass
class BattleSession:
    """Dados de uma sessão de batalha."""
    session_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    pokemon_count_start: int = 0
    pokemon_count_end: int = 0
    hotkeys_sent: int = 0
    duration: float = 0.0
    success: bool = False
    error_message: str = ""


class BattleSystem(StandardErrorHandler):
    """Sistema central de coordenação de batalha."""
    
    def __init__(self, config: Optional[BattleConfig] = None):
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        
        # Configuração
        self.config = config or BattleConfig()
        
        # Componentes principais
        primary_detector = VisualBattleDetector()
        self.detector = SmartBattleDetector(primary_detector)  # Usar detector com fallback
        self.hotkey_system = HotkeySystem()
        
        # Estado do sistema
        self.current_state = BattleState.IDLE
        self.previous_state = BattleState.IDLE
        self.state_start_time: Optional[float] = None
        
        # Threads e controle
        self.main_thread: Optional[threading.Thread] = None
        self.is_running = False
        self.is_enabled = False
        self.stop_event = threading.Event()
        
        # Thread safety - Locks para proteger estado compartilhado
        self._state_lock = threading.RLock()  # Para mudanças de estado
        self._session_lock = threading.RLock()  # Para sessão atual
        self._stats_lock = threading.RLock()  # Para estatísticas
        self._control_lock = threading.RLock()  # Para is_running/is_enabled
        
        # Sessão atual
        self.current_session: Optional[BattleSession] = None
        self.session_history: List[BattleSession] = []
        
        # Estatísticas
        self.stats = BattleStats(start_time=datetime.now())
        self.consecutive_errors = 0
        self.last_error_time: Optional[float] = None
        self.total_detections = 0
        
        # Callbacks e eventos
        self.state_change_callbacks: List[Callable] = []
        self.battle_start_callbacks: List[Callable] = []
        self.battle_end_callbacks: List[Callable] = []
        self.error_callbacks: List[Callable] = []
        
        # Integração com outros sistemas
        self.movement_controller = None
        self.analytics_manager = None
        
        self._setup_components()
        self.logger.debug("Sistema de batalha inicializado")
    
    @contextmanager
    def _state_context(self):
        """Context manager para operações thread-safe de estado."""
        with self._state_lock:
            yield
    
    @contextmanager 
    def _session_context(self):
        """Context manager para operações thread-safe de sessão."""
        with self._session_lock:
            yield
    
    @contextmanager
    def _stats_context(self):
        """Context manager para operações thread-safe de estatísticas."""
        with self._stats_lock:
            yield
    
    def get_current_state(self) -> BattleState:
        """Retorna o estado atual de forma thread-safe."""
        with self._state_lock:
            return self.current_state
    
    def is_system_enabled(self) -> bool:
        """Verifica se o sistema está habilitado de forma thread-safe."""
        with self._control_lock:
            return self.is_enabled
    
    def is_system_running(self) -> bool:
        """Verifica se o sistema está rodando de forma thread-safe."""
        with self._control_lock:
            return self.is_running
    
    def get_current_session_info(self) -> Optional[Dict[str, Any]]:
        """Retorna informações da sessão atual de forma thread-safe."""
        with self._session_lock:
            if not self.current_session:
                return None
            return {
                'session_id': self.current_session.session_id,
                'start_time': self.current_session.start_time,
                'pokemon_count_start': self.current_session.pokemon_count_start,
                'duration': (datetime.now() - self.current_session.start_time).total_seconds()
            }
    
    def _setup_components(self):
        """Configura os componentes baseado na configuração."""
        # Configurar detector
        self.detector.set_detection_region(self.config.detection_region)
        self.detector.set_pokemon_thresholds(
            self.config.min_pokemon_threshold,
            self.config.max_pokemon_threshold
        )
        self.detector.add_detection_callback(self._on_detection_result)
        
        # Configurar sistema de hotkeys
        self.hotkey_system.configure_attack_keys(self.config.attack_keys)
        self.hotkey_system.configure_support_keys(self.config.support_keys)
        self.hotkey_system.configure_timings(
            self.config.attack_interval,
            self.config.cycle_delay
        )
        
        # Callbacks do sistema de hotkeys
        self.hotkey_system.on_sequence_start.append(self._on_hotkey_sequence_start)
        self.hotkey_system.on_sequence_complete.append(self._on_hotkey_sequence_complete)
        self.hotkey_system.on_error.append(self._on_hotkey_error)
    
    def set_movement_controller(self, controller):
        """Define o controller de movimento para integração."""
        self.movement_controller = controller
        self.logger.debug("Controller de movimento integrado")
    
    def set_analytics_manager(self, manager):
        """Define o manager de analytics para coleta de dados."""
        self.analytics_manager = manager
        self.logger.debug("Analytics manager integrado")
    
    def update_config(self, new_config: BattleConfig):
        """Atualiza configuração do sistema."""
        old_enabled = self.is_enabled
        
        # Parar temporariamente se estiver rodando
        if self.is_enabled:
            self.disable()
        
        self.config = new_config
        self._setup_components()
        
        # Reiniciar se estava ativo
        if old_enabled:
            self.enable()
        
        self.logger.info("Configuração atualizada")
    
    def enable(self):
        """Ativa o sistema de batalha de forma thread-safe."""
        with self._control_lock:
            if self.is_enabled:
                self.logger.warning("Sistema já está ativo")
                return
            
            self.is_enabled = True
            self.is_running = True
            self.stop_event.clear()
            
            # Resetar estatísticas (thread-safe)
            with self._stats_lock:
                self.stats.start_time = datetime.now()
            
            # Iniciar thread principal
            self.main_thread = threading.Thread(target=self._main_loop, daemon=True)
            self.main_thread.start()
            
            # Iniciar detecção
            self.detector.start_continuous_detection()
            
            self._change_state(BattleState.DETECTING)
            self.logger.info("Sistema de batalha ativado")
    
    def disable(self):
        """Desativa o sistema de batalha de forma thread-safe."""
        with self._control_lock:
            if not self.is_enabled:
                return
            
            self.is_enabled = False
            self.is_running = False
            self.stop_event.set()
            
            # Parar componentes
            self.detector.stop_continuous_detection()
            self.hotkey_system.stop_execution()
            
            # Finalizar sessão se estiver ativa (thread-safe)
            with self._session_lock:
                if self.current_session:
                    self._end_current_session(success=False, error="Sistema desativado")
            
            # Aguardar thread principal
            if self.main_thread and self.main_thread.is_alive():
                self.main_thread.join(timeout=3.0)
            
            self._change_state(BattleState.IDLE)
            self.logger.info("Sistema de batalha desativado")
    
    def pause(self):
        """Pausa o sistema temporariamente de forma thread-safe."""
        with self._state_lock:
            if self.current_state != BattleState.BATTLING:
                self._change_state(BattleState.PAUSED)
                self.hotkey_system.pause_execution()
                self.logger.info("Sistema pausado")
    
    def resume(self):
        """Retoma o sistema pausado de forma thread-safe."""
        with self._state_lock:
            if self.current_state == BattleState.PAUSED:
                self._change_state(BattleState.DETECTING)
                self.hotkey_system.resume_execution()
                self.logger.info("Sistema retomado")
    
    @log_errors("main_loop", reraise=False)
    def _main_loop(self):
        """Loop principal do sistema com verificações thread-safe."""
        with log_operation("battle_system_main_loop", self.logger, level=logging.DEBUG):
            while True:
                # Verificação thread-safe do estado de execução
                with self._control_lock:
                    if not self.is_running or self.stop_event.is_set():
                        break
                
                self._update_state_machine()
                self._update_statistics()
                
                # Verificar timeouts e condições de erro
                self._check_timeouts()
                self._check_error_conditions()
                
                # Sleep curto para não sobrecarregar CPU
                time.sleep(0.1)
    
    def _update_state_machine(self):
        """Atualiza a máquina de estados."""
        if self.current_state == BattleState.DETECTING:
            self._handle_detecting_state()
        elif self.current_state == BattleState.BATTLE_START:
            self._handle_battle_start_state()
        elif self.current_state == BattleState.BATTLING:
            self._handle_battling_state()
        elif self.current_state == BattleState.BATTLE_END:
            self._handle_battle_end_state()
        elif self.current_state == BattleState.ERROR:
            self._handle_error_state()
    
    def _handle_detecting_state(self):
        """Lida com estado de detecção."""
        # Verificar se deve iniciar batalha
        if self.detector.should_start_battle():
            last_result = self.detector.last_detection_result
            if last_result and last_result.pokemon_count >= self.config.min_pokemon_threshold:
                self.logger.info(f"Condição de batalha atingida: {last_result.pokemon_count} Pokémon detectados")
                self._change_state(BattleState.BATTLE_START)
    
    def _handle_battle_start_state(self):
        """Lida com início de batalha."""
        try:
            # Pausar movimento se configurado
            if self.config.pause_movement and self.movement_controller:
                self.movement_controller.pause()
                self.logger.info("Movimento pausado para batalha")
            
            # Iniciar nova sessão
            self._start_new_session()
            
            # Iniciar sistema de hotkeys
            self.hotkey_system.start_execution()
            
            # Notificar callbacks
            for callback in self.battle_start_callbacks:
                try:
                    callback(self.current_session)
                except Exception as e:
                    self.logger.error(f"Erro em callback de início de batalha: {e}")
            
            self._change_state(BattleState.BATTLING)
            self.logger.info("Batalha iniciada")
            
        except Exception as e:
            self.logger.error(f"Erro ao iniciar batalha: {e}")
            self._change_state(BattleState.ERROR)
    
    def _handle_battling_state(self):
        """Lida com estado de batalha ativa."""
        # Verificar se deve parar batalha
        if self.detector.should_stop_battle():
            last_result = self.detector.last_detection_result
            if last_result and last_result.pokemon_count < self.config.min_pokemon_threshold:
                self.logger.info(f"Condição de fim de batalha: {last_result.pokemon_count} Pokémon restantes")
                self._change_state(BattleState.BATTLE_END)
    
    def _handle_battle_end_state(self):
        """Lida com fim de batalha."""
        try:
            # Parar sistema de hotkeys
            self.hotkey_system.stop_execution()
            
            # Finalizar sessão atual
            self._end_current_session(success=True)
            
            # Delay antes de retomar movimento
            if self.config.resume_delay > 0:
                time.sleep(self.config.resume_delay)
            
            # Retomar movimento se foi pausado
            if self.config.pause_movement and self.movement_controller:
                self.movement_controller.resume()
                self.logger.info("Movimento retomado após batalha")
            
            # Captura automática se configurada
            if self.config.auto_capture_after_battle:
                self._trigger_auto_capture()
            
            # Notificar callbacks
            for callback in self.battle_end_callbacks:
                try:
                    callback(self.current_session)
                except Exception as e:
                    self.logger.error(f"Erro em callback de fim de batalha: {e}")
            
            self._change_state(BattleState.DETECTING)
            self.logger.info("Batalha finalizada, retornando ao modo detecção")
            
        except Exception as e:
            self.logger.error(f"Erro ao finalizar batalha: {e}")
            self._change_state(BattleState.ERROR)
    
    def _handle_error_state(self):
        """Lida com estado de erro."""
        # Aguardar delay de recovery
        if self.last_error_time and time.time() - self.last_error_time < self.config.error_recovery_delay:
            return
        
        # Tentar recovery automático
        if self.config.auto_restart_after_error and self.consecutive_errors < self.config.max_consecutive_errors:
            self.logger.info("Tentando recovery automático...")
            try:
                # Resetar componentes
                self.detector.stop_continuous_detection()
                self.hotkey_system.stop_execution()
                
                time.sleep(2.0)  # Aguardar estabilização
                
                # Reiniciar
                self.detector.start_continuous_detection()
                self._change_state(BattleState.DETECTING)
                
                self.logger.info("Recovery automático bem-sucedido")
                
            except Exception as e:
                self.logger.error(f"Falha no recovery automático: {e}")
                self.consecutive_errors += 1
        else:
            self.logger.error("Muitos erros consecutivos, sistema será desativado")
            self.disable()
    
    def _change_state(self, new_state: BattleState):
        """Muda o estado do sistema de forma thread-safe."""
        with self._state_lock:
            if new_state == self.current_state:
                return
            
            old_state = self.current_state
            self.previous_state = old_state
            self.current_state = new_state
            self.state_start_time = time.time()
            
            self.logger.info(f"Estado alterado: {old_state.name} → {new_state.name}")
            
            # Notificar callbacks (fora do lock para evitar deadlocks)
            callbacks_to_call = list(self.state_change_callbacks)
        
        # Chamar callbacks fora do lock principal
        for callback in callbacks_to_call:
            try:
                callback(old_state, new_state)
            except Exception as e:
                self.logger.error(f"Erro em callback de mudança de estado: {e}")
    
    def _start_new_session(self):
        """Inicia nova sessão de batalha de forma thread-safe."""
        session_id = f"battle_{int(time.time())}"
        last_result = self.detector.last_detection_result
        
        with self._session_lock:
            self.current_session = BattleSession(
                session_id=session_id,
                start_time=datetime.now(),
                pokemon_count_start=last_result.pokemon_count if last_result else 0
            )
        
        with self._stats_lock:
            self.stats.battles_started += 1
        
        self.logger.info(f"Nova sessão iniciada: {session_id}")
    
    def _end_current_session(self, success: bool, error: str = ""):
        """Finaliza sessão atual de forma thread-safe."""
        with self._session_lock:
            if not self.current_session:
                return
            
            self.current_session.end_time = datetime.now()
            self.current_session.duration = (
                self.current_session.end_time - self.current_session.start_time
            ).total_seconds()
            self.current_session.success = success
            self.current_session.error_message = error
            
            # Dados finais
            last_result = self.detector.last_detection_result
            self.current_session.pokemon_count_end = last_result.pokemon_count if last_result else 0
            
            hotkey_stats = self.hotkey_system.get_execution_stats()
            self.current_session.hotkeys_sent = hotkey_stats.get('total_keys_sent', 0)
            
            session_to_finish = self.current_session
            self.current_session = None
        
        # Atualizar estatísticas (lock separado para evitar deadlock)
        with self._stats_lock:
            if success:
                self.stats.battles_completed += 1
            else:
                self.stats.battles_failed += 1
            
            self.stats.total_battle_time += session_to_finish.duration
            if self.stats.battles_completed > 0:
                self.stats.avg_battle_duration = self.stats.total_battle_time / self.stats.battles_completed
        
        # Adicionar ao histórico
        self.session_history.append(session_to_finish)
        
        # Limitar histórico a últimas 100 sessões
        if len(self.session_history) > 100:
            self.session_history = self.session_history[-100:]
        
        # Enviar para analytics se disponível
        if self.analytics_manager:
            try:
                self.analytics_manager.record_battle_session(session_to_finish)
            except Exception as e:
                self.logger.warning(f"Erro ao enviar dados para analytics: {e}")
        
        self.logger.info(f"Sessão finalizada: {session_to_finish.session_id} (sucesso: {success})")
    
    def _check_timeouts(self):
        """Verifica timeouts de batalha."""
        if (self.current_state == BattleState.BATTLING and 
            self.current_session and 
            self.state_start_time):
            
            battle_duration = time.time() - self.state_start_time
            if battle_duration > self.config.max_battle_duration:
                self.logger.warning(f"Timeout de batalha atingido: {battle_duration:.1f}s")
                self._change_state(BattleState.BATTLE_END)
    
    def _check_error_conditions(self):
        """Verifica condições de erro."""
        # Verificar se detector está funcionando
        if (self.current_state == BattleState.DETECTING and
            self.detector.last_detection_result is None and
            self.state_start_time and
            time.time() - self.state_start_time > 30.0):  # 30s sem detecção
            
            self.logger.error("Detector não está funcionando corretamente")
            self._handle_error("Detector inativo")
    
    def _handle_error(self, error_message: str):
        """Trata erros do sistema."""
        self.stats.errors_count += 1
        self.consecutive_errors += 1
        self.last_error_time = time.time()
        
        # Finalizar sessão se estiver ativa
        if self.current_session:
            self._end_current_session(success=False, error=error_message)
        
        # Notificar callbacks
        for callback in self.error_callbacks:
            try:
                callback(error_message)
            except Exception as e:
                self.logger.error(f"Erro em callback de erro: {e}")
        
        self._change_state(BattleState.ERROR)
        self.logger.error(f"Erro no sistema: {error_message}")
    
    def _handle_critical_error(self, exception: Exception):
        """Trata erros críticos."""
        error_msg = f"Erro crítico: {str(exception)}"
        self.logger.critical(error_msg)
        self._handle_error(error_msg)
        self.disable()
    
    def _update_statistics(self):
        """Atualiza estatísticas gerais."""
        if self.stats.start_time:
            self.stats.uptime = (datetime.now() - self.stats.start_time).total_seconds()
        
        # Atualizar estatísticas de detecção
        detector_stats = self.detector.get_detection_stats()
        self.stats.pokemon_detected_total = detector_stats.get('successful_detections', 0)
        
        # Atualizar estatísticas de hotkeys
        hotkey_stats = self.hotkey_system.get_execution_stats()
        self.stats.hotkeys_sent_total = hotkey_stats.get('total_keys_sent', 0)
    
    def _trigger_auto_capture(self):
        """Dispara captura automática após batalha."""
        try:
            if not self.config.auto_capture_after_battle:
                self.logger.debug("Auto-capture desabilitado na configuração")
                return
            
            # Verificar se sistema de captura está disponível
            try:
                from battle.template_capture import TemplateCaptureSystem
                capture_available = True
            except ImportError:
                self.logger.warning("Sistema de captura não disponível")
                capture_available = False
            
            if not capture_available:
                self.logger.warning("Auto-capture solicitado mas sistema não disponível")
                return
            
            # Aguardar um momento para estabilizar a tela após batalha
            time.sleep(1.0)
            
            # Verificar se ainda temos Pokémon na tela para capturar
            detection_result = self.detector.detect_pokemon()
            
            if detection_result.pokemon_detected and detection_result.pokemon_count > 0:
                self.logger.info(f"Iniciando auto-capture - {detection_result.pokemon_count} Pokémon detectados")
                
                # Criar sistema de captura
                capture_system = TemplateCaptureSystem()
                
                # Tentar captura automática das regiões detectadas
                for i, pokemon_region in enumerate(detection_result.pokemon_regions[:3]):  # Máximo 3 capturas
                    try:
                        # Extrair região detectada diretamente
                        template_image = self._extract_pokemon_region(pokemon_region)
                        
                        if template_image is not None:
                            # Nome automático baseado em timestamp
                            timestamp = int(time.time())
                            auto_name = f"auto_capture_{timestamp}_{i+1}"
                            
                            # Salvar template automaticamente
                            template_path = capture_system._save_template(template_image, auto_name)
                            
                            if template_path:
                                self.logger.success(f"Template auto-capturado: {auto_name}")
                                self.stats.auto_captures_total = getattr(self.stats, 'auto_captures_total', 0) + 1
                            else:
                                self.logger.warning(f"Falha ao salvar auto-capture {i+1}")
                        
                    except Exception as e:
                        self.logger.error(f"Erro na auto-capture {i+1}: {e}")
                        continue
                
                self.logger.info("Auto-capture concluído")
            else:
                self.logger.debug("Nenhum Pokémon detectado para auto-capture")
                
        except Exception as e:
            self.logger.error(f"Erro no sistema de auto-capture: {e}")
    
    def _extract_pokemon_region(self, pokemon_region: dict) -> Optional[np.ndarray]:
        """Extrai imagem da região do Pokémon detectado."""
        try:
            import mss
            import cv2
            
            # Obter coordenadas da região
            x = pokemon_region.get('x', 0)
            y = pokemon_region.get('y', 0) 
            width = pokemon_region.get('width', 50)
            height = pokemon_region.get('height', 50)
            
            # Adicionar margem para melhor captura
            margin = 10
            x = max(0, x - margin)
            y = max(0, y - margin)
            width += 2 * margin
            height += 2 * margin
            
            # Capturar região específica
            with mss.mss() as sct:
                region = {
                    "left": x,
                    "top": y, 
                    "width": width,
                    "height": height
                }
                
                screenshot = sct.grab(region)
                img_array = np.array(screenshot)
                
                # Converter BGRA para BGR
                if img_array.shape[2] == 4:
                    img_array = cv2.cvtColor(img_array, cv2.COLOR_BGRA2BGR)
                
                return img_array
                
        except Exception as e:
            self.logger.error(f"Erro ao extrair região do Pokémon: {e}")
            return None
    
    def _on_detection_result(self, result: DetectionResult):
        """Callback para resultados de detecção com lógica de recuperação."""
        try:
            current_state = self.get_current_state()
            
            # Processar apenas se estiver em estado de detecção
            if current_state != BattleState.DETECTING:
                return
            
            # Verificar saúde do detector (se usa SmartBattleDetector)
            if hasattr(self.detector, 'get_stats'):
                stats = self.detector.get_stats()
                fallback_rate = stats.get('fallback_rate', 0)
                
                # Log periódico sobre uso de fallback
                if self.stats.battles_started % 10 == 0 and fallback_rate > 50:
                    self.logger.warning(f"Alta taxa de fallback: {fallback_rate:.1f}% - considere verificar templates")
            
            # Atualizar estatísticas de detecção
            self.total_detections += 1
            with self._stats_lock:
                self.stats.pokemon_detected_total += result.pokemon_count
            
            # Verificar se deve iniciar batalha
            if result.pokemon_count >= self.config.min_pokemon_threshold:
                # Verificar confiança mínima para evitar falsos positivos
                min_confidence = 0.3 if hasattr(self.detector, 'fallback_detector') else 0.5
                
                if result.confidence_avg < min_confidence:
                    self.logger.warning(
                        f"Confiança muito baixa ({result.confidence_avg:.2f}) "
                        f"para {result.pokemon_count} pokémon, aguardando..."
                    )
                    # Resetar contador de erros consecutivos se está detectando algo
                    self.consecutive_errors = max(0, self.consecutive_errors - 1)
                    return
                
                self.logger.info(
                    f"Threshold atingido: {result.pokemon_count} pokémon detectados "
                    f"(confiança: {result.confidence_avg:.2f})"
                )
                self._change_state(BattleState.BATTLE_START)
                
            # Log periódico de status (a cada 20 detecções)
            if self.total_detections % 20 == 0:
                self.logger.debug(
                    f"Status de detecção: {result.pokemon_count} pokémon, "
                    f"confiança: {result.confidence_avg:.2f}"
                )
                
        except Exception as e:
            self.logger.error(f"Erro no callback de detecção: {e}")
            self._handle_error(f"Detection callback error: {e}")
    
    def _on_hotkey_sequence_start(self, sequence):
        """Callback para início de sequência de hotkeys."""
        self.logger.debug(f"Sequência de hotkeys iniciada: {sequence.name}")
    
    def _on_hotkey_sequence_complete(self, sequence):
        """Callback para conclusão de sequência de hotkeys."""
        self.logger.debug(f"Sequência de hotkeys completada: {sequence.name}")
    
    def _on_hotkey_error(self, error):
        """Callback para erros de hotkey."""
        self.logger.error(f"Erro no sistema de hotkeys: {error}")
        self._handle_error(f"Hotkey error: {error}")
    
    # ========== API Pública ==========
    
    def get_current_status(self) -> Dict[str, Any]:
        """Retorna status atual completo do sistema."""
        state_duration = time.time() - self.state_start_time if self.state_start_time else 0
        
        status = {
            "enabled": self.is_enabled,
            "running": self.is_running,
            "current_state": self.current_state.name,
            "state_duration": state_duration,
            "session_active": self.current_session is not None,
            "consecutive_errors": self.consecutive_errors,
            "stats": {
                "battles_started": self.stats.battles_started,
                "battles_completed": self.stats.battles_completed,
                "battles_failed": self.stats.battles_failed,
                "success_rate": (self.stats.battles_completed / max(1, self.stats.battles_started)) * 100,
                "avg_battle_duration": self.stats.avg_battle_duration,
                "total_battle_time": self.stats.total_battle_time,
                "uptime": self.stats.uptime,
                "pokemon_detected": self.stats.pokemon_detected_total,
                "hotkeys_sent": self.stats.hotkeys_sent_total,
                "errors_count": self.stats.errors_count
            }
        }
        
        # Adicionar dados da detecção atual
        if self.detector.last_detection_result:
            result = self.detector.last_detection_result
            status["current_detection"] = {
                "pokemon_count": result.pokemon_count,
                "confidence_avg": result.confidence_avg,
                "processing_time": result.processing_time
            }
        
        # Adicionar dados da sessão atual
        if self.current_session:
            session_duration = (datetime.now() - self.current_session.start_time).total_seconds()
            status["current_session"] = {
                "session_id": self.current_session.session_id,
                "duration": session_duration,
                "pokemon_start": self.current_session.pokemon_count_start
            }
        
        return status
    
    def get_recent_sessions(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Retorna sessões recentes."""
        recent = self.session_history[-limit:] if self.session_history else []
        return [
            {
                "session_id": session.session_id,
                "start_time": session.start_time.isoformat(),
                "duration": session.duration,
                "success": session.success,
                "pokemon_start": session.pokemon_count_start,
                "pokemon_end": session.pokemon_count_end,
                "hotkeys_sent": session.hotkeys_sent,
                "error": session.error_message
            }
            for session in reversed(recent)
        ]
    
    def add_state_change_callback(self, callback: Callable):
        """Adiciona callback para mudanças de estado."""
        self.state_change_callbacks.append(callback)
    
    def add_battle_start_callback(self, callback: Callable):
        """Adiciona callback para início de batalha."""
        self.battle_start_callbacks.append(callback)
    
    def add_battle_end_callback(self, callback: Callable):
        """Adiciona callback para fim de batalha."""
        self.battle_end_callbacks.append(callback)
    
    def add_error_callback(self, callback: Callable):
        """Adiciona callback para erros."""
        self.error_callbacks.append(callback)


def main():
    """Função de teste do sistema de batalha."""
    print("⚔️ Testando sistema central de batalha...")
    
    # Criar configuração de teste
    config = BattleConfig(
        detection_region=(100, 100, 400, 400),
        min_pokemon_threshold=3,
        attack_keys=["F1", "F2"],
        support_keys=["space"],
        attack_interval=1.0,
        cycle_delay=2.0
    )
    
    # Criar sistema
    battle_system = BattleSystem(config)
    
    # Adicionar callbacks de teste
    def on_state_change(old_state, new_state):
        print(f"🔄 Estado: {old_state.name} → {new_state.name}")
    
    def on_battle_start(session):
        print(f"⚔️ Batalha iniciada: {session.session_id}")
    
    def on_battle_end(session):
        print(f"✅ Batalha finalizada: {session.session_id} (sucesso: {session.success})")
    
    battle_system.add_state_change_callback(on_state_change)
    battle_system.add_battle_start_callback(on_battle_start)
    battle_system.add_battle_end_callback(on_battle_end)
    
    # Testar por alguns segundos
    print("🚀 Ativando sistema...")
    battle_system.enable()
    
    try:
        time.sleep(30)  # Testar por 30 segundos
        
        # Mostrar status
        status = battle_system.get_current_status()
        print(f"\n📊 Status final:")
        print(f"   Estado: {status['current_state']}")
        print(f"   Batalhas iniciadas: {status['stats']['battles_started']}")
        print(f"   Taxa de sucesso: {status['stats']['success_rate']:.1f}%")
        print(f"   Uptime: {status['stats']['uptime']:.1f}s")
        
    except KeyboardInterrupt:
        print("\n⏹️ Interrompido pelo usuário")
    finally:
        battle_system.disable()
        print("🔒 Sistema desativado")


if __name__ == "__main__":
    main()