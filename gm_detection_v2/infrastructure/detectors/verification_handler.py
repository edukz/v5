"""
Verification Handler - Sistema de Detecção de Setas/Itens GM
============================================================

Detecta e responde automaticamente a setas/itens de verificação sumonados por GMs.
Integra com sistema de batalha e movimento para lidar com verificações de forma inteligente.
"""

import asyncio
import logging
import time
import threading
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path

from gm_detection_v2.core.entities.detection_result import DetectionResult, Evidence, DetectionType
from gm_detection_v2.core.entities.detection_area import DetectionRegion
from gm_detection_v2.core.entities.gm_profile import GMProfile
from gm_detection_v2.core.interfaces.services import (
    IScreenCaptureService, ITemplateMatchingService, 
    IOCRService, ICacheService
)


class VerificationItemHandler:
    """
    Lida com setas/itens de verificação GM de forma automática.
    
    Fluxo:
    1. Detecta seta/item GM na tela
    2. Finaliza batalhas em andamento (se ativo)
    3. Pausa cavebot temporariamente
    4. Navega até a posição da seta
    5. Aguarda liberação (2-3s)
    6. Retoma operação normal
    """
    
    def __init__(self,
                 screen_capture_service: IScreenCaptureService,
                 template_service: ITemplateMatchingService,
                 battle_integration=None,
                 movement_manager=None,
                 config: Optional[Dict[str, Any]] = None):
        
        self.screen_capture = screen_capture_service
        self.template_service = template_service
        self.battle_integration = battle_integration
        self.movement_manager = movement_manager
        self.config = config or {}
        
        self.logger = logging.getLogger(f"{__name__}.VerificationItemHandler")
        self._enabled = True
        
        # Estado da verificação
        self.verification_active = False
        self.original_position = None
        self.verification_position = None
        self._verification_thread = None
        self._detection_thread = None
        self._shutting_down = False
        
        # Configurações
        self.verification_wait_time = self.config.get('verification_wait_time', 3.0)
        self.template_threshold = self.config.get('template_threshold', 0.6)  # Threshold mais baixo baseado nos testes
        self.scan_interval = self.config.get('scan_interval', 1.0)
        
        # Templates de verificação
        self.verification_templates = self._load_verification_templates()
        
        # Estatísticas
        self.verification_count = 0
        self.last_verification_time = None
        
        self.logger.info("🏹 VerificationItemHandler inicializado")
    
    def _load_verification_templates(self) -> Dict[str, str]:
        """Carrega templates de setas/itens de verificação."""
        templates_dir = Path("gm_detection_v2/templates/verification")
        templates_dir.mkdir(parents=True, exist_ok=True)
        
        templates = {
            'arrow_verification': str(templates_dir / "arrow_verification.png"),
            'item_verification': str(templates_dir / "item_verification.png"),
            'special_marker': str(templates_dir / "special_marker.png"),
            'gm_summon_arrow': str(templates_dir / "gm_summon_arrow.png"),
            'verification_item': str(templates_dir / "verification_item.png")
        }
        
        # Verificar quais templates existem
        existing_templates = {}
        for name, path in templates.items():
            if Path(path).exists():
                existing_templates[name] = path
                self.logger.debug(f"✅ Template carregado: {name}")
            else:
                self.logger.debug(f"⚠️ Template não encontrado: {name} ({path})")
        
        if not existing_templates:
            self.logger.warning("⚠️ Nenhum template de verificação encontrado!")
            self.logger.info("📁 Adicione templates em: gm_detection_v2/templates/verification/")
        else:
            self.logger.info(f"📋 {len(existing_templates)} templates de verificação carregados")
        
        return existing_templates
    
    def detect_verification_items(self, screen_image=None) -> Optional[Dict[str, Any]]:
        """
        Detecta itens/setas de verificação na tela usando OpenCV direto (método que funciona).
        
        Returns:
            Dict com informações da detecção ou None se não encontrado
        """
        if not self._enabled or not self.verification_templates:
            return None
        
        try:
            # Capturar tela se não fornecida
            if screen_image is None:
                import asyncio
                screen_image = asyncio.run(self.screen_capture.capture_full_screen())
            
            if screen_image is None:
                return None
            
            # Usar OpenCV direto (mesma lógica que funciona no teste)
            import cv2
            detections = []
            
            for template_name, template_path in self.verification_templates.items():
                try:
                    template = cv2.imread(template_path)
                    if template is not None:
                        # Template matching direto
                        result = cv2.matchTemplate(screen_image, template, cv2.TM_CCOEFF_NORMED)
                        _, max_val, _, max_loc = cv2.minMaxLoc(result)
                        
                        if max_val >= self.template_threshold:
                            # Calcular centro do template para clique preciso
                            template_height, template_width = template.shape[:2]
                            center_x = max_loc[0] + template_width // 2
                            center_y = max_loc[1] + template_height // 2
                            
                            screen_match = {
                                'x': center_x,  # Centro do template, não o canto
                                'y': center_y,
                                'confidence': max_val,
                                'template_corner': {'x': max_loc[0], 'y': max_loc[1]},
                                'template_size': {'width': template_width, 'height': template_height}
                            }
                            
                            self.logger.info(f"🎯 Item GM detectado: {template_name} (confiança: {max_val:.1%})")
                            
                            detection_info = {
                                'type': template_name,
                                'screen_pos': screen_match,
                                'confidence': max_val,
                                'detected_at': time.time()
                            }
                            
                            return detection_info
                            
                except Exception as e:
                    self.logger.debug(f"Erro ao processar template {template_name}: {e}")
            
            return None
            
        except Exception as e:
            self.logger.error(f"Erro na detecção de itens de verificação: {e}")
            return None
    
    
    
    
    def start_automatic_detection(self, movement_manager=None) -> None:
        """
        Inicia detecção automática de itens GM com navegação automática.
        
        Args:
            movement_manager: Sistema de movimento para navegação automática
        """
        if movement_manager:
            self.movement_manager = movement_manager
            
        self.logger.info("🔄 Iniciando detecção automática de itens GM...")
        self.logger.info("📍 Sistema irá navegar automaticamente até itens detectados")
        
        # Thread de detecção contínua
        def detection_loop():
            while self._enabled and not self._shutting_down:
                try:
                    # Detectar itens GM
                    detection = self.detect_verification_items()
                    
                    if detection and not self.verification_active:
                        self.logger.info(f"🎯 GM item detectado: {detection['type']} - navegando automaticamente")
                        self.handle_verification_detected(detection)
                    
                    # Intervalo entre verificações
                    time.sleep(self.scan_interval)
                    
                except Exception as e:
                    self.logger.error(f"Erro na detecção automática: {e}")
                    time.sleep(5.0)  # Pausa mais longa em caso de erro
        
        # Iniciar thread de detecção
        self._detection_thread = threading.Thread(target=detection_loop, daemon=True)
        self._detection_thread.start()
        
        self.logger.info("✅ Detecção automática iniciada")
    
    def stop_automatic_detection(self) -> None:
        """Para a detecção automática."""
        self._shutting_down = True
        self.logger.info("🛑 Parando detecção automática...")
    
    def quick_navigation_test(self) -> bool:
        """
        Teste rápido: detecta item e clica imediatamente (sem threads).
        
        Returns:
            True se detectou e clicou com sucesso
        """
        try:
            # Detectar item
            detection = self.detect_verification_items()
            
            if not detection:
                self.logger.warning("❌ Nenhum item GM detectado na tela")
                return False
            
            # Clicar no centro do item detectado
            screen_pos = detection['screen_pos']
            self.logger.info(f"🖱️ Clicando em item {detection['type']}")
            self._click_at_position(screen_pos['x'], screen_pos['y'])
            
            # Marcar como ativo temporariamente
            self.verification_active = True
            self.verification_position = screen_pos
            self.verification_count += 1
            self.last_verification_time = time.time()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erro no teste rápido: {e}")
            return False
    
    
    def handle_verification_detected(self, detection_info: Dict[str, Any]) -> bool:
        """
        Lida com verificação detectada - fluxo principal.
        
        Args:
            detection_info: Informações da detecção
            
        Returns:
            True se o processo foi iniciado com sucesso
        """
        if self.verification_active:
            self.logger.warning("🏹 Verificação já está ativa, ignorando nova detecção")
            return False
        
        try:
            self.logger.info("🚨 Iniciando protocolo de verificação GM")
            
            # Marcar verificação ativa
            self.verification_active = True
            self.verification_position = detection_info['screen_pos']
            self.verification_count += 1
            self.last_verification_time = time.time()
            
            # Salvar posição atual se possível
            if self.movement_manager and hasattr(self.movement_manager, 'get_current_position'):
                self.original_position = self.movement_manager.get_current_position()
            
            # Executar protocolo em thread separada
            self._verification_thread = threading.Thread(
                target=self._execute_verification_protocol,
                args=(detection_info,),
                daemon=True
            )
            self._verification_thread.start()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao iniciar protocolo de verificação: {e}")
            self.verification_active = False
            return False
    
    def _execute_verification_protocol(self, detection_info: Dict[str, Any]) -> None:
        """Executa o protocolo completo de verificação."""
        try:
            # Finalizar batalhas se ativo
            if self.battle_integration and self.battle_integration.is_active:
                self._finish_current_battles()
            
            # Pausar cavebot
            if self.movement_manager and hasattr(self.movement_manager, 'pause'):
                self.movement_manager.pause()
            
            # Clicar no item detectado
            screen_pos = self.verification_position
            self._click_at_position(screen_pos['x'], screen_pos['y'])
            
            # Aguardar liberação
            time.sleep(self.verification_wait_time)
            
            # Retomar operação
            self._resume_normal_operation()
            
            self.logger.info("✅ Verificação GM concluída")
            
        except Exception as e:
            self.logger.error(f"Erro durante protocolo de verificação: {e}")
        finally:
            self.verification_active = False
            self._verification_thread = None
    
    def _finish_current_battles(self) -> None:
        """Finaliza batalhas em andamento antes da verificação."""
        if not self.battle_integration:
            return
        
        try:
            # Aguardar finalização de batalhas (máximo 30s)
            timeout = 30
            start_time = time.time()
            
            while self.battle_integration.is_in_battle() and (time.time() - start_time) < timeout:
                self.logger.debug("⚔️ Aguardando finalização de batalha...")
                time.sleep(1.0)
            
            if not self.battle_integration.is_in_battle():
                self.logger.debug("Batalhas finalizadas")
                
        except Exception as e:
            self.logger.warning(f"Erro ao finalizar batalhas: {e}")
    
    
    def _click_at_position(self, x: int, y: int) -> None:
        """
        Clica em uma posição específica da tela.
        
        Args:
            x, y: Coordenadas em pixels para clicar
        """
        try:
            # Verificar se as coordenadas são válidas
            if x < 0 or y < 0 or x > 1920 or y > 1080:
                self.logger.warning(f"⚠️ Coordenadas fora da tela: ({x}, {y})")
                return
            
            # Executar clique
            import mouse
            import time
            
            mouse.move(x, y)
            time.sleep(0.1)
            mouse.click('left')
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao executar clique: {e}")
            
            # Fallback para pyautogui
            try:
                import pyautogui
                pyautogui.click(x, y)
            except:
                self.logger.error(f"❌ Todos os métodos de clique falharam")
    
    
    def _resume_normal_operation(self) -> None:
        """Retoma operação normal após verificação."""
        try:
            # Retomar movimento
            if self.movement_manager and hasattr(self.movement_manager, 'resume'):
                self.movement_manager.resume()
            
        except Exception as e:
            self.logger.error(f"Erro ao retomar operação normal: {e}")
    
    def is_verification_active(self) -> bool:
        """Retorna se uma verificação está ativa."""
        return self.verification_active
    
    def stop_verification(self) -> None:
        """Para verificação em andamento (emergência)."""
        if self.verification_active:
            self.logger.warning("🛑 Parando verificação em andamento")
            self.verification_active = False
            
            if self._verification_thread and self._verification_thread.is_alive():
                # Thread daemon será finalizada automaticamente
                pass
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas do sistema de verificação."""
        return {
            'enabled': self._enabled,
            'verification_active': self.verification_active,
            'total_verifications': self.verification_count,
            'last_verification': self.last_verification_time,
            'templates_loaded': len(self.verification_templates),
            'current_position': self.verification_position
        }
    
    def enable(self) -> None:
        """Habilita o sistema de verificação."""
        self._enabled = True
        self.logger.info("Sistema de verificação habilitado")
    
    def disable(self) -> None:
        """Desabilita o sistema de verificação."""
        self._enabled = False
        self.stop_verification()
        self.logger.info("Sistema de verificação desabilitado")