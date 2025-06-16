"""
Robust Exception Handling System
===============================

Sistema robusto de tratamento de exceções com cleanup automático,
logging detalhado e recovery mechanisms.
"""

import sys
import traceback
import threading
import time
import atexit
from typing import Any, Callable, Dict, List, Optional, Type, Union
from contextlib import contextmanager
from dataclasses import dataclass
from utils.unified_logging import get_logger


@dataclass
class ExceptionInfo:
    """Informações detalhadas sobre uma exceção."""
    exception_type: str
    message: str
    timestamp: float
    thread_id: int
    stack_trace: str
    context: Dict[str, Any]
    recovery_attempted: bool = False
    recovery_successful: bool = False


class RobustExceptionHandler:
    """
    Sistema robusto de tratamento de exceções com funcionalidades:
    - Logging detalhado de exceções
    - Cleanup automático de recursos
    - Tentativas de recovery
    - Estatísticas de erro
    - Thread safety
    """
    
    def __init__(self):
        self.logger = get_logger('RobustExceptions')
        self._exception_history: List[ExceptionInfo] = []
        self._cleanup_handlers: Dict[str, Callable] = {}
        self._recovery_handlers: Dict[Type[Exception], Callable] = {}
        self._lock = threading.RLock()
        self.max_history_size = 1000
        
        # Registrar cleanup no shutdown
        atexit.register(self._emergency_cleanup)
    
    def register_cleanup_handler(self, name: str, handler: Callable[[], None]) -> None:
        """
        Registra handler de cleanup para ser executado em caso de erro.
        
        Args:
            name: Nome único do handler
            handler: Função de cleanup sem parâmetros
        """
        with self._lock:
            self._cleanup_handlers[name] = handler
            self.logger.debug(f"Registered cleanup handler: {name}")
    
    def unregister_cleanup_handler(self, name: str) -> None:
        """Remove handler de cleanup."""
        with self._lock:
            if name in self._cleanup_handlers:
                del self._cleanup_handlers[name]
                self.logger.debug(f"Unregistered cleanup handler: {name}")
    
    def register_recovery_handler(self, exception_type: Type[Exception], 
                                 handler: Callable[[Exception], bool]) -> None:
        """
        Registra handler de recovery para tipo específico de exceção.
        
        Args:
            exception_type: Tipo de exceção
            handler: Função que tenta recovery, retorna True se bem-sucedida
        """
        with self._lock:
            self._recovery_handlers[exception_type] = handler
            self.logger.debug(f"Registered recovery handler for: {exception_type.__name__}")
    
    @contextmanager
    def robust_operation(self, operation_name: str, cleanup_on_error: bool = True,
                        attempt_recovery: bool = True, context: Optional[Dict[str, Any]] = None):
        """
        Context manager para operações robustas com cleanup automático.
        
        Args:
            operation_name: Nome da operação para logging
            cleanup_on_error: Se deve executar cleanup em caso de erro
            attempt_recovery: Se deve tentar recovery
            context: Contexto adicional para logging
        """
        self.logger.debug(f"Starting robust operation: {operation_name}")
        operation_context = context or {}
        operation_context['operation'] = operation_name
        
        try:
            yield
            self.logger.debug(f"Completed robust operation: {operation_name}")
            
        except Exception as e:
            # Registrar exceção
            exception_info = self._create_exception_info(e, operation_context)
            
            # Tentar recovery se habilitado
            if attempt_recovery:
                recovery_successful = self._attempt_recovery(e, exception_info)
                exception_info.recovery_attempted = True
                exception_info.recovery_successful = recovery_successful
                
                if recovery_successful:
                    self.logger.info(f"Recovery successful for {operation_name}")
                    with self._lock:
                        self._exception_history.append(exception_info)
                    return
            
            # Executar cleanup se necessário
            if cleanup_on_error:
                self._execute_cleanup(operation_name)
            
            # Registrar no histórico
            with self._lock:
                self._exception_history.append(exception_info)
                self._trim_history()
            
            # Log detalhado
            self._log_exception(exception_info)
            
            # Re-raise a exceção
            raise
    
    def handle_exception(self, e: Exception, context: Optional[Dict[str, Any]] = None,
                        execute_cleanup: bool = False) -> ExceptionInfo:
        """
        Manipula exceção com logging e cleanup opcional.
        
        Args:
            e: Exceção a ser manipulada
            context: Contexto adicional
            execute_cleanup: Se deve executar cleanup
            
        Returns:
            ExceptionInfo com detalhes da exceção
        """
        exception_info = self._create_exception_info(e, context or {})
        
        # Tentar recovery
        recovery_successful = self._attempt_recovery(e, exception_info)
        exception_info.recovery_attempted = True
        exception_info.recovery_successful = recovery_successful
        
        # Executar cleanup se solicitado
        if execute_cleanup:
            self._execute_cleanup("manual_cleanup")
        
        # Registrar no histórico
        with self._lock:
            self._exception_history.append(exception_info)
            self._trim_history()
        
        # Log detalhado
        self._log_exception(exception_info)
        
        return exception_info
    
    def _create_exception_info(self, e: Exception, context: Dict[str, Any]) -> ExceptionInfo:
        """Cria objeto ExceptionInfo com detalhes da exceção."""
        return ExceptionInfo(
            exception_type=type(e).__name__,
            message=str(e),
            timestamp=time.time(),
            thread_id=threading.get_ident(),
            stack_trace=traceback.format_exc(),
            context=context.copy()
        )
    
    def _attempt_recovery(self, e: Exception, exception_info: ExceptionInfo) -> bool:
        """
        Tenta recovery usando handlers registrados.
        
        Args:
            e: Exceção original
            exception_info: Informações da exceção
            
        Returns:
            True se recovery foi bem-sucedida
        """
        exception_type = type(e)
        
        # Procurar handler exato
        if exception_type in self._recovery_handlers:
            try:
                success = self._recovery_handlers[exception_type](e)
                if success:
                    self.logger.info(f"Recovery successful using handler for {exception_type.__name__}")
                    return True
            except Exception as recovery_error:
                self.logger.error(f"Recovery handler failed: {recovery_error}")
        
        # Procurar handlers para superclasses
        for registered_type, handler in self._recovery_handlers.items():
            if issubclass(exception_type, registered_type) and registered_type != exception_type:
                try:
                    success = handler(e)
                    if success:
                        self.logger.info(f"Recovery successful using handler for {registered_type.__name__}")
                        return True
                except Exception as recovery_error:
                    self.logger.error(f"Recovery handler failed: {recovery_error}")
        
        return False
    
    def _execute_cleanup(self, operation_name: str) -> None:
        """Executa todos os handlers de cleanup registrados."""
        cleanup_errors = []
        
        with self._lock:
            handlers = self._cleanup_handlers.copy()
        
        for name, handler in handlers.items():
            try:
                handler()
                self.logger.debug(f"Cleanup handler executed successfully: {name}")
            except Exception as cleanup_error:
                cleanup_errors.append((name, cleanup_error))
                self.logger.error(f"Cleanup handler failed {name}: {cleanup_error}")
        
        if cleanup_errors:
            self.logger.warning(f"Some cleanup handlers failed for operation {operation_name}: {len(cleanup_errors)} errors")
        else:
            self.logger.debug(f"All cleanup handlers executed successfully for {operation_name}")
    
    def _emergency_cleanup(self) -> None:
        """Cleanup de emergência executado no shutdown."""
        self.logger.info("Executing emergency cleanup...")
        self._execute_cleanup("emergency_shutdown")
    
    def _log_exception(self, exception_info: ExceptionInfo) -> None:
        """Log detalhado da exceção."""
        log_message = (
            f"Exception handled: {exception_info.exception_type}\n"
            f"Message: {exception_info.message}\n"
            f"Thread: {exception_info.thread_id}\n"
            f"Context: {exception_info.context}\n"
            f"Recovery attempted: {exception_info.recovery_attempted}\n"
            f"Recovery successful: {exception_info.recovery_successful}\n"
            f"Stack trace:\n{exception_info.stack_trace}"
        )
        
        if exception_info.recovery_successful:
            self.logger.warning(log_message)
        else:
            self.logger.error(log_message)
    
    def _trim_history(self) -> None:
        """Remove entradas antigas do histórico se necessário."""
        if len(self._exception_history) > self.max_history_size:
            self._exception_history = self._exception_history[-self.max_history_size:]
    
    def get_exception_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas de exceções."""
        with self._lock:
            if not self._exception_history:
                return {"total_exceptions": 0}
            
            # Contar por tipo
            type_counts = {}
            recent_count = 0
            recovery_count = 0
            hour_ago = time.time() - 3600
            
            for exc_info in self._exception_history:
                exc_type = exc_info.exception_type
                type_counts[exc_type] = type_counts.get(exc_type, 0) + 1
                
                if exc_info.timestamp > hour_ago:
                    recent_count += 1
                
                if exc_info.recovery_successful:
                    recovery_count += 1
            
            return {
                "total_exceptions": len(self._exception_history),
                "recent_exceptions_1h": recent_count,
                "successful_recoveries": recovery_count,
                "recovery_rate": recovery_count / len(self._exception_history) * 100,
                "exceptions_by_type": type_counts,
                "registered_cleanup_handlers": len(self._cleanup_handlers),
                "registered_recovery_handlers": len(self._recovery_handlers)
            }
    
    def get_recent_exceptions(self, count: int = 10) -> List[ExceptionInfo]:
        """Retorna exceções recentes."""
        with self._lock:
            return self._exception_history[-count:] if self._exception_history else []


# Instância global do handler
_exception_handler = RobustExceptionHandler()


# Funções de conveniência
def register_cleanup_handler(name: str, handler: Callable[[], None]) -> None:
    """Registra handler de cleanup."""
    _exception_handler.register_cleanup_handler(name, handler)


def unregister_cleanup_handler(name: str) -> None:
    """Remove handler de cleanup."""
    _exception_handler.unregister_cleanup_handler(name)


def register_recovery_handler(exception_type: Type[Exception], 
                             handler: Callable[[Exception], bool]) -> None:
    """Registra handler de recovery."""
    _exception_handler.register_recovery_handler(exception_type, handler)


def robust_operation(operation_name: str, cleanup_on_error: bool = True,
                    attempt_recovery: bool = True, context: Optional[Dict[str, Any]] = None):
    """Context manager para operações robustas."""
    return _exception_handler.robust_operation(
        operation_name, cleanup_on_error, attempt_recovery, context
    )


def handle_exception(e: Exception, context: Optional[Dict[str, Any]] = None,
                    execute_cleanup: bool = False) -> ExceptionInfo:
    """Manipula exceção com logging e cleanup opcional."""
    return _exception_handler.handle_exception(e, context, execute_cleanup)


def get_exception_statistics() -> Dict[str, Any]:
    """Retorna estatísticas de exceções."""
    return _exception_handler.get_exception_statistics()


def get_recent_exceptions(count: int = 10) -> List[ExceptionInfo]:
    """Retorna exceções recentes."""
    return _exception_handler.get_recent_exceptions(count)


# Decorador para métodos robustos
def robust_method(operation_name: Optional[str] = None, cleanup_on_error: bool = True,
                 attempt_recovery: bool = True):
    """
    Decorador para tornar métodos robustos.
    
    Args:
        operation_name: Nome da operação (usa nome da função se None)
        cleanup_on_error: Se deve executar cleanup em caso de erro
        attempt_recovery: Se deve tentar recovery
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            op_name = operation_name or f"{func.__module__}.{func.__name__}"
            context = {
                "function": func.__name__,
                "module": func.__module__,
                "args_count": len(args),
                "kwargs_keys": list(kwargs.keys())
            }
            
            with robust_operation(op_name, cleanup_on_error, attempt_recovery, context):
                return func(*args, **kwargs)
        
        return wrapper
    return decorator