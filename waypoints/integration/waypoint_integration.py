"""
Sistema de integração de waypoints com sistemas existentes.
Conecta waypoints com battle system, movement system e outros módulos.
"""

import time
from typing import Dict, Any, Optional, List, Callable
from pathlib import Path

from ..core.waypoint_manager import WaypointManager, BattleWaypoint
from ..core.battle_context import WaypointBattleLogic, BattleContext
from ..optimization.route_optimizer import RouteOptimizer, OptimizedRoute
from ..analytics.waypoint_analytics import WaypointAnalytics
from utils.unified_logging import get_logger


class WaypointIntegration:
    """
    Sistema principal de integração de waypoints.
    Conecta com sistemas existentes do bot.
    """
    
    def __init__(self):
        self.logger = get_logger('WaypointIntegration')
        
        # Componentes do sistema de waypoints
        self.waypoint_manager = WaypointManager()
        self.battle_logic = WaypointBattleLogic()
        self.route_optimizer = RouteOptimizer()
        self.analytics = WaypointAnalytics()
        
        # Integrações com sistemas externos
        self.battle_system = None
        self.movement_system = None
        self.heal_system = None
        self.gm_detection = None
        
        # Hooks para eventos
        self.event_hooks: Dict[str, List[Callable]] = {
            'waypoint_reached': [],
            'battle_started': [],
            'battle_completed': [],
            'route_started': [],
            'route_completed': [],
            'health_low': [],
            'gm_detected': []
        }
        
        # Estado de integração
        self.integration_active = False
        self.current_route = None
        self.current_waypoint_index = 0
        
        self.logger.info("WaypointIntegration inicializado")
    
    # === INTEGRAÇÃO COM SISTEMA DE BATALHA ===
    
    def integrate_battle_system(self, battle_system):
        """
        Integra com sistema de batalha existente.
        
        Args:
            battle_system: Instância do sistema de batalha
        """
        try:
            self.battle_system = battle_system
            
            # Verificar se sistema tem métodos necessários
            required_methods = ['execute_battle', 'check_battle_status', 'cancel_battle']
            for method in required_methods:
                if not hasattr(battle_system, method):
                    self.logger.warning(f"Sistema de batalha não possui método: {method}")
            
            # Configurar hooks se disponíveis
            if hasattr(battle_system, 'on_battle_start'):
                battle_system.on_battle_start = self._on_battle_start_hook
            
            if hasattr(battle_system, 'on_battle_end'):
                battle_system.on_battle_end = self._on_battle_end_hook
            
            self.logger.info("Integração com sistema de batalha concluída")
            
        except Exception as e:
            self.logger.error(f"Erro na integração com batalha: {e}")
    
    def execute_waypoint_battle(self, waypoint: BattleWaypoint, 
                               use_external_system: bool = True) -> bool:
        """
        Executa batalha em waypoint usando sistema integrado.
        
        Args:
            waypoint: Waypoint onde executar batalha
            use_external_system: Se deve usar sistema de batalha externo
        
        Returns:
            True se batalha foi bem-sucedida
        """
        try:
            self.logger.info(f"Executando batalha em waypoint: {waypoint.name}")
            
            # Notificar chegada ao waypoint
            self._trigger_event('waypoint_reached', waypoint=waypoint)
            
            # Escolher método de execução
            if use_external_system and self.battle_system:
                result = self._execute_with_external_battle_system(waypoint)
            else:
                result = self._execute_with_internal_battle_logic(waypoint)
            
            # Registrar resultado
            self._record_battle_result(waypoint, result)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Erro na execução de batalha: {e}")
            return False
    
    def _execute_with_external_battle_system(self, waypoint: BattleWaypoint) -> bool:
        """Executa batalha usando sistema externo."""
        try:
            if not self.battle_system:
                return False
            
            # Preparar configuração para sistema externo
            battle_config = waypoint.battle_config.copy()
            battle_config.update({
                'waypoint_id': waypoint.id,
                'waypoint_name': waypoint.name,
                'waypoint_type': waypoint.waypoint_type.value,
                'position': (waypoint.x, waypoint.y)
            })
            
            # Executar batalha
            if hasattr(self.battle_system, 'execute_battle'):
                result = self.battle_system.execute_battle(battle_config)
                return bool(result)
            else:
                self.logger.warning("Sistema de batalha não possui método execute_battle")
                return False
            
        except Exception as e:
            self.logger.error(f"Erro no sistema externo de batalha: {e}")
            return False
    
    def _execute_with_internal_battle_logic(self, waypoint: BattleWaypoint) -> bool:
        """Executa batalha usando lógica interna."""
        try:
            # Criar contexto de batalha
            context = self.battle_logic.create_battle_context(waypoint)
            
            # Executar batalha
            result = self.battle_logic.execute_battle(context)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Erro na lógica interna de batalha: {e}")
            return False
    
    # === INTEGRAÇÃO COM SISTEMA DE MOVIMENTO ===
    
    def integrate_movement_system(self, movement_system):
        """
        Integra com sistema de movimento existente.
        
        Args:
            movement_system: Instância do sistema de movimento
        """
        try:
            self.movement_system = movement_system
            
            # Verificar métodos necessários
            required_methods = ['move_to_position', 'get_current_position', 'is_moving']
            for method in required_methods:
                if not hasattr(movement_system, method):
                    self.logger.warning(f"Sistema de movimento não possui método: {method}")
            
            self.logger.info("Integração com sistema de movimento concluída")
            
        except Exception as e:
            self.logger.error(f"Erro na integração com movimento: {e}")
    
    def move_to_waypoint(self, waypoint: BattleWaypoint) -> bool:
        """
        Move para waypoint usando sistema integrado.
        
        Args:
            waypoint: Waypoint de destino
        
        Returns:
            True se movimento foi bem-sucedido
        """
        try:
            if not self.movement_system:
                self.logger.warning("Sistema de movimento não integrado")
                return False
            
            target_position = (waypoint.x, waypoint.y)
            
            self.logger.info(f"Movendo para waypoint: {waypoint.name} em {target_position}")
            
            # Usar sistema de movimento
            if hasattr(self.movement_system, 'move_to_position'):
                result = self.movement_system.move_to_position(target_position)
                return bool(result)
            else:
                self.logger.warning("Sistema de movimento não possui método move_to_position")
                return False
            
        except Exception as e:
            self.logger.error(f"Erro no movimento: {e}")
            return False
    
    def get_current_position(self) -> Optional[tuple]:
        """Obtém posição atual do sistema de movimento."""
        try:
            if self.movement_system and hasattr(self.movement_system, 'get_current_position'):
                return self.movement_system.get_current_position()
            return None
        except Exception as e:
            self.logger.error(f"Erro ao obter posição: {e}")
            return None
    
    # === INTEGRAÇÃO COM SISTEMA DE CURA ===
    
    def integrate_heal_system(self, heal_system):
        """
        Integra com sistema de cura existente.
        
        Args:
            heal_system: Instância do sistema de cura
        """
        try:
            self.heal_system = heal_system
            
            # Verificar métodos necessários
            if hasattr(heal_system, 'check_health_status'):
                # Configurar hook para verificação de HP baixo
                self.add_event_hook('health_low', self._on_health_low)
            
            self.logger.info("Integração com sistema de cura concluída")
            
        except Exception as e:
            self.logger.error(f"Erro na integração com cura: {e}")
    
    def check_health_and_heal(self) -> bool:
        """
        Verifica saúde e executa cura se necessário.
        
        Returns:
            True se cura foi executada ou não necessária
        """
        try:
            if not self.heal_system:
                return True  # Se não há sistema, assumir OK
            
            # Verificar status de saúde
            if hasattr(self.heal_system, 'check_health_status'):
                health_status = self.heal_system.check_health_status()
                
                if health_status and health_status.get('needs_healing', False):
                    self.logger.info("HP baixo detectado, executando cura")
                    
                    # Trigger evento de HP baixo
                    self._trigger_event('health_low', health_status=health_status)
                    
                    # Executar cura
                    if hasattr(self.heal_system, 'execute_heal'):
                        return self.heal_system.execute_heal()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erro na verificação de saúde: {e}")
            return False
    
    # === INTEGRAÇÃO COM DETECÇÃO DE GM ===
    
    def integrate_gm_detection(self, gm_detection):
        """
        Integra com sistema de detecção de GM.
        
        Args:
            gm_detection: Instância do sistema de detecção de GM
        """
        try:
            self.gm_detection = gm_detection
            
            # Configurar callback para detecção de GM
            if hasattr(gm_detection, 'on_gm_detected'):
                gm_detection.on_gm_detected = self._on_gm_detected
            
            self.logger.info("Integração com detecção de GM concluída")
            
        except Exception as e:
            self.logger.error(f"Erro na integração com GM detection: {e}")
    
    def _on_gm_detected(self, detection_data: Dict[str, Any]):
        """Callback para quando GM é detectado."""
        try:
            self.logger.warning("GM detectado! Pausando execução de waypoints")
            
            # Trigger evento de GM detectado
            self._trigger_event('gm_detected', detection_data=detection_data)
            
            # Pausar execução atual
            self.pause_route_execution()
            
        except Exception as e:
            self.logger.error(f"Erro no callback de GM: {e}")
    
    # === EXECUÇÃO DE ROTAS INTEGRADA ===
    
    def execute_integrated_route(self, route: OptimizedRoute) -> Dict[str, Any]:
        """
        Executa rota completa com todas as integrações.
        
        Args:
            route: Rota otimizada para executar
        
        Returns:
            Resultado da execução
        """
        try:
            self.current_route = route
            self.current_waypoint_index = 0
            self.integration_active = True
            
            self.logger.info(f"Iniciando execução integrada de rota com {len(route.waypoints)} waypoints")
            
            # Trigger evento de início de rota
            self._trigger_event('route_started', route=route)
            
            execution_results = []
            total_start_time = time.time()
            
            for i, waypoint in enumerate(route.waypoints):
                if not self.integration_active:
                    self.logger.info("Execução pausada ou cancelada")
                    break
                
                self.current_waypoint_index = i
                
                # Verificar saúde antes de cada waypoint
                if not self.check_health_and_heal():
                    self.logger.warning("Falha na verificação/cura de saúde")
                    continue
                
                # Verificar GM antes de cada waypoint
                if self.gm_detection and hasattr(self.gm_detection, 'check_for_gm'):
                    if self.gm_detection.check_for_gm():
                        self.logger.warning("GM detectado, pausando execução")
                        break
                
                # Executar waypoint
                waypoint_result = self._execute_integrated_waypoint(waypoint)
                execution_results.append(waypoint_result)
                
                # Pequena pausa entre waypoints
                time.sleep(0.5)
            
            total_duration = time.time() - total_start_time
            
            # Calcular estatísticas
            successful_waypoints = sum(1 for result in execution_results if result['success'])
            
            final_result = {
                'success': True,
                'route_completed': len(execution_results) == len(route.waypoints),
                'waypoints_executed': len(execution_results),
                'successful_waypoints': successful_waypoints,
                'failed_waypoints': len(execution_results) - successful_waypoints,
                'total_duration': total_duration,
                'execution_results': execution_results
            }
            
            # Trigger evento de fim de rota
            self._trigger_event('route_completed', route=route, result=final_result)
            
            # Registrar execução no analytics
            self._record_route_execution(route, execution_results, total_duration)
            
            self.integration_active = False
            self.current_route = None
            
            return final_result
            
        except Exception as e:
            self.logger.error(f"Erro na execução integrada: {e}")
            self.integration_active = False
            return {
                'success': False,
                'error': str(e)
            }
    
    def _execute_integrated_waypoint(self, waypoint: BattleWaypoint) -> Dict[str, Any]:
        """Executa waypoint único com todas as integrações."""
        try:
            start_time = time.time()
            
            # 1. Movimento para waypoint
            movement_success = True
            if self.movement_system:
                movement_success = self.move_to_waypoint(waypoint)
                if not movement_success:
                    return {
                        'waypoint_id': waypoint.id,
                        'waypoint_name': waypoint.name,
                        'success': False,
                        'error': 'Movimento falhou',
                        'duration': time.time() - start_time
                    }
            
            # 2. Aguardar chegada ao local
            time.sleep(1.0)
            
            # 3. Executar batalha
            battle_success = self.execute_waypoint_battle(waypoint)
            
            duration = time.time() - start_time
            
            return {
                'waypoint_id': waypoint.id,
                'waypoint_name': waypoint.name,
                'success': battle_success,
                'movement_success': movement_success,
                'battle_success': battle_success,
                'duration': duration
            }
            
        except Exception as e:
            self.logger.error(f"Erro na execução integrada do waypoint: {e}")
            return {
                'waypoint_id': waypoint.id,
                'waypoint_name': waypoint.name,
                'success': False,
                'error': str(e),
                'duration': time.time() - start_time
            }
    
    # === SISTEMA DE EVENTOS ===
    
    def add_event_hook(self, event_name: str, callback: Callable):
        """
        Adiciona hook para evento.
        
        Args:
            event_name: Nome do evento
            callback: Função de callback
        """
        if event_name in self.event_hooks:
            self.event_hooks[event_name].append(callback)
            self.logger.debug(f"Hook adicionado para evento: {event_name}")
    
    def remove_event_hook(self, event_name: str, callback: Callable):
        """Remove hook de evento."""
        if event_name in self.event_hooks and callback in self.event_hooks[event_name]:
            self.event_hooks[event_name].remove(callback)
            self.logger.debug(f"Hook removido do evento: {event_name}")
    
    def _trigger_event(self, event_name: str, **kwargs):
        """Trigger evento para todos os hooks registrados."""
        try:
            if event_name in self.event_hooks:
                for hook in self.event_hooks[event_name]:
                    try:
                        hook(**kwargs)
                    except Exception as e:
                        self.logger.error(f"Erro no hook {hook} para evento {event_name}: {e}")
        except Exception as e:
            self.logger.error(f"Erro ao trigger evento {event_name}: {e}")
    
    # === CONTROLE DE EXECUÇÃO ===
    
    def pause_route_execution(self):
        """Pausa execução da rota atual."""
        self.integration_active = False
        self.logger.info("Execução de rota pausada")
    
    def resume_route_execution(self):
        """Resume execução da rota atual."""
        if self.current_route:
            self.integration_active = True
            self.logger.info("Execução de rota resumida")
    
    def cancel_route_execution(self):
        """Cancela execução da rota atual."""
        self.integration_active = False
        self.current_route = None
        self.current_waypoint_index = 0
        self.logger.info("Execução de rota cancelada")
    
    # === CALLBACKS INTERNOS ===
    
    def _on_battle_start_hook(self, **kwargs):
        """Hook interno para início de batalha."""
        self._trigger_event('battle_started', **kwargs)
    
    def _on_battle_end_hook(self, **kwargs):
        """Hook interno para fim de batalha."""
        self._trigger_event('battle_completed', **kwargs)
    
    def _on_health_low(self, **kwargs):
        """Hook interno para HP baixo."""
        self.logger.warning("HP baixo detectado durante execução de waypoint")
    
    # === REGISTRO E ANALYTICS ===
    
    def _record_battle_result(self, waypoint: BattleWaypoint, result: bool):
        """Registra resultado de batalha."""
        try:
            # Registrar no waypoint manager
            self.waypoint_manager.record_waypoint_execution(waypoint.id, result)
            
            # Registrar no analytics (seria implementado com timing real)
            duration = 15.0  # Placeholder - seria medido durante execução
            self.analytics.record_waypoint_execution(
                waypoint=waypoint,
                duration=duration,
                success=result,
                route_context=self.current_route.optimization_strategy.value if self.current_route else None
            )
            
        except Exception as e:
            self.logger.error(f"Erro ao registrar resultado: {e}")
    
    def _record_route_execution(self, route: OptimizedRoute, 
                               execution_results: List[Dict[str, Any]], 
                               total_duration: float):
        """Registra execução de rota."""
        try:
            # Converter resultados para formato do analytics
            from ..analytics.waypoint_analytics import WaypointExecution
            
            waypoint_executions = []
            for result in execution_results:
                waypoint = self.waypoint_manager.get_waypoint(result['waypoint_id'])
                if waypoint:
                    waypoint_executions.append(WaypointExecution(
                        waypoint_id=waypoint.id,
                        waypoint_name=waypoint.name,
                        waypoint_type=waypoint.waypoint_type,
                        timestamp=time.time(),
                        duration=result['duration'],
                        success=result['success']
                    ))
            
            # Registrar no analytics
            self.analytics.record_route_execution(route, waypoint_executions, total_duration)
            
        except Exception as e:
            self.logger.error(f"Erro ao registrar rota: {e}")
    
    # === UTILITÁRIOS ===
    
    def get_integration_status(self) -> Dict[str, Any]:
        """Retorna status das integrações."""
        return {
            'battle_system_integrated': self.battle_system is not None,
            'movement_system_integrated': self.movement_system is not None,
            'heal_system_integrated': self.heal_system is not None,
            'gm_detection_integrated': self.gm_detection is not None,
            'integration_active': self.integration_active,
            'current_route_active': self.current_route is not None,
            'current_waypoint_index': self.current_waypoint_index,
            'event_hooks_registered': {
                event: len(hooks) for event, hooks in self.event_hooks.items()
            }
        }
    
    def create_quick_route(self, waypoint_ids: List[str], 
                          start_position: tuple = None) -> Optional[OptimizedRoute]:
        """
        Cria rota rápida para execução.
        
        Args:
            waypoint_ids: IDs dos waypoints
            start_position: Posição inicial
        
        Returns:
            Rota otimizada ou None
        """
        try:
            # Buscar waypoints
            waypoints = []
            for wp_id in waypoint_ids:
                waypoint = self.waypoint_manager.get_waypoint(wp_id)
                if waypoint and waypoint.enabled:
                    waypoints.append(waypoint)
            
            if not waypoints:
                return None
            
            # Usar posição atual se não fornecida
            if start_position is None:
                start_position = self.get_current_position() or (0, 0)
            
            # Otimizar rota
            route = self.route_optimizer.optimize_route(
                waypoints=waypoints,
                start_position=start_position,
                strategy=None  # Usar estratégia padrão
            )
            
            return route
            
        except Exception as e:
            self.logger.error(f"Erro ao criar rota rápida: {e}")
            return None
    
    def execute_waypoint_by_id(self, waypoint_id: str) -> Dict[str, Any]:
        """
        Executa waypoint específico por ID.
        
        Args:
            waypoint_id: ID do waypoint
        
        Returns:
            Resultado da execução
        """
        try:
            waypoint = self.waypoint_manager.get_waypoint(waypoint_id)
            if not waypoint:
                return {
                    'success': False,
                    'error': 'Waypoint não encontrado'
                }
            
            result = self._execute_integrated_waypoint(waypoint)
            return result
            
        except Exception as e:
            self.logger.error(f"Erro ao executar waypoint: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_nearby_waypoints(self, radius: int = 100) -> List[BattleWaypoint]:
        """
        Busca waypoints próximos à posição atual.
        
        Args:
            radius: Raio de busca
        
        Returns:
            Lista de waypoints próximos
        """
        try:
            current_pos = self.get_current_position()
            if not current_pos:
                return []
            
            return self.waypoint_manager.get_waypoints_in_region(
                x=current_pos[0],
                y=current_pos[1],
                radius=radius
            )
            
        except Exception as e:
            self.logger.error(f"Erro ao buscar waypoints próximos: {e}")
            return []
    
    # === DETECÇÃO AUTOMÁTICA E ANALYTICS ===
    
    def enable_auto_detection(self, screen_capture_interval: float = 5.0,
                             confidence_threshold: float = 0.8,
                             auto_create_waypoints: bool = False):
        """
        Ativa detecção automática de waypoints.
        
        Args:
            screen_capture_interval: Intervalo entre capturas (segundos)
            confidence_threshold: Threshold mínimo de confiança
            auto_create_waypoints: Se deve criar waypoints automaticamente
        """
        try:
            self.auto_detection_config = {
                'enabled': True,
                'screen_capture_interval': screen_capture_interval,
                'confidence_threshold': confidence_threshold,
                'auto_create_waypoints': auto_create_waypoints,
                'last_capture_time': 0,
                'detection_history': [],
                'auto_created_count': 0
            }
            
            self.logger.info("Detecção automática de waypoints ativada")
            
        except Exception as e:
            self.logger.error(f"Erro ao ativar detecção automática: {e}")
    
    def disable_auto_detection(self):
        """Desativa detecção automática de waypoints."""
        self.auto_detection_config = {'enabled': False}
        self.logger.info("Detecção automática desativada")
    
    def process_auto_detection(self, screen_image=None) -> Dict[str, Any]:
        """
        Processa detecção automática se habilitada e no intervalo correto.
        
        Args:
            screen_image: Imagem da tela (opcional, será capturada se None)
            
        Returns:
            Resultado da detecção
        """
        try:
            config = getattr(self, 'auto_detection_config', {'enabled': False})
            
            if not config.get('enabled', False):
                return {'enabled': False}
            
            current_time = time.time()
            last_capture = config.get('last_capture_time', 0)
            interval = config.get('screen_capture_interval', 5.0)
            
            # Verificar se é hora de nova captura
            if current_time - last_capture < interval:
                return {
                    'skipped': True,
                    'reason': 'interval_not_reached',
                    'next_capture_in': interval - (current_time - last_capture)
                }
            
            # Capturar tela se não fornecida
            if screen_image is None:
                screen_image = self._capture_screen()
                if screen_image is None:
                    return {'error': 'failed_to_capture_screen'}
            
            # Executar detecção usando waypoint detector
            from ..detectors.waypoint_detector import WaypointDetector
            detector = WaypointDetector()
            
            candidates = detector.detect_waypoints(screen_image)
            
            # Filtrar por confiança
            confidence_threshold = config.get('confidence_threshold', 0.8)
            high_confidence_candidates = [
                candidate for candidate in candidates 
                if candidate.confidence >= confidence_threshold
            ]
            
            # Atualizar histórico
            detection_result = {
                'timestamp': current_time,
                'total_candidates': len(candidates),
                'high_confidence_candidates': len(high_confidence_candidates),
                'candidates': high_confidence_candidates,
                'auto_created': []
            }
            
            config['detection_history'].append(detection_result)
            config['last_capture_time'] = current_time
            
            # Manter apenas últimas 100 detecções no histórico
            if len(config['detection_history']) > 100:
                config['detection_history'] = config['detection_history'][-100:]
            
            # Auto-criar waypoints se habilitado
            if config.get('auto_create_waypoints', False) and high_confidence_candidates:
                created_waypoints = self._auto_create_waypoints(high_confidence_candidates)
                detection_result['auto_created'] = created_waypoints
                config['auto_created_count'] += len(created_waypoints)
            
            # Trigger analytics
            self._update_detection_analytics(detection_result)
            
            self.logger.debug(f"Detecção automática processada: {len(high_confidence_candidates)} candidatos")
            
            return {
                'success': True,
                'detection_result': detection_result,
                'statistics': self._get_detection_statistics()
            }
            
        except Exception as e:
            self.logger.error(f"Erro na detecção automática: {e}")
            return {'error': str(e)}
    
    def _capture_screen(self):
        """Captura tela do jogo."""
        try:
            import pyautogui
            
            # Capturar tela inteira ou região específica do jogo
            screenshot = pyautogui.screenshot()
            
            # Converter para formato numpy se necessário
            import numpy as np
            from PIL import Image
            
            if isinstance(screenshot, Image.Image):
                return np.array(screenshot)
            
            return screenshot
            
        except Exception as e:
            self.logger.error(f"Erro ao capturar tela: {e}")
            return None
    
    def _auto_create_waypoints(self, candidates: List) -> List[Dict[str, Any]]:
        """
        Cria waypoints automaticamente a partir de candidatos detectados.
        
        Args:
            candidates: Lista de candidatos detectados
            
        Returns:
            Lista de waypoints criados
        """
        created_waypoints = []
        
        try:
            for candidate in candidates:
                # Verificar se já existe waypoint próximo
                nearby_waypoints = self.waypoint_manager.get_waypoints_in_region(
                    x=candidate.x,
                    y=candidate.y,
                    radius=50  # 50 pixels de tolerância
                )
                
                if nearby_waypoints:
                    self.logger.debug(f"Waypoint próximo já existe em ({candidate.x}, {candidate.y})")
                    continue
                
                # Gerar nome único
                auto_name = f"Auto_{candidate.detection_method.value}_{candidate.x}_{candidate.y}"
                
                # Criar waypoint
                waypoint = self.waypoint_manager.create_waypoint(
                    name=auto_name,
                    x=candidate.x,
                    y=candidate.y,
                    waypoint_type=candidate.waypoint_type,
                    priority=candidate.suggested_priority,
                    battle_config={
                        'auto_created': True,
                        'detection_confidence': candidate.confidence,
                        'detection_method': candidate.detection_method.value,
                        'detection_timestamp': time.time(),
                        'needs_verification': True
                    }
                )
                
                created_waypoints.append({
                    'waypoint_id': waypoint.id,
                    'name': waypoint.name,
                    'position': (waypoint.x, waypoint.y),
                    'confidence': candidate.confidence,
                    'type': waypoint.waypoint_type.value
                })
                
                self.logger.info(f"Waypoint auto-criado: {auto_name} com confiança {candidate.confidence:.2f}")
            
        except Exception as e:
            self.logger.error(f"Erro ao auto-criar waypoints: {e}")
        
        return created_waypoints
    
    def _update_detection_analytics(self, detection_result: Dict[str, Any]):
        """Atualiza analytics de detecção."""
        try:
            # Registrar no sistema de analytics
            if hasattr(self, 'analytics') and self.analytics:
                self.analytics.record_detection_event({
                    'timestamp': detection_result['timestamp'],
                    'candidates_found': detection_result['total_candidates'],
                    'high_confidence_found': detection_result['high_confidence_candidates'],
                    'waypoints_created': len(detection_result.get('auto_created', [])),
                    'detection_method': 'auto_detection'
                })
        
        except Exception as e:
            self.logger.error(f"Erro ao atualizar analytics de detecção: {e}")
    
    def _get_detection_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas de detecção automática."""
        try:
            config = getattr(self, 'auto_detection_config', {})
            history = config.get('detection_history', [])
            
            if not history:
                return {
                    'total_detections': 0,
                    'total_candidates': 0,
                    'auto_created_waypoints': 0,
                    'average_confidence': 0.0,
                    'detection_rate': 0.0
                }
            
            # Calcular estatísticas
            total_detections = len(history)
            total_candidates = sum(d['total_candidates'] for d in history)
            high_confidence_total = sum(d['high_confidence_candidates'] for d in history)
            auto_created_total = config.get('auto_created_count', 0)
            
            # Taxa de detecção por minuto (últimos 60 detecções)
            recent_history = history[-60:]
            if len(recent_history) > 1:
                time_span = recent_history[-1]['timestamp'] - recent_history[0]['timestamp']
                detection_rate = len(recent_history) / (time_span / 60.0) if time_span > 0 else 0.0
            else:
                detection_rate = 0.0
            
            # Confiança média dos candidatos de alta confiança
            all_candidates = []
            for detection in history:
                all_candidates.extend(detection.get('candidates', []))
            
            average_confidence = 0.0
            if all_candidates:
                average_confidence = sum(c.confidence for c in all_candidates) / len(all_candidates)
            
            return {
                'total_detections': total_detections,
                'total_candidates': total_candidates,
                'high_confidence_candidates': high_confidence_total,
                'auto_created_waypoints': auto_created_total,
                'average_confidence': average_confidence,
                'detection_rate_per_minute': detection_rate,
                'enabled': config.get('enabled', False),
                'last_detection': history[-1]['timestamp'] if history else None
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao obter estatísticas de detecção: {e}")
            return {}
    
    def get_detection_insights(self) -> Dict[str, Any]:
        """
        Gera insights inteligentes sobre detecções e performance.
        
        Returns:
            Insights e recomendações
        """
        try:
            config = getattr(self, 'auto_detection_config', {})
            history = config.get('detection_history', [])
            stats = self._get_detection_statistics()
            
            insights = {
                'performance_analysis': [],
                'recommendations': [],
                'alerts': [],
                'trends': {}
            }
            
            if not history:
                insights['alerts'].append("Nenhum histórico de detecção disponível")
                return insights
            
            # Análise de performance
            if stats['detection_rate_per_minute'] < 0.5:
                insights['performance_analysis'].append("Taxa de detecção baixa - considere reduzir intervalo")
            elif stats['detection_rate_per_minute'] > 5.0:
                insights['performance_analysis'].append("Taxa de detecção muito alta - considere aumentar intervalo")
            
            # Análise de confiança
            avg_confidence = stats['average_confidence']
            if avg_confidence < 0.6:
                insights['alerts'].append("Confiança média baixa - verifique configurações de detecção")
                insights['recommendations'].append("Ajustar templates ou threshold de confiança")
            elif avg_confidence > 0.9:
                insights['performance_analysis'].append("Excelente confiança nas detecções")
            
            # Análise de tendências (últimas 10 detecções vs 10 anteriores)
            if len(history) >= 20:
                recent_10 = history[-10:]
                previous_10 = history[-20:-10]
                
                recent_avg = sum(d['high_confidence_candidates'] for d in recent_10) / 10
                previous_avg = sum(d['high_confidence_candidates'] for d in previous_10) / 10
                
                if recent_avg > previous_avg * 1.2:
                    insights['trends']['detection_improvement'] = True
                    insights['performance_analysis'].append("Melhoria na taxa de detecção recente")
                elif recent_avg < previous_avg * 0.8:
                    insights['trends']['detection_decline'] = True
                    insights['alerts'].append("Declínio na taxa de detecção recente")
            
            # Recomendações baseadas em waypoints auto-criados
            if stats['auto_created_waypoints'] > 50:
                insights['recommendations'].append("Muitos waypoints auto-criados - considere revisão manual")
            elif stats['auto_created_waypoints'] == 0 and stats['total_detections'] > 10:
                insights['recommendations'].append("Nenhum waypoint auto-criado - verificar configurações")
            
            # Alertas de sistema
            if config.get('enabled', False):
                last_detection = stats.get('last_detection')
                if last_detection and time.time() - last_detection > 300:  # 5 minutos
                    insights['alerts'].append("Sistema de detecção não está processando há mais de 5 minutos")
            
            return insights
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar insights de detecção: {e}")
            return {'error': str(e)}
    
    def optimize_detection_settings(self) -> Dict[str, Any]:
        """
        Otimiza automaticamente configurações de detecção baseado no histórico.
        
        Returns:
            Configurações otimizadas
        """
        try:
            config = getattr(self, 'auto_detection_config', {})
            history = config.get('detection_history', [])
            
            if len(history) < 10:
                return {
                    'optimized': False,
                    'reason': 'insufficient_data',
                    'recommendations': ['Colete mais dados antes de otimizar']
                }
            
            stats = self._get_detection_statistics()
            current_interval = config.get('screen_capture_interval', 5.0)
            current_threshold = config.get('confidence_threshold', 0.8)
            
            # Otimizar intervalo baseado na taxa de detecção
            optimal_interval = current_interval
            if stats['detection_rate_per_minute'] < 1.0:
                optimal_interval = max(1.0, current_interval * 0.8)  # Reduzir intervalo
            elif stats['detection_rate_per_minute'] > 10.0:
                optimal_interval = min(10.0, current_interval * 1.2)  # Aumentar intervalo
            
            # Otimizar threshold baseado na distribuição de confiança
            optimal_threshold = current_threshold
            if stats['average_confidence'] > 0.95:
                optimal_threshold = min(0.95, current_threshold + 0.05)  # Aumentar threshold
            elif stats['average_confidence'] < 0.7:
                optimal_threshold = max(0.5, current_threshold - 0.05)  # Reduzir threshold
            
            # Aplicar otimizações se significativas
            optimizations_applied = []
            
            if abs(optimal_interval - current_interval) > 0.5:
                config['screen_capture_interval'] = optimal_interval
                optimizations_applied.append(f"Intervalo: {current_interval}s → {optimal_interval}s")
            
            if abs(optimal_threshold - current_threshold) > 0.05:
                config['confidence_threshold'] = optimal_threshold
                optimizations_applied.append(f"Threshold: {current_threshold} → {optimal_threshold}")
            
            result = {
                'optimized': len(optimizations_applied) > 0,
                'optimizations_applied': optimizations_applied,
                'new_settings': {
                    'screen_capture_interval': config.get('screen_capture_interval'),
                    'confidence_threshold': config.get('confidence_threshold')
                },
                'performance_metrics': stats
            }
            
            if optimizations_applied:
                self.logger.info(f"Configurações de detecção otimizadas: {optimizations_applied}")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Erro ao otimizar configurações: {e}")
            return {'error': str(e)}
    
    def export_detection_data(self, format: str = 'json') -> Dict[str, Any]:
        """
        Exporta dados de detecção para análise externa.
        
        Args:
            format: Formato de exportação ('json', 'csv')
            
        Returns:
            Dados exportados
        """
        try:
            config = getattr(self, 'auto_detection_config', {})
            history = config.get('detection_history', [])
            stats = self._get_detection_statistics()
            insights = self.get_detection_insights()
            
            export_data = {
                'export_info': {
                    'timestamp': time.time(),
                    'format': format,
                    'total_records': len(history)
                },
                'statistics': stats,
                'insights': insights,
                'configuration': {
                    'enabled': config.get('enabled', False),
                    'screen_capture_interval': config.get('screen_capture_interval'),
                    'confidence_threshold': config.get('confidence_threshold'),
                    'auto_create_waypoints': config.get('auto_create_waypoints', False)
                },
                'detection_history': []
            }
            
            # Processar histórico para exportação
            for detection in history:
                record = {
                    'timestamp': detection['timestamp'],
                    'total_candidates': detection['total_candidates'],
                    'high_confidence_candidates': detection['high_confidence_candidates'],
                    'auto_created_count': len(detection.get('auto_created', []))
                }
                
                # Adicionar dados dos candidatos se formato JSON
                if format == 'json':
                    record['candidates'] = [
                        {
                            'x': c.x,
                            'y': c.y,
                            'confidence': c.confidence,
                            'type': c.waypoint_type.value,
                            'method': c.detection_method.value
                        }
                        for c in detection.get('candidates', [])
                    ]
                
                export_data['detection_history'].append(record)
            
            return {
                'success': True,
                'export_data': export_data,
                'file_size_estimate': len(str(export_data))  # Estimativa em caracteres
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao exportar dados de detecção: {e}")
            return {'error': str(e)}