"""
Módulo de utilitários para gerenciamento de logs do PokeTibia Bot.
Centraliza a lógica de configuração e acesso aos logs com rotação automática.

DEPRECATED: Este módulo está sendo migrado para logging_factory.py
Para novos códigos, use: from utils.unified_logging import get_module_logger
"""
import logging
import os
import glob
import json
from logging.handlers import RotatingFileHandler
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path

# Variável global para rastrear se o logging foi configurado
_logging_configured = False

# Flag para migração gradual
USE_NEW_FACTORY = True

def setup_logger(name: str, level: int = None) -> logging.Logger:
    """
    Configura e retorna um logger. Alias para get_logger para compatibilidade.
    
    Args:
        name: Nome do logger (geralmente __name__)
        level: Nível de log opcional (DEBUG, INFO, etc.)
        
    Returns:
        Logger configurado
    """
    return get_logger(name, level)

def get_logger(name: str, level: int = None) -> logging.Logger:
    """
    Obtém um logger configurado.
    
    DEPRECATED: Use logging_factory.get_module_logger() para novos códigos.
    
    Args:
        name: Nome do logger (geralmente __name__)
        level: Nível de log opcional (DEBUG, INFO, etc.)
        
    Returns:
        Logger configurado
    """
    # Usar nova factory se habilitada
    if USE_NEW_FACTORY:
        try:
            from utils.unified_logging import get_logger as factory_get_logger
            return factory_get_logger(name, level)
        except ImportError:
            # Fallback para método antigo se factory não estiver disponível
            pass
    
    # Garantir que o logging básico esteja configurado
    global _logging_configured
    if not _logging_configured:
        setup_file_logging()
        _logging_configured = True
    
    logger = logging.getLogger(name)
    
    # Caso o nível de log seja fornecido, configurá-lo
    if level is not None:
        logger.setLevel(level)
    else:
        # Usar INFO como padrão
        logger.setLevel(logging.INFO)
    
    return logger

def setup_file_logging(log_file: str = None, 
                      max_bytes: int = 10_000_000,  # 10MB
                      backup_count: int = 5) -> None:
    """
    Configura o logging para arquivo e console com rotação automática.
    
    DEPRECATED: Migrado para logging_factory.py
    
    Args:
        log_file: Caminho para o arquivo de log (usa config JSON se None)
        max_bytes: Tamanho máximo do arquivo antes da rotação (default: 10MB)
        backup_count: Número de backups a manter (default: 5)
    """
    global _logging_configured
    
    # Usar configuração JSON se disponível
    if log_file is None:
        log_file = _get_log_file_from_config()
    
    # Configurar o logger raiz
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Limpar handlers existentes para evitar duplicação
    root_logger.handlers.clear()
    
    # Formato comum para todos os handlers
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Handler para arquivo com rotação
    try:
        # Criar diretório de logs se não existir
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Limpar logs antigos na inicialização
        clean_old_logs(log_dir)
        
        # RotatingFileHandler para rotação automática
        file_handler = RotatingFileHandler(
            log_file, 
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        file_handler.setLevel(logging.DEBUG)  # Arquivo captura tudo
        root_logger.addHandler(file_handler)
        
        # Log informativo sobre a configuração
        root_logger.info(f"Sistema de logs configurado - Max: {max_bytes/1_000_000:.1f}MB, Backups: {backup_count}")
        
    except Exception as e:
        # Usar logging factory em vez de print
        try:
            from utils.unified_logging import get_logger
            logger = get_logger(__name__)
            logger.error("Erro ao criar handler de arquivo: %s", e)
        except ImportError:
            print(f"Erro ao criar handler de arquivo: {e}")
    
    # Handler para console
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)  # Console mostra INFO e acima
    root_logger.addHandler(console_handler)
    
    _logging_configured = True


