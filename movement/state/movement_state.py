"""
Movement State Management
========================

Gerenciamento de estado para o sistema de movimento.
"""

import json
import time
import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from pathlib import Path
from utils.logging_factory import get_module_logger


@dataclass
class MovementState:
    """Estado atual do sistema de movimento."""
    current_position: Dict[str, int]
    target_position: Optional[Dict[str, int]]
    is_moving: bool
    strategy_name: str
    last_update_time: float
    movement_speed: float
    error_count: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MovementState':
        """Cria instância a partir de dicionário."""
        return cls(**data)


@dataclass
class StrategyState:
    """Estado específico de uma estratégia."""
    strategy_name: str
    config: Dict[str, Any]
    performance_metrics: Dict[str, float]
    last_used_time: float
    success_count: int
    failure_count: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'StrategyState':
        """Cria instância a partir de dicionário."""
        return cls(**data)


class MovementStateManager:
    """Gerenciador de estado do sistema de movimento."""
    
    def __init__(self, state_file: str = "movement_state.json"):
        """
        Inicializa o gerenciador de estado.
        
        Args:
            state_file: Arquivo para persistir o estado
        """
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.state_file = Path(state_file)
        
        # Estado atual
        self.current_state: Optional[MovementState] = None
        self.strategy_states: Dict[str, StrategyState] = {}
        
        # Configurações
        self.auto_save = True
        self.save_interval = 30.0  # Segundos
        self.last_save_time = 0.0
        
        # Carregar estado se existir
        self.load_state()
    
    def update_position(self, position: Dict[str, int]) -> None:
        """
        Atualiza posição atual.
        
        Args:
            position: Nova posição
        """
        if self.current_state:
            self.current_state.current_position = position
            self.current_state.last_update_time = time.time()
        else:
            self.current_state = MovementState(
                current_position=position,
                target_position=None,
                is_moving=False,
                strategy_name="unknown",
                last_update_time=time.time(),
                movement_speed=0.0,
                error_count=0
            )
        
        self._auto_save()
    
    def set_target(self, target: Dict[str, int]) -> None:
        """
        Define novo alvo.
        
        Args:
            target: Posição alvo
        """
        if self.current_state:
            self.current_state.target_position = target
            self.current_state.is_moving = True
            self.current_state.last_update_time = time.time()
        
        self._auto_save()
    
    def set_strategy(self, strategy_name: str) -> None:
        """
        Define estratégia atual.
        
        Args:
            strategy_name: Nome da estratégia
        """
        if self.current_state:
            self.current_state.strategy_name = strategy_name
            self.current_state.last_update_time = time.time()
        
        # Atualizar estatísticas da estratégia
        if strategy_name in self.strategy_states:
            self.strategy_states[strategy_name].last_used_time = time.time()
        else:
            self.strategy_states[strategy_name] = StrategyState(
                strategy_name=strategy_name,
                config={},
                performance_metrics={},
                last_used_time=time.time(),
                success_count=0,
                failure_count=0
            )
        
        self._auto_save()
    
    def movement_completed(self, success: bool) -> None:
        """
        Registra conclusão de movimento.
        
        Args:
            success: Se o movimento foi bem-sucedido
        """
        if self.current_state:
            self.current_state.is_moving = False
            self.current_state.target_position = None
            self.current_state.last_update_time = time.time()
            
            if not success:
                self.current_state.error_count += 1
        
        # Atualizar estatísticas da estratégia
        strategy_name = self.current_state.strategy_name if self.current_state else "unknown"
        if strategy_name in self.strategy_states:
            if success:
                self.strategy_states[strategy_name].success_count += 1
            else:
                self.strategy_states[strategy_name].failure_count += 1
        
        self._auto_save()
    
    def update_strategy_config(self, strategy_name: str, config: Dict[str, Any]) -> None:
        """
        Atualiza configuração de estratégia.
        
        Args:
            strategy_name: Nome da estratégia
            config: Nova configuração
        """
        if strategy_name not in self.strategy_states:
            self.strategy_states[strategy_name] = StrategyState(
                strategy_name=strategy_name,
                config=config,
                performance_metrics={},
                last_used_time=time.time(),
                success_count=0,
                failure_count=0
            )
        else:
            self.strategy_states[strategy_name].config.update(config)
        
        self._auto_save()
    
    def update_strategy_metrics(self, strategy_name: str, metrics: Dict[str, float]) -> None:
        """
        Atualiza métricas de performance de estratégia.
        
        Args:
            strategy_name: Nome da estratégia
            metrics: Métricas de performance
        """
        if strategy_name in self.strategy_states:
            self.strategy_states[strategy_name].performance_metrics.update(metrics)
            self._auto_save()
    
    def get_current_state(self) -> Optional[MovementState]:
        """
        Obtém estado atual.
        
        Returns:
            Estado atual ou None
        """
        return self.current_state
    
    def get_strategy_state(self, strategy_name: str) -> Optional[StrategyState]:
        """
        Obtém estado de estratégia específica.
        
        Args:
            strategy_name: Nome da estratégia
            
        Returns:
            Estado da estratégia ou None
        """
        return self.strategy_states.get(strategy_name)
    
    def get_all_strategy_states(self) -> Dict[str, StrategyState]:
        """
        Obtém todos os estados de estratégias.
        
        Returns:
            Dicionário com todos os estados
        """
        return self.strategy_states.copy()
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """
        Obtém resumo de performance.
        
        Returns:
            Resumo com estatísticas
        """
        summary = {
            'total_strategies': len(self.strategy_states),
            'strategies': {}
        }
        
        for strategy_name, state in self.strategy_states.items():
            total_attempts = state.success_count + state.failure_count
            success_rate = state.success_count / total_attempts if total_attempts > 0 else 0.0
            
            summary['strategies'][strategy_name] = {
                'success_count': state.success_count,
                'failure_count': state.failure_count,
                'success_rate': success_rate,
                'last_used': state.last_used_time,
                'performance_metrics': state.performance_metrics
            }
        
        return summary
    
    def save_state(self) -> bool:
        """
        Salva estado atual em arquivo.
        
        Returns:
            True se salvou com sucesso
        """
        try:
            state_data = {
                'current_state': self.current_state.to_dict() if self.current_state else None,
                'strategy_states': {
                    name: state.to_dict() 
                    for name, state in self.strategy_states.items()
                },
                'save_time': time.time()
            }
            
            # Criar diretório se não existir
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Salvar arquivo
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(state_data, f, indent=2, ensure_ascii=False)
            
            self.last_save_time = time.time()
            self.logger.debug(f"Estado salvo em {self.state_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar estado: {e}")
            return False
    
    def load_state(self) -> bool:
        """
        Carrega estado de arquivo.
        
        Returns:
            True se carregou com sucesso
        """
        try:
            if not self.state_file.exists():
                self.logger.debug("Arquivo de estado não existe, inicializando novo")
                return True
            
            with open(self.state_file, 'r', encoding='utf-8') as f:
                state_data = json.load(f)
            
            # Carregar estado atual
            if state_data.get('current_state'):
                self.current_state = MovementState.from_dict(state_data['current_state'])
            
            # Carregar estados de estratégias
            for name, state_dict in state_data.get('strategy_states', {}).items():
                self.strategy_states[name] = StrategyState.from_dict(state_dict)
            
            self.logger.info(f"Estado carregado de {self.state_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar estado: {e}")
            return False
    
    def clear_state(self) -> None:
        """Limpa todo o estado."""
        self.current_state = None
        self.strategy_states.clear()
        
        if self.state_file.exists():
            try:
                self.state_file.unlink()
                self.logger.info("Estado limpo")
            except Exception as e:
                self.logger.error(f"Erro ao limpar arquivo de estado: {e}")
    
    def _auto_save(self) -> None:
        """Salva automaticamente se configurado."""
        if (self.auto_save and 
            time.time() - self.last_save_time > self.save_interval):
            self.save_state()
    
    def enable_auto_save(self, enabled: bool = True, interval: float = 30.0) -> None:
        """
        Configura salvamento automático.
        
        Args:
            enabled: Se deve salvar automaticamente
            interval: Intervalo entre salvamentos em segundos
        """
        self.auto_save = enabled
        self.save_interval = interval
        self.logger.debug(f"Auto-save: {enabled}, intervalo: {interval}s")