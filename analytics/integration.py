"""
Integração do sistema de analytics com módulos existentes.
"""

import logging
from typing import Callable
from functools import wraps

from .analytics_manager import analytics_manager

logger = logging.getLogger(__name__)


def track_path_execution(path_name: str):
    """
    Decorator para rastrear execução de caminhos.
    
    Uso:
        @track_path_execution("hause.json")
        def play_path():
            # código de execução
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                # Tentar obter total de ações do caminho
                total_actions = kwargs.get('total_actions', 0)
                
                with analytics_manager.track_path_execution(path_name, total_actions) as tracker:
                    # Passar o tracker como parâmetro se a função aceitar
                    import inspect
                    sig = inspect.signature(func)
                    if 'analytics_tracker' in sig.parameters:
                        kwargs['analytics_tracker'] = tracker
                    
                    return func(*args, **kwargs)
                    
            except Exception as e:
                # Registrar erro mas não interromper execução
                analytics_manager.record_error(str(e), path_name)
                raise
        
        return wrapper
    return decorator


def with_analytics_session(func: Callable) -> Callable:
    """
    Decorator para criar sessão de analytics.
    
    Uso:
        @with_analytics_session
        def main():
            # código principal
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        session_id = analytics_manager.start_session()
        logger.info(f"Sessão de analytics iniciada: {session_id}")
        
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            analytics_manager.end_session()
            logger.info("Sessão de analytics finalizada")
    
    return wrapper


class PathPlayerAnalyticsHook:
    """Hook para integrar analytics no PathPlayer."""
    
    def __init__(self, path_name: str, total_actions: int):
        self.path_name = path_name
        self.total_actions = total_actions
        self.tracker = None
        self.context_manager = None
        self.actions_executed = 0
        self.start_pos = None
        self.total_distance = 0.0
    
    def on_start(self):
        """Chamado no início da execução."""
        # Guardar o context manager para usar depois
        self.context_manager = analytics_manager.track_path_execution(
            self.path_name, 
            self.total_actions
        )
        self.tracker = self.context_manager.__enter__()
    
    def on_action_executed(self, action_type: str, success: bool = True):
        """Chamado após cada ação executada."""
        if self.tracker:
            self.actions_executed += 1
            self.tracker.update(actions_executed=self.actions_executed)
    
    def on_move(self, from_pos: tuple, to_pos: tuple):
        """Chamado após movimento."""
        if self.tracker and from_pos and to_pos:
            # Calcular distância Manhattan
            distance = abs(to_pos[0] - from_pos[0]) + abs(to_pos[1] - from_pos[1])
            self.total_distance += distance
            self.tracker.update(distance=self.total_distance)
    
    def on_obstacle_detected(self):
        """Chamado quando obstáculo é detectado."""
        if self.tracker:
            self.tracker.add_obstacle()
    
    def on_cache_hit(self):
        """Chamado em cache hit."""
        if self.tracker:
            self.tracker.add_cache_hit()
    
    def on_cache_miss(self):
        """Chamado em cache miss."""
        if self.tracker:
            self.tracker.add_cache_miss()
    
    def on_error(self, error: Exception):
        """Chamado em caso de erro."""
        analytics_manager.record_error(str(error), self.path_name)
    
    def on_complete(self, success: bool = True):
        """Chamado no fim da execução."""
        if self.tracker and self.context_manager:
            try:
                self.tracker.update(
                    actions_executed=self.actions_executed,
                    distance=self.total_distance
                )
                
                # Forçar sucesso/falha
                if hasattr(self.tracker, 'metric'):
                    self.tracker.metric.success = success
                    
            finally:
                # Sair do context manager corretamente
                self.context_manager.__exit__(None, None, None)


def create_analytics_dashboard():
    """Cria visualização do dashboard de analytics."""
    from datetime import datetime
    
    data = analytics_manager.get_dashboard_data()
    
    # Cabeçalho
    print("\n" + "="*60)
    print(" "*20 + "📊 ANALYTICS DASHBOARD")
    print("="*60)
    print(f"Atualizado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    # Métricas Globais
    print("\n📈 MÉTRICAS GLOBAIS:")
    print(f"  • Sessões totais: {data['global']['total_sessions']}")
    print(f"  • Caminhos executados: {data['global']['total_paths']}")
    print(f"  • Tempo total: {data['global']['total_time']}")
    print(f"  • Taxa de sucesso: {data['global']['success_rate']}")
    print(f"  • Distância total: {data['global']['total_distance']}")
    
    # Top Caminhos
    if data['top_paths']:
        print("\n🏆 TOP 5 CAMINHOS MAIS USADOS:")
        for i, path in enumerate(data['top_paths'], 1):
            print(f"  {i}. {path['name']}")
            print(f"     Execuções: {path['executions']} | "
                  f"Sucesso: {path['success_rate']} | "
                  f"Duração média: {path['avg_duration']}")
    
    # Sessões Recentes
    if data['recent_sessions']:
        print("\n🕐 SESSÕES RECENTES:")
        for session in data['recent_sessions'][:3]:
            start_time = session['start'].split('T')[1].split('.')[0] if 'T' in session['start'] else ''
            print(f"  • {start_time} - Duração: {session['duration']} | "
                  f"Caminhos: {session['paths']} | "
                  f"Erros: {session['errors']}")
    
    print("\n" + "="*60)


def export_analytics_menu():
    """Menu para exportação de analytics."""
    print("\n📊 EXPORTAR ANALYTICS")
    print("1. Exportar para CSV")
    print("2. Exportar para JSON")
    print("0. Voltar")
    
    try:
        choice = input("\nEscolha o formato: ").strip()
        
        if choice == '1':
            filename = analytics_manager.export_analytics('csv')
            print(f"\n✅ Exportado para: {filename}")
        elif choice == '2':
            filename = analytics_manager.export_analytics('json')
            print(f"\n✅ Exportado para: {filename}")
        elif choice == '0':
            return
        else:
            print("\n❌ Opção inválida!")
    
    except Exception as e:
        print(f"\n❌ Erro ao exportar: {e}")