def _get_log_file_from_config() -> str:
    """
    Obtém o arquivo de log principal da configuração JSON.
    
    Returns:
        Caminho do arquivo de log principal
    """
    try:
        config_path = Path("logs/config/log_config.json")
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                return config.get("files", {}).get("main_log", "logs/application/main/poketibia_bot.log")
    except Exception:
        pass
    
    # Fallback para caminho padrão
    return "logs/application/main/poketibia_bot.log"


def clean_old_logs(log_dir: str, days_to_keep: int = 7) -> None:
    """
    Remove logs antigos para economizar espaço em disco.
    
    Args:
        log_dir: Diretório dos logs
        days_to_keep: Número de dias para manter os logs (default: 7)
    """
    try:
        if not os.path.exists(log_dir):
            return
            
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        removed_count = 0
        
        # Buscar arquivos de log antigos
        log_patterns = [
            os.path.join(log_dir, "*.log.*"),  # Logs rotacionados
            os.path.join(log_dir, "poketibia_bot.log.*"),  # Logs específicos rotacionados
        ]
        
        for pattern in log_patterns:
            for log_file in glob.glob(pattern):
                try:
                    # Verificar idade do arquivo
                    file_time = datetime.fromtimestamp(os.path.getmtime(log_file))
                    
                    if file_time < cutoff_date:
                        os.remove(log_file)
                        removed_count += 1
                        
                except (OSError, ValueError) as e:
                    print(f"Erro ao remover log {log_file}: {e}")
        
        if removed_count > 0:
            print(f"🧹 Removidos {removed_count} arquivos de log antigos (>{days_to_keep} dias)")
            
    except Exception as e:
        print(f"Erro na limpeza de logs: {e}")


def get_log_stats(log_dir: str = "logs") -> Dict[str, Any]:
    """
    Retorna estatísticas dos arquivos de log.
    
    Args:
        log_dir: Diretório dos logs
        
    Returns:
        Dicionário com estatísticas dos logs
    """
    stats = {
        "total_files": 0,
        "total_size_mb": 0.0,
        "current_log_size_mb": 0.0,
        "oldest_log": None,
        "newest_log": None
    }
    
    try:
        if not os.path.exists(log_dir):
            return stats
            
        log_files = glob.glob(os.path.join(log_dir, "*.log*"))
        
        if not log_files:
            return stats
            
        stats["total_files"] = len(log_files)
        
        oldest_time = float('inf')
        newest_time = 0
        total_size = 0
        
        for log_file in log_files:
            try:
                file_size = os.path.getsize(log_file)
                total_size += file_size
                
                file_time = os.path.getmtime(log_file)
                
                if file_time < oldest_time:
                    oldest_time = file_time
                    stats["oldest_log"] = os.path.basename(log_file)
                    
                if file_time > newest_time:
                    newest_time = file_time
                    stats["newest_log"] = os.path.basename(log_file)
                    
                # Verificar se é o log atual
                if log_file.endswith("poketibia_bot.log"):
                    stats["current_log_size_mb"] = file_size / 1_000_000
                    
            except (OSError, ValueError):
                continue
                
        stats["total_size_mb"] = total_size / 1_000_000
        
    except Exception as e:
        print(f"Erro ao calcular estatísticas de log: {e}")
        
    return stats


def force_log_rotation() -> bool:
    """
    Força a rotação do log atual se necessário.
    
    Returns:
        True se a rotação foi realizada, False caso contrário
    """
    try:
        root_logger = logging.getLogger()
        
        for handler in root_logger.handlers:
            if isinstance(handler, RotatingFileHandler):
                # Verificar se precisa rotar
                if handler.shouldRollover(logging.LogRecord(
                    name="force_rotation", level=logging.INFO, 
                    pathname="", lineno=0, msg="Force rotation check",
                    args=(), exc_info=None
                )):
                    handler.doRollover()
                    root_logger.info("🔄 Rotação de log forçada executada")
                    return True
                    
        return False
        
    except Exception as e:
        print(f"Erro ao forçar rotação: {e}")
        return False

