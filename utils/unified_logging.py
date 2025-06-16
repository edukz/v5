#!/usr/bin/env python3
"""
Sistema de Logging Unificado - PokeTibia Bot v4.0

Consolida todos os sistemas de logging em uma interface única e consistente.
Substitui: logging_utils.py (deprecated), ui_logger.py, log_manager.py

Uso:
    from utils.unified_logging import get_logger, get_ui_logger
    
    # Logger padrão para módulos
    logger = get_logger(__name__)
    
    # Logger amigável para UI
    ui_logger = get_ui_logger("ConfigMenu")
"""

import logging
import json
import os
import sys
from typing import Optional, Dict, Any, Union
from pathlib import Path
import threading
from logging.handlers import RotatingFileHandler
from datetime import datetime


class UnifiedLogger:
    """Gerenciador unificado de logging para todo o projeto."""
    
    _instance = None
    _lock = threading.Lock()
    _configured = False
    
    def __new__(cls):
        """Singleton pattern para garantir uma única instância."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Inicializa o sistema de logging unificado."""
        if not self._configured:
            self._setup_logging()
            self._configured = True
    
    def _setup_logging(self):
        """Configura o sistema de logging baseado na configuração."""
        try:
            # Carregar configuração
            config_path = Path("logs/config/log_config.json")
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            else:
                self.config = self._get_default_config()
            
            # Criar diretórios necessários
            self._ensure_log_directories()
            
            # Configurar logger raiz
            self._configure_root_logger()
            
        except Exception as e:
            # Fallback para configuração básica
            self._setup_basic_logging()
            print(f"⚠️ Usando configuração básica de logging: {e}")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Retorna configuração padrão de logging."""
        return {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "standard": {
                    "format": "%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s",
                    "datefmt": "%H:%M:%S"
                },
                "detailed": {
                    "format": "%(asctime)s.%(msecs)03d | %(levelname)-8s | %(name)-25s | %(funcName)-15s | %(message)s",
                    "datefmt": "%Y-%m-%d %H:%M:%S"
                },
                "ui": {
                    "format": "%(message)s"
                }
            },
            "handlers": {
                "console": {
                    "level": "INFO",
                    "formatter": "standard"
                },
                "file": {
                    "level": "DEBUG",
                    "formatter": "detailed",
                    "max_bytes": 10485760,  # 10MB
                    "backup_count": 5
                }
            },
            "loggers": {
                "root": {
                    "level": "INFO",
                    "handlers": ["console", "file"]
                },
                "ui": {
                    "level": "INFO",
                    "handlers": ["console"]
                }
            }
        }
    
    def _ensure_log_directories(self):
        """Garante que os diretórios de log existem."""
        directories = [
            "logs/application/main",
            "logs/application/analytics", 
            "logs/application/battle",
            "logs/waypoint_debug"
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def _configure_root_logger(self):
        """Configura o logger raiz com handlers apropriados."""
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        
        # Limpar handlers existentes
        root_logger.handlers.clear()
        
        # Handler para console
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            self.config["formatters"]["standard"]["format"],
            self.config["formatters"]["standard"]["datefmt"]
        )
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
        
        # Handler para arquivo
        file_handler = RotatingFileHandler(
            "logs/application/main/poketibia_bot.log",
            maxBytes=self.config["handlers"]["file"]["max_bytes"],
            backupCount=self.config["handlers"]["file"]["backup_count"],
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            self.config["formatters"]["detailed"]["format"],
            self.config["formatters"]["detailed"]["datefmt"]
        )
        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)
    
    def _setup_basic_logging(self):
        """Configuração básica de fallback."""
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s",
            datefmt="%H:%M:%S"
        )
        self.config = self._get_default_config()
    
    def get_logger(self, name: str, level: Optional[Union[str, int]] = None) -> logging.Logger:
        """
        Retorna um logger configurado para o módulo especificado.
        
        Args:
            name: Nome do logger (geralmente __name__)
            level: Nível de log opcional (DEBUG, INFO, WARNING, ERROR)
            
        Returns:
            Logger configurado
        """
        logger = logging.getLogger(name)
        
        if level:
            if isinstance(level, str):
                level = getattr(logging, level.upper())
            logger.setLevel(level)
        
        return logger
    
    def get_ui_logger(self, component: str = "UI") -> logging.Logger:
        """
        Retorna um logger otimizado para interface do usuário.
        
        Args:
            component: Nome do componente da UI
            
        Returns:
            Logger configurado para UI
        """
        logger_name = f"ui.{component}"
        ui_logger = logging.getLogger(logger_name)
        
        # Se não tem handlers, configurar
        if not ui_logger.handlers:
            handler = logging.StreamHandler(sys.stdout)
            handler.setLevel(logging.INFO)
            formatter = logging.Formatter("%(message)s")
            handler.setFormatter(formatter)
            ui_logger.addHandler(handler)
            ui_logger.propagate = False  # Evitar duplicação
        
        return ui_logger
    
    def get_debug_logger(self, name: str, log_file: str) -> logging.Logger:
        """
        Retorna um logger específico para debug detalhado.
        
        Args:
            name: Nome do logger
            log_file: Arquivo específico para este logger
            
        Returns:
            Logger configurado para debug
        """
        logger = logging.getLogger(name)
        
        # Handler específico para arquivo de debug
        if not any(isinstance(h, logging.FileHandler) and h.baseFilename.endswith(log_file) for h in logger.handlers):
            debug_handler = logging.FileHandler(log_file, mode='w', encoding='utf-8')
            debug_handler.setLevel(logging.DEBUG)
            debug_formatter = logging.Formatter(
                "%(asctime)s.%(msecs)03d | %(levelname)-8s | %(message)s",
                datefmt="%H:%M:%S"
            )
            debug_handler.setFormatter(debug_formatter)
            logger.addHandler(debug_handler)
        
        logger.setLevel(logging.DEBUG)
        return logger
    
    def cleanup(self):
        """Limpa handlers e fecha arquivos de log."""
        # Fechar todos os handlers de arquivo
        for handler in logging.getLogger().handlers[:]:
            if isinstance(handler, (logging.FileHandler, RotatingFileHandler)):
                handler.close()
                logging.getLogger().removeHandler(handler)


# Instância global do sistema unificado
_unified_logger = UnifiedLogger()


def get_logger(name: str, level: Optional[Union[str, int]] = None) -> logging.Logger:
    """
    Função principal para obter logger configurado.
    
    Args:
        name: Nome do logger (use __name__)
        level: Nível opcional (DEBUG, INFO, WARNING, ERROR)
        
    Returns:
        Logger configurado
        
    Exemplo:
        logger = get_logger(__name__)
        logger.info("Mensagem de log")
    """
    return _unified_logger.get_logger(name, level)


def get_ui_logger(component: str = "UI") -> logging.Logger:
    """
    Logger otimizado para interface do usuário.
    
    Args:
        component: Nome do componente da UI
        
    Returns:
        Logger configurado para UI
        
    Exemplo:
        ui_logger = get_ui_logger("MainMenu")
        ui_logger.info("Menu carregado com sucesso")
    """
    return _unified_logger.get_ui_logger(component)


def get_debug_logger(name: str, log_file: str) -> logging.Logger:
    """
    Logger para debug detalhado em arquivo específico.
    
    Args:
        name: Nome do logger
        log_file: Caminho do arquivo de log
        
    Returns:
        Logger configurado para debug
        
    Exemplo:
        debug_logger = get_debug_logger("pathfinding", "logs/debug/pathfinding.log")
        debug_logger.debug("Calculando rota A*...")
    """
    return _unified_logger.get_debug_logger(name, log_file)


def get_module_logger(module_name: str, class_name: Optional[str] = None) -> logging.Logger:
    """
    Logger com nomenclatura padronizada para módulos.
    
    Args:
        module_name: Nome do módulo (geralmente __name__)
        class_name: Nome da classe (opcional)
        
    Returns:
        Logger padronizado para módulo/classe
        
    Exemplo:
        # Para logger de módulo
        logger = get_module_logger(__name__)
        
        # Para logger de classe
        class MinhaClasse:
            def __init__(self):
                self.logger = get_module_logger(__name__, self.__class__.__name__)
    """
    if class_name:
        logger_name = f"{module_name}.{class_name}"
    else:
        logger_name = module_name
    
    return get_logger(logger_name)


def cleanup_logging():
    """Limpa o sistema de logging e fecha arquivos."""
    _unified_logger.cleanup()


# Compatibilidade com código legado
def setup_logger(name: str, level: int = None) -> logging.Logger:
    """DEPRECATED: Use get_logger() ao invés."""
    import warnings
    warnings.warn(
        "setup_logger() está deprecated. Use get_logger() ao invés.",
        DeprecationWarning,
        stacklevel=2
    )
    return get_logger(name, level)


# Para facilitar migração
class UserFriendlyLogger:
    """DEPRECATED: Use get_ui_logger() ao invés."""
    
    def __init__(self, component: str):
        import warnings
        warnings.warn(
            "UserFriendlyLogger está deprecated. Use get_ui_logger() ao invés.",
            DeprecationWarning,
            stacklevel=2
        )
        self.logger = get_ui_logger(component)
    
    def info(self, message: str):
        self.logger.info(message)
    
    def warning(self, message: str):
        self.logger.warning(message)
    
    def error(self, message: str):
        self.logger.error(message)


if __name__ == "__main__":
    # Teste do sistema unificado
    print("🧪 Testando sistema de logging unificado...")
    
    # Teste logger padrão
    logger = get_logger(__name__)
    logger.info("Logger padrão funcionando")
    
    # Teste UI logger
    ui = get_ui_logger("TestComponent")
    ui.info("UI logger funcionando")
    
    # Teste debug logger
    debug = get_debug_logger("test", "logs/test_debug.log")
    debug.debug("Debug logger funcionando")
    
    print("✅ Sistema de logging unificado funcionando!")