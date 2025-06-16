"""
Controller MVC para gerenciamento de waypoints.
Coordena operações entre interface, lógica de negócio e dados.
"""

import time
from typing import Dict, Any, List, Optional, Tuple
from enum import Enum

from waypoints import (
    WaypointManager, BattleWaypoint, WaypointType, WaypointPriority,
    WaypointDetector, RouteOptimizer, OptimizationStrategy,
    WaypointBattleLogic, BattleContext, WaypointAnalytics
)
from utils.unified_logging import get_logger


class WaypointControllerState(Enum):
    """Estados do controller de waypoints."""
    IDLE = "idle"
    DETECTING = "detecting" 
    OPTIMIZING = "optimizing"
    EXECUTING = "executing"
    ANALYZING = "analyzing"


class WaypointController:
    """
    Controller principal para sistema de waypoints.
    Implementa padrão MVC e coordena todos os componentes.
    """
    
    def __init__(self):
        self.logger = get_logger('WaypointController')
        
        # Estado do controller
        self.state = WaypointControllerState.IDLE
        self.is_active = False
        
        # Componentes principais
        self.waypoint_manager = WaypointManager()
        self.detector = WaypointDetector()
        self.route_optimizer = RouteOptimizer()
        self.battle_logic = WaypointBattleLogic()
        self.analytics = WaypointAnalytics()
        
        # Cache de operações
        self.last_detection_result = None
        self.last_optimized_route = None
        self.current_battle_context = None
        
        # Configurações
        self.auto_detect_enabled = False
        self.auto_optimize_enabled = True
        self.preferred_strategy = OptimizationStrategy.BALANCED
        
        # Estatísticas do controller
        self.operations_count = 0
        self.successful_operations = 0
        self.start_time = time.time()
        
        self.logger.info("WaypointController inicializado")
    
    # === OPERAÇÕES DE WAYPOINT ===
    
    def create_waypoint(self, name: str, x: int, y: int,
                       waypoint_type: WaypointType = WaypointType.BATTLE,
                       priority: WaypointPriority = WaypointPriority.NORMAL,
                       battle_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Cria novo waypoint.
        
        Args:
            name: Nome do waypoint
            x, y: Coordenadas
            waypoint_type: Tipo do waypoint
            priority: Prioridade
            battle_config: Configuração de batalha
        
        Returns:
            Resultado da operação
        """
        try:
            self.operations_count += 1
            self.logger.info(f"Criando waypoint: {name} em ({x}, {y})")
            
            waypoint = self.waypoint_manager.create_waypoint(
                name=name,
                x=x,
                y=y,
                waypoint_type=waypoint_type,
                priority=priority,
                battle_config=battle_config
            )
            
            self.successful_operations += 1
            
            return {
                'success': True,
                'waypoint_id': waypoint.id,
                'message': f'Waypoint "{name}" criado com sucesso'
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao criar waypoint: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': 'Falha ao criar waypoint'
            }
    
    def get_waypoint(self, waypoint_id: str) -> Dict[str, Any]:
        """
        Busca waypoint por ID.
        
        Args:
            waypoint_id: ID do waypoint
        
        Returns:
            Dados do waypoint ou erro
        """
        try:
            waypoint = self.waypoint_manager.get_waypoint(waypoint_id)
            
            if not waypoint:
                return {
                    'success': False,
                    'message': 'Waypoint não encontrado'
                }
            
            # Incluir analytics se disponível
            analytics = self.analytics.get_waypoint_analytics(waypoint_id)
            
            return {
                'success': True,
                'waypoint': waypoint.to_dict(),
                'analytics': analytics if 'error' not in analytics else None
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao buscar waypoint: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_waypoint(self, waypoint_id: str, **updates) -> Dict[str, Any]:
        """
        Atualiza waypoint.
        
        Args:
            waypoint_id: ID do waypoint
            **updates: Campos a atualizar
        
        Returns:
            Resultado da operação
        """
        try:
            self.operations_count += 1
            
            success = self.waypoint_manager.update_waypoint(waypoint_id, **updates)
            
            if success:
                self.successful_operations += 1
                return {
                    'success': True,
                    'message': 'Waypoint atualizado com sucesso'
                }
            else:
                return {
                    'success': False,
                    'message': 'Falha ao atualizar waypoint'
                }
            
        except Exception as e:
            self.logger.error(f"Erro ao atualizar waypoint: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def delete_waypoint(self, waypoint_id: str) -> Dict[str, Any]:
        """
        Remove waypoint.
        
        Args:
            waypoint_id: ID do waypoint
        
        Returns:
            Resultado da operação
        """
        try:
            self.operations_count += 1
            
            success = self.waypoint_manager.delete_waypoint(waypoint_id)
            
            if success:
                self.successful_operations += 1
                return {
                    'success': True,
                    'message': 'Waypoint removido com sucesso'
                }
            else:
                return {
                    'success': False,
                    'message': 'Falha ao remover waypoint'
                }
            
        except Exception as e:
            self.logger.error(f"Erro ao remover waypoint: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def list_waypoints(self, sort_by: str = "priority",
                      filter_type: Optional[WaypointType] = None,
                      enabled_only: bool = False) -> Dict[str, Any]:
        """
        Lista waypoints com filtros.
        
        Args:
            sort_by: Campo para ordenação
            filter_type: Filtrar por tipo
            enabled_only: Apenas waypoints habilitados
        
        Returns:
            Lista de waypoints
        """
        try:
            # Obter waypoints ordenados
            waypoints = self.waypoint_manager.get_sorted_waypoints(sort_by)
            
            # Aplicar filtros
            if filter_type:
                waypoints = [wp for wp in waypoints if wp.waypoint_type == filter_type]
            
            if enabled_only:
                waypoints = [wp for wp in waypoints if wp.enabled]
            
            # Converter para dicionários
            waypoints_data = []
            for waypoint in waypoints:
                wp_data = waypoint.to_dict()
                # Adicionar analytics básicos
                if waypoint.usage_count > 0:
                    wp_data['success_rate'] = waypoint.success_rate
                waypoints_data.append(wp_data)
            
            return {
                'success': True,
                'waypoints': waypoints_data,
                'total_count': len(waypoints_data),
                'filters_applied': {
                    'sort_by': sort_by,
                    'filter_type': filter_type.value if filter_type else None,
                    'enabled_only': enabled_only
                }
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao listar waypoints: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    # === DETECÇÃO AUTOMÁTICA ===
    
    def detect_waypoints(self, screen_image, detection_method: str = None) -> Dict[str, Any]:
        """
        Executa detecção automática de waypoints.
        
        Args:
            screen_image: Imagem da tela
            detection_method: Método específico de detecção
        
        Returns:
            Candidatos detectados
        """
        try:
            self.state = WaypointControllerState.DETECTING
            self.operations_count += 1
            
            self.logger.info("Iniciando detecção automática de waypoints")
            
            # Executar detecção
            from waypoints.detectors.waypoint_detector import DetectionMethod
            method = None
            if detection_method:
                method = DetectionMethod(detection_method)
            
            candidates = self.detector.detect_waypoints(screen_image, method)
            
            # Cache resultado
            self.last_detection_result = {
                'timestamp': time.time(),
                'candidates': candidates,
                'method': detection_method
            }
            
            self.successful_operations += 1
            self.state = WaypointControllerState.IDLE
            
            # Converter candidatos para dicionários
            candidates_data = [candidate.to_dict() for candidate in candidates]
            
            return {
                'success': True,
                'candidates': candidates_data,
                'detection_count': len(candidates),
                'method_used': detection_method or 'hybrid',
                'timestamp': time.time()
            }
            
        except Exception as e:
            self.logger.error(f"Erro na detecção: {e}")
            self.state = WaypointControllerState.IDLE
            return {
                'success': False,
                'error': str(e)
            }
    
    def auto_create_from_detection(self, candidate_indices: List[int] = None) -> Dict[str, Any]:
        """
        Cria waypoints automaticamente a partir de detecção.
        
        Args:
            candidate_indices: Índices dos candidatos a criar (None = todos)
        
        Returns:
            Resultado da criação automática
        """
        try:
            if not self.last_detection_result:
                return {
                    'success': False,
                    'message': 'Nenhuma detecção recente disponível'
                }
            
            candidates = self.last_detection_result['candidates']
            
            # Filtrar candidatos se índices fornecidos
            if candidate_indices is not None:
                candidates = [candidates[i] for i in candidate_indices if i < len(candidates)]
            
            created_waypoints = []
            errors = []
            
            for candidate in candidates:
                try:
                    # Criar waypoint baseado no candidato
                    waypoint = self.waypoint_manager.create_waypoint(
                        name=candidate.suggested_name,
                        x=candidate.x,
                        y=candidate.y,
                        waypoint_type=candidate.waypoint_type,
                        priority=WaypointPriority.NORMAL,
                        battle_config={
                            'auto_created': True,
                            'detection_confidence': candidate.confidence,
                            'detection_method': candidate.detection_method.value
                        }
                    )
                    
                    created_waypoints.append({
                        'waypoint_id': waypoint.id,
                        'name': waypoint.name,
                        'confidence': candidate.confidence
                    })
                    
                except Exception as e:
                    errors.append(f"Erro ao criar waypoint em ({candidate.x}, {candidate.y}): {e}")
            
            return {
                'success': True,
                'created_waypoints': created_waypoints,
                'created_count': len(created_waypoints),
                'errors': errors,
                'message': f'{len(created_waypoints)} waypoints criados automaticamente'
            }
            
        except Exception as e:
            self.logger.error(f"Erro na criação automática: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    # === OTIMIZAÇÃO DE ROTAS ===
    
    def optimize_route(self, waypoint_ids: List[str],
                      start_position: Tuple[int, int],
                      strategy: str = "balanced",
                      constraints: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Otimiza rota através de waypoints.
        
        Args:
            waypoint_ids: IDs dos waypoints para rota
            start_position: Posição inicial
            strategy: Estratégia de otimização
            constraints: Restrições adicionais
        
        Returns:
            Rota otimizada
        """
        try:
            self.state = WaypointControllerState.OPTIMIZING
            self.operations_count += 1
            
            # Buscar waypoints
            waypoints = []
            for wp_id in waypoint_ids:
                waypoint = self.waypoint_manager.get_waypoint(wp_id)
                if waypoint:
                    waypoints.append(waypoint)
                else:
                    self.logger.warning(f"Waypoint não encontrado: {wp_id}")
            
            if not waypoints:
                return {
                    'success': False,
                    'message': 'Nenhum waypoint válido encontrado'
                }
            
            # Executar otimização
            optimization_strategy = OptimizationStrategy(strategy)
            
            optimized_route = self.route_optimizer.optimize_route(
                waypoints=waypoints,
                start_position=start_position,
                strategy=optimization_strategy,
                constraints=constraints
            )
            
            # Cache resultado
            self.last_optimized_route = optimized_route
            
            self.successful_operations += 1
            self.state = WaypointControllerState.IDLE
            
            # Preparar dados de resposta
            route_data = {
                'waypoint_count': optimized_route.waypoint_count,
                'total_distance': optimized_route.total_distance,
                'estimated_time': optimized_route.estimated_total_time,
                'route_score': optimized_route.route_score,
                'strategy_used': optimized_route.optimization_strategy.value,
                'waypoints': [
                    {
                        'id': wp.id,
                        'name': wp.name,
                        'x': wp.x,
                        'y': wp.y,
                        'type': wp.waypoint_type.value
                    }
                    for wp in optimized_route.waypoints
                ],
                'segments': [
                    {
                        'start': {'x': seg.start_waypoint.x, 'y': seg.start_waypoint.y},
                        'end': {'x': seg.end_waypoint.x, 'y': seg.end_waypoint.y},
                        'distance': seg.distance,
                        'estimated_time': seg.estimated_time
                    }
                    for seg in optimized_route.segments
                ]
            }
            
            return {
                'success': True,
                'route': route_data,
                'message': f'Rota otimizada com {len(waypoints)} waypoints'
            }
            
        except Exception as e:
            self.logger.error(f"Erro na otimização: {e}")
            self.state = WaypointControllerState.IDLE
            return {
                'success': False,
                'error': str(e)
            }
    
    # === EXECUÇÃO DE BATALHAS ===
    
    def execute_waypoint_battle(self, waypoint_id: str,
                               custom_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Executa batalha em waypoint específico.
        
        Args:
            waypoint_id: ID do waypoint
            custom_config: Configurações customizadas
        
        Returns:
            Resultado da batalha
        """
        try:
            self.state = WaypointControllerState.EXECUTING
            self.operations_count += 1
            
            # Buscar waypoint
            waypoint = self.waypoint_manager.get_waypoint(waypoint_id)
            if not waypoint:
                return {
                    'success': False,
                    'message': 'Waypoint não encontrado'
                }
            
            self.logger.info(f"Executando batalha em waypoint: {waypoint.name}")
            
            # Criar contexto de batalha
            context = self.battle_logic.create_battle_context(waypoint, custom_config)
            self.current_battle_context = context
            
            # Executar batalha
            start_time = time.time()
            battle_result = self.battle_logic.execute_battle(context)
            duration = time.time() - start_time
            
            # Registrar resultado no analytics
            self.analytics.record_waypoint_execution(
                waypoint=waypoint,
                duration=duration,
                success=battle_result,
                metadata={
                    'actions_taken': context.actions_taken,
                    'damage_dealt': context.damage_dealt,
                    'damage_received': context.damage_received,
                    'items_used': context.items_used
                }
            )
            
            # Registrar no waypoint manager
            self.waypoint_manager.record_waypoint_execution(waypoint_id, battle_result)
            
            self.current_battle_context = None
            
            if battle_result:
                self.successful_operations += 1
            
            self.state = WaypointControllerState.IDLE
            
            return {
                'success': True,
                'battle_result': battle_result,
                'duration': duration,
                'context_data': {
                    'actions_taken': context.actions_taken,
                    'damage_dealt': context.damage_dealt,
                    'damage_received': context.damage_received,
                    'items_used': context.items_used,
                    'final_state': context.state.value
                },
                'message': 'Batalha concluída' if battle_result else 'Batalha falhou'
            }
            
        except Exception as e:
            self.logger.error(f"Erro na execução de batalha: {e}")
            self.state = WaypointControllerState.IDLE
            self.current_battle_context = None
            return {
                'success': False,
                'error': str(e)
            }
    
    def execute_route(self, route_id: str = None) -> Dict[str, Any]:
        """
        Executa rota otimizada completa.
        
        Args:
            route_id: ID da rota (usa última otimizada se None)
        
        Returns:
            Resultado da execução da rota
        """
        try:
            if not self.last_optimized_route:
                return {
                    'success': False,
                    'message': 'Nenhuma rota otimizada disponível'
                }
            
            route = self.last_optimized_route
            executions = []
            total_start_time = time.time()
            
            self.logger.info(f"Executando rota com {len(route.waypoints)} waypoints")
            
            for waypoint in route.waypoints:
                # Executar batalha no waypoint
                result = self.execute_waypoint_battle(waypoint.id)
                
                if result['success']:
                    executions.append({
                        'waypoint_id': waypoint.id,
                        'waypoint_name': waypoint.name,
                        'duration': result['duration'],
                        'success': result['battle_result']
                    })
                else:
                    # Parar execução em caso de erro crítico
                    break
            
            total_duration = time.time() - total_start_time
            
            # Registrar execução da rota no analytics
            waypoint_executions = []
            for exec_data in executions:
                from waypoints.analytics.waypoint_analytics import WaypointExecution
                waypoint = self.waypoint_manager.get_waypoint(exec_data['waypoint_id'])
                if waypoint:
                    waypoint_executions.append(WaypointExecution(
                        waypoint_id=waypoint.id,
                        waypoint_name=waypoint.name,
                        waypoint_type=waypoint.waypoint_type,
                        timestamp=time.time(),
                        duration=exec_data['duration'],
                        success=exec_data['success']
                    ))
            
            if waypoint_executions:
                self.analytics.record_route_execution(route, waypoint_executions, total_duration)
            
            success_count = sum(1 for ex in executions if ex['success'])
            
            return {
                'success': True,
                'route_completed': len(executions) == len(route.waypoints),
                'waypoints_executed': len(executions),
                'success_count': success_count,
                'failure_count': len(executions) - success_count,
                'total_duration': total_duration,
                'executions': executions,
                'message': f'Rota executada: {success_count}/{len(executions)} sucessos'
            }
            
        except Exception as e:
            self.logger.error(f"Erro na execução da rota: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def cancel_current_battle(self) -> Dict[str, Any]:
        """
        Cancela batalha em andamento.
        
        Returns:
            Resultado do cancelamento
        """
        try:
            if not self.current_battle_context:
                return {
                    'success': False,
                    'message': 'Nenhuma batalha em andamento'
                }
            
            waypoint_id = self.current_battle_context.waypoint.id
            success = self.battle_logic.cancel_battle(waypoint_id)
            
            if success:
                self.current_battle_context = None
                self.state = WaypointControllerState.IDLE
                
                return {
                    'success': True,
                    'message': 'Batalha cancelada com sucesso'
                }
            else:
                return {
                    'success': False,
                    'message': 'Falha ao cancelar batalha'
                }
            
        except Exception as e:
            self.logger.error(f"Erro ao cancelar batalha: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    # === ANALYTICS E RELATÓRIOS ===
    
    def get_analytics_summary(self) -> Dict[str, Any]:
        """
        Retorna resumo de analytics.
        
        Returns:
            Dados de analytics
        """
        try:
            self.state = WaypointControllerState.ANALYZING
            
            summary = self.analytics.get_performance_summary()
            
            # Adicionar estatísticas do controller
            summary['controller_stats'] = self.get_controller_statistics()
            
            self.state = WaypointControllerState.IDLE
            
            return {
                'success': True,
                'analytics': summary
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar analytics: {e}")
            self.state = WaypointControllerState.IDLE
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_waypoint_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas gerais de waypoints."""
        try:
            stats = self.waypoint_manager.get_statistics()
            
            return {
                'success': True,
                'statistics': stats
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao obter estatísticas: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def export_data(self, format: str = 'json') -> Dict[str, Any]:
        """
        Exporta dados do sistema.
        
        Args:
            format: Formato de exportação
        
        Returns:
            Dados exportados
        """
        try:
            # Exportar waypoints
            waypoints_data = []
            for waypoint in self.waypoint_manager.waypoints.values():
                waypoints_data.append(waypoint.to_dict())
            
            # Exportar analytics
            analytics_data = self.analytics.export_analytics_data(format)
            
            export_package = {
                'export_timestamp': time.time(),
                'format': format,
                'waypoints': waypoints_data,
                'analytics': analytics_data,
                'controller_stats': self.get_controller_statistics()
            }
            
            return {
                'success': True,
                'export_data': export_package
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao exportar dados: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    # === CONFIGURAÇÕES E CONTROLE ===
    
    def get_controller_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas do controller."""
        uptime = time.time() - self.start_time
        success_rate = self.successful_operations / max(1, self.operations_count)
        
        return {
            'state': self.state.value,
            'is_active': self.is_active,
            'uptime_seconds': uptime,
            'operations_count': self.operations_count,
            'successful_operations': self.successful_operations,
            'success_rate': success_rate,
            'auto_detect_enabled': self.auto_detect_enabled,
            'auto_optimize_enabled': self.auto_optimize_enabled,
            'preferred_strategy': self.preferred_strategy.value,
            'has_cached_detection': self.last_detection_result is not None,
            'has_cached_route': self.last_optimized_route is not None,
            'battle_in_progress': self.current_battle_context is not None
        }
    
    def update_settings(self, settings: Dict[str, Any]) -> Dict[str, Any]:
        """
        Atualiza configurações do controller.
        
        Args:
            settings: Novas configurações
        
        Returns:
            Resultado da atualização
        """
        try:
            updated_settings = []
            
            if 'auto_detect_enabled' in settings:
                self.auto_detect_enabled = bool(settings['auto_detect_enabled'])
                updated_settings.append('auto_detect_enabled')
            
            if 'auto_optimize_enabled' in settings:
                self.auto_optimize_enabled = bool(settings['auto_optimize_enabled'])
                updated_settings.append('auto_optimize_enabled')
            
            if 'preferred_strategy' in settings:
                try:
                    self.preferred_strategy = OptimizationStrategy(settings['preferred_strategy'])
                    updated_settings.append('preferred_strategy')
                except ValueError:
                    pass  # Ignorar valor inválido
            
            return {
                'success': True,
                'updated_settings': updated_settings,
                'message': f'{len(updated_settings)} configurações atualizadas'
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao atualizar configurações: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def clear_cache(self) -> Dict[str, Any]:
        """Limpa caches do controller."""
        try:
            self.last_detection_result = None
            self.last_optimized_route = None
            
            # Limpar caches dos componentes
            self.route_optimizer.clear_cache()
            self.detector.clear_history()
            
            return {
                'success': True,
                'message': 'Caches limpos com sucesso'
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao limpar cache: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_status(self) -> Dict[str, Any]:
        """Retorna status atual completo do controller."""
        try:
            return {
                'success': True,
                'status': {
                    'controller': self.get_controller_statistics(),
                    'waypoints': self.waypoint_manager.get_statistics(),
                    'analytics': self.analytics.get_dashboard_data(),
                    'optimization': self.route_optimizer.get_optimization_statistics(),
                    'detection': self.detector.get_detection_statistics(),
                    'battle_logic': self.battle_logic.get_statistics()
                }
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao obter status: {e}")
            return {
                'success': False,
                'error': str(e)
            }