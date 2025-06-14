#!/usr/bin/env python3
"""
Factory centralizada para logging consistente em todo o projeto.

Este módulo fornece uma interface unificada para criação e configuração de loggers,
eliminando inconsistências entre diferentes módulos e garantindo configuração
centralizada baseada em JSON.

Exemplo de uso:
    from utils.logging_factory import get_module_logger
    
    # Para logger de módulo
    logger = get_module_logger(__name__)
    
    # Para logger de classe
    class MinhaClasse:
        def __init__(self):
            self.logger = get_module_logger(__name__, self.__class__.__name__)
"""

import logging
import json
import os
from typing import Optional, Dict, Any
from pathlib import Path
import threading
from logging.handlers import RotatingFileHandler


class LoggerFactory:
    """
    Factory singleton para loggers padronizados.
    
    Garante configuração consistente em todo o projeto e integração
    com o arquivo de configuração JSON centralizado.
    """
    
    _instance = None
    _lock = threading.Lock()
    _configured = False
    _config: Dict[str, Any] = {}
    _loggers: Dict[str, logging.Logger] = {}
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._configured:
            with self._lock:
                if not self._configured:
                    self._load_config()
                    self._setup_root_logging()
                    self._configured = True
    
    def _load_config(self):
        """Carrega configuração do arquivo JSON."""
        config_path = Path("logs/config/log_config.json")
        try:
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    self._config = json.load(f)
            else:
                self._config = self._get_default_config()
        except Exception as e:
            # Fallback para configuração padrão se JSON falhar
            print(f"Aviso: Falha ao carregar config de logging: {e}")
            self._config = self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Configuração padrão caso o arquivo JSON não exista."""
        return {
            "files": {
                "main_log": "logs/application/main/poketibia_bot.log",
                "battle_log": "logs/application/battle/battle_detector.log",
                "gm_log": "logs/application/gm_detection/gm_detector.log",
                "analytics_log": "logs/application/analytics/analytics.log"
            },
            "rotation": {
                "main_log": {
                    "max_size": "10MB",
                    "backup_count": 5
                }
            }
        }
    
    def _setup_root_logging(self):
        """Configura logging raiz baseado na configuração JSON."""
        # Configurar formatador padrão
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Configurar handler principal
        main_log_file = self._config.get("files", {}).get("main_log", "logs/poketibia_bot.log")
        self._ensure_log_directory(main_log_file)
        
        # Configurar rotação
        rotation_config = self._config.get("rotation", {}).get("main_log", {})
        max_size = self._parse_size(rotation_config.get("max_size", "10MB"))
        backup_count = rotation_config.get("backup_count", 5)
        
        try:
            main_handler = RotatingFileHandler(
                main_log_file,
                maxBytes=max_size,
                backupCount=backup_count,
                encoding='utf-8'
            )
            main_handler.setFormatter(formatter)
            
            # Configurar logger raiz
            root_logger = logging.getLogger()
            root_logger.setLevel(logging.INFO)
            
            # Remover handlers existentes para evitar duplicação
            for handler in root_logger.handlers[:]:
                root_logger.removeHandler(handler)
            
            root_logger.addHandler(main_handler)
            
        except Exception as e:
            print(f"Erro ao configurar logging principal: {e}")
    
    def _ensure_log_directory(self, log_file_path: str):
        """Garante que o diretório do log existe."""
        log_dir = Path(log_file_path).parent
        log_dir.mkdir(parents=True, exist_ok=True)
    
    def _parse_size(self, size_str: str) -> int:
        """Converte string de tamanho (ex: '10MB') para bytes."""
        if isinstance(size_str, int):
            return size_str
        
        size_str = size_str.upper()
        if size_str.endswith('MB'):
            return int(size_str[:-2]) * 1024 * 1024
        elif size_str.endswith('KB'):
            return int(size_str[:-2]) * 1024
        elif size_str.endswith('GB'):
            return int(size_str[:-2]) * 1024 * 1024 * 1024
        else:
            return int(size_str)
    
    def _get_module_config(self, module_name: str) -> Optional[Dict[str, Any]]:
        """Obtém configuração específica para um módulo."""
        module_configs = {
            'battle': 'battle_log',
            'gm_detection': 'gm_log', 
            'analytics': 'analytics_log'
        }
        
        for module_key, config_key in module_configs.items():
            if module_key in module_name:
                log_file = self._config.get("files", {}).get(config_key)
                if log_file:
                    return {"log_file": log_file}
        
        return None
    
    def _add_module_handler(self, logger: logging.Logger, module_config: Dict[str, Any]):
        """Adiciona handler específico para módulo."""
        log_file = module_config.get("log_file")
        if not log_file:
            return
        
        self._ensure_log_directory(log_file)
        
        try:
            handler = RotatingFileHandler(
                log_file,
                maxBytes=10*1024*1024,  # 10MB
                backupCount=3,
                encoding='utf-8'
            )
            
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            
            logger.addHandler(handler)
            
        except Exception as e:
            print(f"Erro ao configurar handler para módulo: {e}")
    
    def get_logger(self, name: str, level: Optional[int] = None) -> logging.Logger:
        """
        Obtém logger configurado padronizado.
        
        Args:
            name: Nome do logger (preferencialmente __name__)
            level: Nível opcional customizado
        
        Returns:
            Logger configurado
        """
        # Cache de loggers para evitar reconfiguração
        if name in self._loggers:
            logger = self._loggers[name]
            if level is not None:
                logger.setLevel(level)
            return logger
        
        logger = logging.getLogger(name)
        
        if level is not None:
            logger.setLevel(level)
        
        # Configurar handler específico do módulo se necessário
        module_config = self._get_module_config(name)
        if module_config and not any(isinstance(h, RotatingFileHandler) for h in logger.handlers):
            self._add_module_handler(logger, module_config)
        
        # Cache do logger
        self._loggers[name] = logger
        
        return logger
    
    def get_module_logger(self, module_name: str, class_name: Optional[str] = None) -> logging.Logger:
        """
        Logger com nomenclatura padronizada para módulos.
        
        Args:
            module_name: Geralmente __name__
            class_name: Nome da classe para loggers de instância
        
        Returns:
            Logger com nome padronizado
        """
        if class_name:
            name = f"{module_name}.{class_name}"
        else:
            name = module_name
        
        return self.get_logger(name)
    
    def shutdown(self):
        """Fecha todos os handlers e limpa recursos."""
        with self._lock:
            for logger in self._loggers.values():
                for handler in logger.handlers[:]:
                    handler.close()
                    logger.removeHandler(handler)
            
            self._loggers.clear()
            self._configured = False


# Instância global da factory
logger_factory = LoggerFactory()


def get_logger(name: str, level: Optional[int] = None) -> logging.Logger:
    """
    Função de conveniência para obter loggers.
    
    Args:
        name: Nome do logger
        level: Nível de logging opcional
    
    Returns:
        Logger configurado
    """
    return logger_factory.get_logger(name, level)


def get_module_logger(module_name: str, class_name: Optional[str] = None) -> logging.Logger:
    """
    Função de conveniência para loggers de módulo.
    
    Args:
        module_name: Nome do módulo (use __name__)
        class_name: Nome da classe (opcional)
    
    Returns:
        Logger padronizado para módulo/classe
    """
    return logger_factory.get_module_logger(module_name, class_name)


def shutdown_logging():
    """Função para shutdown limpo do sistema de logging."""
    logger_factory.shutdown()


# Registrar função de shutdown para limpeza automática
import atexit
atexit.register(shutdown_logging)