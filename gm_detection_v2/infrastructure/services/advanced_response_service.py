"""
Advanced Response Service
========================

Serviço avançado de resposta a detecções de GM com ações configuráveis.
"""

import asyncio
import json
import os
import time
import random
from datetime import datetime
try:
    import winsound
    WINSOUND_AVAILABLE = True
except ImportError:
    WINSOUND_AVAILABLE = False
    winsound = None
from typing import Dict, Any, Optional, List, Callable
from pathlib import Path

from gm_detection_v2.core.entities.detection_result import DetectionResult
from gm_detection_v2.core.interfaces.services import IResponseService
from utils.logging_factory import get_module_logger
from utils.ui_logger import info, warning, error, success


class AdvancedResponseService(IResponseService):
    """Serviço avançado de resposta com múltiplas ações configuráveis."""
    
    def __init__(self, config_path: str = "config/gm_detection_responses.json"):
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.config_path = config_path
        
        # Carregar configurações
        self.config = self._load_config()
        
        # Estado interno
        self._bot_paused = False
        self._stealth_active = False
        self._last_detection_time = 0
        self._response_history = []
        
        # Callbacks para integração
        self._pause_callback = None
        self._resume_callback = None
        self._notification_callback = None
        
        # Diretório para screenshots
        self.screenshot_dir = Path("logs/visual/gm_detection")
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        
        # Diretório para logs de detecção
        self.detection_log_dir = Path("logs/gm_detection")
        self.detection_log_dir.mkdir(parents=True, exist_ok=True)
    
    def _load_config(self) -> Dict[str, Any]:
        """Carrega configuração de respostas."""
        default_config = {
            "enabled": True,
            "debug_mode": False,
            
            # Respostas por tipo de detecção
            "response_profiles": {
                "VISUAL": {
                    "enabled": True,
                    "actions": ["pause_bot", "screenshot", "notification"],
                    "priority": "high"
                },
                "CHAT": {
                    "enabled": True,
                    "actions": ["pause_bot", "stealth", "log"],
                    "priority": "critical"
                },
                "BEHAVIOR": {
                    "enabled": True,
                    "actions": ["log", "notification"],
                    "priority": "medium"
                },
                "ITEM": {
                    "enabled": True,
                    "actions": ["screenshot", "log"],
                    "priority": "low"
                }
            },
            
            # Configurações de ações
            "actions": {
                "pause_bot": {
                    "enabled": True,
                    "auto_resume_after": 0,  # 0 = manual resume
                    "show_countdown": True
                },
                "screenshot": {
                    "enabled": True,
                    "capture_delay": 0.5,
                    "save_format": "png",
                    "include_timestamp": True
                },
                "alert_sound": {
                    "enabled": False,  # Desabilitado por padrão
                    "sound_file": "alert.wav",
                    "volume": 0.5,
                    "repeat": 1
                },
                "stealth": {
                    "enabled": True,
                    "actions": [
                        "random_movement",
                        "stop_attacking",
                        "minimize_window",
                        "change_behavior"
                    ],
                    "delay_range": [2, 5]
                },
                "notification": {
                    "enabled": True,
                    "show_popup": True,
                    "duration": 5,
                    "sound": True
                },
                "log": {
                    "enabled": True,
                    "detailed": True,
                    "save_evidence": True
                }
            },
            
            # Configurações de segurança
            "security": {
                "cooldown_seconds": 30,  # Evita spam de detecções
                "max_responses_per_minute": 5,
                "auto_exit_on_critical": False
            }
        }
        
        # Tentar carregar do arquivo
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # Merge com defaults
                    return self._merge_configs(default_config, loaded_config)
        except Exception as e:
            self.logger.error(f"Erro ao carregar config de respostas: {e}")
        
        # Salvar config padrão se não existir
        self._save_config(default_config)
        return default_config
    
    def _merge_configs(self, default: Dict, loaded: Dict) -> Dict:
        """Merge configuração carregada com defaults."""
        result = default.copy()
        
        for key, value in loaded.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def _save_config(self, config: Dict[str, Any]) -> None:
        """Salva configuração."""
        try:
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Erro ao salvar config: {e}")
    
    async def execute_response(self, detection_result: DetectionResult) -> Dict[str, Any]:
        """Executa resposta baseada no perfil configurado."""
        if not self.config["enabled"]:
            return {"success": False, "reason": "Response system disabled"}
        
        # Verificar cooldown
        if not self._check_cooldown():
            return {"success": False, "reason": "In cooldown period"}
        
        actions_taken = []
        start_time = time.time()
        
        try:
            # Log da detecção
            self.logger.warning(f"🚨 GM DETECTED! Type: {detection_result.detection_type.value}, "
                              f"Confidence: {detection_result.confidence:.2f}")
            
            # Obter perfil de resposta
            profile = self.config["response_profiles"].get(
                detection_result.detection_type.value, 
                {"enabled": False}
            )
            
            if not profile.get("enabled", False):
                return {"success": False, "reason": "Response profile disabled"}
            
            # Executar ações do perfil
            for action_name in profile.get("actions", []):
                if action_name in self.config["actions"] and self.config["actions"][action_name]["enabled"]:
                    result = await self._execute_action(action_name, detection_result)
                    if result:
                        actions_taken.append(action_name)
            
            # Registrar resposta
            self._record_response(detection_result, actions_taken)
            
            return {
                "success": True,
                "actions_taken": actions_taken,
                "execution_time": time.time() - start_time,
                "timestamp": datetime.now().isoformat(),
                "detection_id": detection_result.id,
                "priority": profile.get("priority", "medium")
            }
            
        except Exception as e:
            self.logger.error(f"Erro executando resposta: {e}")
            return {
                "success": False,
                "error": str(e),
                "actions_taken": actions_taken,
                "timestamp": datetime.now().isoformat()
            }
    
    async def _execute_action(self, action_name: str, detection_result: DetectionResult) -> bool:
        """Executa uma ação específica."""
        try:
            if action_name == "pause_bot":
                return await self._action_pause_bot()
            
            elif action_name == "screenshot":
                return await self._action_screenshot(detection_result)
            
            elif action_name == "alert_sound":
                return await self._action_alert_sound()
            
            elif action_name == "stealth":
                return await self._action_stealth()
            
            elif action_name == "notification":
                return await self._action_notification(detection_result)
            
            elif action_name == "log":
                return await self._action_log(detection_result)
            
            else:
                self.logger.warning(f"Ação desconhecida: {action_name}")
                return False
                
        except Exception as e:
            self.logger.error(f"Erro executando ação {action_name}: {e}")
            return False
    
    async def _action_pause_bot(self) -> bool:
        """Pausa o bot."""
        try:
            config = self.config["actions"]["pause_bot"]
            
            # Pausar via callback se disponível
            if self._pause_callback:
                self._pause_callback()
            
            self._bot_paused = True
            warning("🛑 BOT PAUSADO - GM Detectado!")
            
            # Auto-resume se configurado
            auto_resume = config.get("auto_resume_after", 0)
            if auto_resume > 0:
                if config.get("show_countdown", True):
                    asyncio.create_task(self._countdown_resume(auto_resume))
                else:
                    asyncio.create_task(self._delayed_resume(auto_resume))
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erro pausando bot: {e}")
            return False
    
    async def _action_screenshot(self, detection_result: DetectionResult) -> bool:
        """Captura screenshot."""
        try:
            config = self.config["actions"]["screenshot"]
            
            # Delay antes da captura
            delay = config.get("capture_delay", 0.5)
            if delay > 0:
                await asyncio.sleep(delay)
            
            # Nome do arquivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"gm_{detection_result.detection_type.value}_{timestamp}"
            
            if config.get("include_timestamp", True):
                filename = f"{filename}_{int(time.time())}"
            
            filename = f"{filename}.{config.get('save_format', 'png')}"
            filepath = self.screenshot_dir / filename
            
            # Capturar screenshot
            try:
                import mss
                with mss.mss() as sct:
                    sct.shot(output=str(filepath))
                    
                info(f"📸 Screenshot salvo: {filename}")
                return True
                
            except ImportError:
                self.logger.warning("mss não instalado, screenshot simulado")
                return True
                
        except Exception as e:
            self.logger.error(f"Erro capturando screenshot: {e}")
            return False
    
    async def _action_alert_sound(self) -> bool:
        """Toca som de alerta."""
        try:
            config = self.config["actions"]["alert_sound"]
            
            # Verificar se está habilitado
            if not config.get("enabled", False):
                return False
            
            # Som do Windows
            frequency = 1000  # Hz
            duration = 500    # ms
            
            for _ in range(config.get("repeat", 1)):
                winsound.Beep(frequency, duration)
                await asyncio.sleep(0.1)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erro tocando som: {e}")
            return False
    
    async def _action_stealth(self) -> bool:
        """Executa ações furtivas."""
        try:
            config = self.config["actions"]["stealth"]
            stealth_actions = []
            
            # Delay aleatório
            delay_min, delay_max = config.get("delay_range", [2, 5])
            delay = random.uniform(delay_min, delay_max)
            await asyncio.sleep(delay)
            
            # Executar ações stealth configuradas
            for stealth_action in config.get("actions", []):
                if stealth_action == "random_movement":
                    # Movimento aleatório
                    info("🤫 Executando movimento aleatório...")
                    stealth_actions.append("random_movement")
                    
                elif stealth_action == "stop_attacking":
                    # Parar ataques
                    info("🤫 Parando ataques...")
                    stealth_actions.append("stop_attacking")
                    
                elif stealth_action == "minimize_window":
                    # Minimizar janela
                    info("🤫 Minimizando janela...")
                    stealth_actions.append("minimize_window")
                    
                elif stealth_action == "change_behavior":
                    # Mudar comportamento
                    info("🤫 Mudando padrão de comportamento...")
                    stealth_actions.append("change_behavior")
            
            self._stealth_active = True
            return len(stealth_actions) > 0
            
        except Exception as e:
            self.logger.error(f"Erro em ações stealth: {e}")
            return False
    
    async def _action_notification(self, detection_result: DetectionResult) -> bool:
        """Mostra notificação."""
        try:
            config = self.config["actions"]["notification"]
            
            title = f"⚠️ GM Detectado - {detection_result.detection_type.value}"
            message = f"Confiança: {detection_result.confidence:.0%}\n"
            
            if detection_result.details:
                message += f"Detalhes: {detection_result.details.get('reason', 'N/A')}"
            
            # Notificação visual
            warning(f"\n{title}\n{message}\n")
            
            # Callback customizado
            if self._notification_callback:
                self._notification_callback(title, message)
            
            # Som se configurado
            if config.get("sound", True):
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erro mostrando notificação: {e}")
            return False
    
    async def _action_log(self, detection_result: DetectionResult) -> bool:
        """Registra detecção em log."""
        try:
            config = self.config["actions"]["log"]
            
            # Log detalhado
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "detection_type": detection_result.detection_type.value,
                "confidence": detection_result.confidence,
                "position": detection_result.position,
                "details": detection_result.details or {},
                "evidence": []
            }
            
            # Salvar evidências se configurado
            if config.get("save_evidence", True) and detection_result.evidence:
                evidence_dir = self.detection_log_dir / f"evidence_{detection_result.id}"
                evidence_dir.mkdir(exist_ok=True)
                
                for i, evidence in enumerate(detection_result.evidence):
                    if isinstance(evidence, dict):
                        evidence_file = evidence_dir / f"evidence_{i}.json"
                        with open(evidence_file, 'w') as f:
                            json.dump(evidence, f, indent=2)
                        log_entry["evidence"].append(str(evidence_file))
            
            # Salvar log
            log_file = self.detection_log_dir / f"detection_{datetime.now().strftime('%Y%m%d')}.jsonl"
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erro salvando log: {e}")
            return False
    
    async def _countdown_resume(self, seconds: int) -> None:
        """Resume com countdown."""
        for remaining in range(seconds, 0, -1):
            info(f"⏱️ Resumindo em {remaining}s...")
            await asyncio.sleep(1)
        
        await self.resume_bot()
    
    async def _delayed_resume(self, seconds: int) -> None:
        """Resume após delay."""
        await asyncio.sleep(seconds)
        await self.resume_bot()
    
    def _check_cooldown(self) -> bool:
        """Verifica cooldown entre detecções."""
        current_time = time.time()
        cooldown = self.config["security"]["cooldown_seconds"]
        
        if current_time - self._last_detection_time < cooldown:
            self.logger.debug("Detecção em cooldown")
            return False
        
        # Verificar limite por minuto
        minute_ago = current_time - 60
        recent_responses = [r for r in self._response_history if r["timestamp"] > minute_ago]
        
        if len(recent_responses) >= self.config["security"]["max_responses_per_minute"]:
            self.logger.warning("Limite de respostas por minuto excedido")
            return False
        
        self._last_detection_time = current_time
        return True
    
    def _record_response(self, detection_result: DetectionResult, actions: List[str]) -> None:
        """Registra resposta no histórico."""
        self._response_history.append({
            "timestamp": time.time(),
            "detection_id": detection_result.id,
            "detection_type": detection_result.detection_type.value,
            "actions": actions
        })
        
        # Limitar tamanho do histórico
        if len(self._response_history) > 100:
            self._response_history = self._response_history[-50:]
    
    # Métodos públicos para configuração
    
    def set_callbacks(self, 
                     pause_callback: Optional[Callable] = None,
                     resume_callback: Optional[Callable] = None,
                     notification_callback: Optional[Callable] = None) -> None:
        """Define callbacks para integração."""
        if pause_callback:
            self._pause_callback = pause_callback
        if resume_callback:
            self._resume_callback = resume_callback
        if notification_callback:
            self._notification_callback = notification_callback
    
    def update_config(self, updates: Dict[str, Any]) -> None:
        """Atualiza configuração."""
        self.config = self._merge_configs(self.config, updates)
        self._save_config(self.config)
        info("✅ Configuração de respostas atualizada")
    
    def get_config(self) -> Dict[str, Any]:
        """Retorna configuração atual."""
        return self.config.copy()
    
    def enable_action(self, action_name: str) -> None:
        """Habilita uma ação."""
        if action_name in self.config["actions"]:
            self.config["actions"][action_name]["enabled"] = True
            self._save_config(self.config)
            success(f"✅ Ação '{action_name}' habilitada")
    
    def disable_action(self, action_name: str) -> None:
        """Desabilita uma ação."""
        if action_name in self.config["actions"]:
            self.config["actions"][action_name]["enabled"] = False
            self._save_config(self.config)
            warning(f"⚠️ Ação '{action_name}' desabilitada")
    
    def get_response_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de respostas."""
        current_time = time.time()
        minute_ago = current_time - 60
        hour_ago = current_time - 3600
        
        recent_minute = [r for r in self._response_history if r["timestamp"] > minute_ago]
        recent_hour = [r for r in self._response_history if r["timestamp"] > hour_ago]
        
        stats = {
            "total_responses": len(self._response_history),
            "last_minute": len(recent_minute),
            "last_hour": len(recent_hour),
            "bot_paused": self._bot_paused,
            "stealth_active": self._stealth_active,
            "actions_count": {}
        }
        
        # Contar ações
        for response in self._response_history:
            for action in response.get("actions", []):
                stats["actions_count"][action] = stats["actions_count"].get(action, 0) + 1
        
        return stats
    
    # Métodos auxiliares
    
    async def pause_bot(self) -> bool:
        """Pausa o bot manualmente."""
        return await self._action_pause_bot()
    
    async def resume_bot(self) -> bool:
        """Resume o bot."""
        try:
            if self._resume_callback:
                self._resume_callback()
            
            self._bot_paused = False
            self._stealth_active = False
            success("▶️ Bot resumido")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro resumindo bot: {e}")
            return False
    
    async def test_response(self, detection_type: str = "VISUAL") -> Dict[str, Any]:
        """Testa sistema de resposta."""
        from gm_detection_v2.core.entities.detection_result import DetectionType
        
        # Criar detecção fake para teste
        test_detection = DetectionResult(
            detection_type=DetectionType[detection_type],
            confidence=0.95,
            timestamp=datetime.now(),
            position=(100, 100, 7),
            details={"reason": "Teste de sistema de resposta"},
            evidence=[]
        )
        
        info("🧪 Testando sistema de resposta...")
        result = await self.execute_response(test_detection)
        
        if result["success"]:
            success(f"✅ Teste concluído! Ações executadas: {', '.join(result['actions_taken'])}")
        else:
            error(f"❌ Teste falhou: {result.get('reason', 'Erro desconhecido')}")
        
        return result
    
    # Métodos abstratos obrigatórios da interface IResponseService
    
    async def take_screenshot(self, filename: Optional[str] = None) -> str:
        """Tira screenshot."""
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
            
            filepath = self.screenshot_dir / filename
            
            # Capturar screenshot
            try:
                import mss
                with mss.mss() as sct:
                    sct.shot(output=str(filepath))
                
                self.logger.info(f"Screenshot salvo: {filepath}")
                return str(filepath)
                
            except ImportError:
                # Fallback para pyautogui
                import pyautogui
                pyautogui.screenshot(str(filepath))
                self.logger.info(f"Screenshot salvo (pyautogui): {filepath}")
                return str(filepath)
                
        except Exception as e:
            self.logger.error(f"Erro ao capturar screenshot: {e}")
            return ""
    
    async def play_alert_sound(self, sound_type: str = "default") -> bool:
        """Toca som de alerta."""
        try:
            config = self.config["actions"].get("alert_sound", {})
            
            if not config.get("enabled", True):
                return False
            
            volume = config.get("volume", 0.5)
            repeat = config.get("repeat", 1)
            
            # Usar winsound no Windows se disponível
            if os.name == 'nt' and WINSOUND_AVAILABLE:
                for _ in range(repeat):
                    if sound_type == "critical":
                        winsound.MessageBeep(winsound.MB_ICONHAND)
                    elif sound_type == "warning":
                        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
                    else:
                        winsound.MessageBeep(winsound.MB_ICONASTERISK)
                    await asyncio.sleep(0.5)
            else:
                # Fallback para outros sistemas - log em vez de beep
                self.logger.info(f"🔊 Som de alerta ({sound_type}) - sistema não suporta áudio")
                for _ in range(repeat):
                    info(f"🔊 ALERTA {sound_type.upper()}!")
                    await asyncio.sleep(0.5)
            
            self.logger.info(f"Som de alerta tocado: {sound_type}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao tocar som: {e}")
            return False
    
    async def show_notification(self, title: str, message: str) -> bool:
        """Exibe notificação."""
        try:
            if self._notification_callback:
                self._notification_callback(title, message)
                return True
            
            # Fallback para log
            info(f"🔔 {title}: {message}")
            self.logger.info(f"Notificação: {title} - {message}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao exibir notificação: {e}")
            return False
    
    async def log_detection(self, detection_result: DetectionResult) -> None:
        """Registra detecção no log."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_file = self.detection_log_dir / f"detection_{timestamp}.json"
            
            log_data = {
                "timestamp": detection_result.timestamp.isoformat(),
                "detection_type": detection_result.detection_type.value,
                "confidence": detection_result.confidence,
                "position": detection_result.position,
                "details": detection_result.details,
                "evidence_count": len(detection_result.evidence) if detection_result.evidence else 0
            }
            
            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(log_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Detecção registrada: {log_file}")
            
        except Exception as e:
            self.logger.error(f"Erro ao registrar detecção: {e}")
    
    async def execute_stealth_actions(self) -> List[str]:
        """Executa ações furtivas."""
        try:
            config = self.config["actions"].get("stealth", {})
            stealth_actions = config.get("actions", ["random_movement", "stop_attacking"])
            delay_range = config.get("delay_range", [2, 5])
            
            executed_actions = []
            
            for action in stealth_actions:
                try:
                    if action == "random_movement":
                        # Simular movimento aleatório
                        import random
                        import pyautogui
                        
                        # Movimento sutil do mouse
                        current_x, current_y = pyautogui.position()
                        offset_x = random.randint(-50, 50)
                        offset_y = random.randint(-50, 50)
                        pyautogui.moveRel(offset_x, offset_y, duration=random.uniform(0.5, 1.5))
                        await asyncio.sleep(0.5)
                        pyautogui.moveTo(current_x, current_y, duration=random.uniform(0.5, 1.5))
                        
                        executed_actions.append("random_movement")
                        
                    elif action == "stop_attacking":
                        # Simular parada de ataque (ESC)
                        import pyautogui
                        pyautogui.press('escape')
                        executed_actions.append("stop_attacking")
                        
                    elif action == "minimize_window":
                        # Minimizar janela
                        import pyautogui
                        pyautogui.hotkey('alt', 'tab')
                        executed_actions.append("minimize_window")
                        
                    elif action == "change_behavior":
                        # Simular mudança de comportamento
                        executed_actions.append("change_behavior")
                    
                    # Delay entre ações
                    delay = random.uniform(delay_range[0], delay_range[1])
                    await asyncio.sleep(delay)
                    
                except Exception as e:
                    self.logger.error(f"Erro executando ação stealth {action}: {e}")
            
            self._stealth_active = True
            self.logger.info(f"Ações stealth executadas: {executed_actions}")
            return executed_actions
            
        except Exception as e:
            self.logger.error(f"Erro executando ações stealth: {e}")
            return []