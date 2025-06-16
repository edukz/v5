#!/usr/bin/env python3
"""
Mixin e utilitários para tratamento padronizado de erros e logging.

Este módulo fornece classes e funções para garantir tratamento consistente
de erros em todo o projeto, com logging estruturado e contexto adequado.

Exemplo de uso:
    from utils.error_handler import StandardErrorHandler
    from utils.unified_logging import get_module_logger
    
    class MinhaClasse(StandardErrorHandler):
        def __init__(self):
            self.logger = get_module_logger(__name__, self.__class__.__name__)
        
        def operacao_complexa(self):
            try:
                # ... lógica da operação ...
                pass
            except Exception as e:
                self.handle_error("operacao_complexa", e, {"param": "valor"})
"""

import logging
import traceback
from typing import Dict, Any, Optional, Callable, Union
from functools import wraps
from contextlib import contextmanager
import time


class StandardErrorHandler:
    """
    Mixin para tratamento padronizado de erros com logging estruturado.
    
    Esta classe deve ser herdada por outras classes que precisam de
    tratamento consistente de erros com contexto e logging adequado.
    """
    
    def handle_error(self, 
                    operation: str, 
                    error: Exception, 
                    context: Optional[Dict[str, Any]] = None,
                    reraise: bool = False) -> None:
        """
        Tratamento padrão de erro com contexto detalhado.
        
        Args:
            operation: Nome da operação que falhou
            error: Exceção capturada
            context: Contexto adicional para debugging
            reraise: Se deve re-lançar a exceção após o log
        """
        if not hasattr(self, 'logger'):
            # Fallback se a classe não tiver logger
            logger = logging.getLogger(self.__class__.__name__)
        else:
            logger = self.logger
        
        # Log do erro com contexto
        logger.error(
            "Operação '%s' falhou: %s", 
            operation, 
            str(error),
            extra={
                "operation": operation,
                "error_type": type(error).__name__,
                "context": context or {},
                "class": self.__class__.__name__
            }
        )
        
        # Log detalhado em debug
        if logger.isEnabledFor(logging.DEBUG):
            logger.debug(
                "Traceback completo para operação '%s':\n%s",
                operation,
                traceback.format_exc()
            )
        
        if reraise:
            raise
    
    def handle_warning(self, 
                      operation: str, 
                      message: str, 
                      context: Optional[Dict[str, Any]] = None) -> None:
        """
        Tratamento padrão de warning com contexto.
        
        Args:
            operation: Nome da operação
            message: Mensagem de warning
            context: Contexto adicional
        """
        if not hasattr(self, 'logger'):
            logger = logging.getLogger(self.__class__.__name__)
        else:
            logger = self.logger
        
        logger.warning(
            "Operação '%s' warning: %s",
            operation,
            message,
            extra={
                "operation": operation,
                "context": context or {},
                "class": self.__class__.__name__
            }
        )
    
    def handle_success(self, 
                      operation: str, 
                      message: Optional[str] = None,
                      context: Optional[Dict[str, Any]] = None,
                      level: int = logging.INFO) -> None:
        """
        Log de operação bem-sucedida com contexto.
        
        Args:
            operation: Nome da operação
            message: Mensagem opcional de sucesso
            context: Contexto adicional
            level: Nível de log (padrão INFO)
        """
        if not hasattr(self, 'logger'):
            logger = logging.getLogger(self.__class__.__name__)
        else:
            logger = self.logger
        
        success_message = message or f"Operação '{operation}' concluída com sucesso"
        
        logger.log(
            level,
            success_message,
            extra={
                "operation": operation,
                "context": context or {},
                "class": self.__class__.__name__,
                "status": "success"
            }
        )


def log_errors(operation_name: Optional[str] = None, 
               reraise: bool = True,
               log_success: bool = False):
    """
    Decorator para logging automático de erros em funções/métodos.
    
    Args:
        operation_name: Nome da operação (usa nome da função se None)
        reraise: Se deve re-lançar exceções após log
        log_success: Se deve logar sucesso da operação
    
    Exemplo:
        @log_errors("detectar_batalha", reraise=False)
        def detect_battle(self):
            # ... código que pode falhar ...
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Determinar nome da operação
            op_name = operation_name or func.__name__
            
            # Tentar obter logger do objeto (se for método)
            logger = None
            if args and hasattr(args[0], 'logger'):
                logger = args[0].logger
            else:
                logger = logging.getLogger(func.__module__)
            
            try:
                result = func(*args, **kwargs)
                
                if log_success:
                    logger.info(
                        "Operação '%s' concluída com sucesso",
                        op_name,
                        extra={
                            "operation": op_name,
                            "function": func.__name__,
                            "func_module": func.__module__  # Renomeado para evitar conflito
                        }
                    )
                
                return result
                
            except Exception as e:
                logger.error(
                    "Operação '%s' falhou: %s",
                    op_name,
                    str(e),
                    extra={
                        "operation": op_name,
                        "error_type": type(e).__name__,
                        "function": func.__name__,
                        "func_module": func.__module__,
                        "call_args": str(args[1:]) if len(args) > 1 else "",  # Renomeado
                        "call_kwargs": str(kwargs) if kwargs else ""  # Renomeado
                    }
                )
                
                if logger.isEnabledFor(logging.DEBUG):
                    logger.debug(
                        "Traceback para '%s':\n%s",
                        op_name,
                        traceback.format_exc()
                    )
                
                if reraise:
                    raise
                
                return None
        
        return wrapper
    return decorator


@contextmanager
def log_operation(operation_name: str, 
                 logger: logging.Logger,
                 level: int = logging.INFO,
                 log_duration: bool = True):
    """
    Context manager para logging de operações com timing.
    
    Args:
        operation_name: Nome da operação
        logger: Logger a ser usado
        level: Nível de log
        log_duration: Se deve logar duração da operação
    
    Exemplo:
        with log_operation("processar_imagem", self.logger):
            # ... processamento da imagem ...
            pass
    """
    start_time = time.time()
    
    logger.log(level, "Iniciando operação '%s'", operation_name)
    
    try:
        yield
        
        duration = time.time() - start_time
        
        if log_duration:
            logger.log(
                level,
                "Operação '%s' concluída em %.2fs",
                operation_name,
                duration,
                extra={
                    "operation": operation_name,
                    "duration": duration,
                    "status": "success"
                }
            )
        else:
            logger.log(level, "Operação '%s' concluída", operation_name)
    
    except Exception as e:
        duration = time.time() - start_time
        
        logger.error(
            "Operação '%s' falhou após %.2fs: %s",
            operation_name,
            duration,
            str(e),
            extra={
                "operation": operation_name,
                "duration": duration,
                "error_type": type(e).__name__,
                "status": "error"
            }
        )
        
        if logger.isEnabledFor(logging.DEBUG):
            logger.debug(
                "Traceback para '%s':\n%s",
                operation_name,
                traceback.format_exc()
            )
        
        raise


class ErrorCounter:
    """
    Contador de erros para monitoramento de saúde do sistema.
    """
    
    def __init__(self, logger: logging.Logger):
        self.logger = logger
        self.error_counts: Dict[str, int] = {}
        self.warning_counts: Dict[str, int] = {}
    
    def increment_error(self, operation: str, error_type: str = "general"):
        """Incrementa contador de erro para operação."""
        key = f"{operation}.{error_type}"
        self.error_counts[key] = self.error_counts.get(key, 0) + 1
        
        # Log se erro está se repetindo muito
        if self.error_counts[key] % 10 == 0:
            self.logger.warning(
                "Operação '%s' falhou %d vezes (tipo: %s)",
                operation,
                self.error_counts[key],
                error_type
            )
    
    def increment_warning(self, operation: str):
        """Incrementa contador de warning para operação."""
        self.warning_counts[operation] = self.warning_counts.get(operation, 0) + 1
    
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de erros."""
        return {
            "errors": dict(self.error_counts),
            "warnings": dict(self.warning_counts),
            "total_errors": sum(self.error_counts.values()),
            "total_warnings": sum(self.warning_counts.values())
        }
    
    def reset(self):
        """Reseta contadores."""
        self.error_counts.clear()
        self.warning_counts.clear()


def create_error_handler(logger: logging.Logger) -> StandardErrorHandler:
    """
    Factory para criar instâncias de ErrorHandler com logger específico.
    
    Args:
        logger: Logger a ser usado
    
    Returns:
        Instância configurada de StandardErrorHandler
    """
    class ConfiguredErrorHandler(StandardErrorHandler):
        def __init__(self):
            self.logger = logger
    
    return ConfiguredErrorHandler()