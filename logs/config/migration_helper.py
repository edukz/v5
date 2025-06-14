#!/usr/bin/env python3
"""
Helper para facilitar migração de caminhos de log no código.
Fornece funções para obter caminhos padronizados da nova estrutura.
"""
import os
import json
from pathlib import Path
from typing import Dict, Optional


class LogPathHelper:
    """Helper para obter caminhos padronizados da estrutura de logs."""
    
    def __init__(self, config_path: str = "logs/config/log_config.json"):
        """
        Inicializa o helper.
        
        Args:
            config_path: Caminho para configuração de logs
        """
        self.config_path = config_path
        self.config = self._load_config()
        
    def _load_config(self) -> Dict:
        """Carrega configuração de logs."""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            # Configuração padrão se arquivo não existir
            return {
                "paths": {
                    "base": "logs",
                    "application": {
                        "main": "logs/application/main",
                        "battle": "logs/application/battle",
                        "capture": "logs/application/capture",
                        "gm_detection": "logs/application/gm_detection",
                        "analytics": "logs/application/analytics"
                    },
                    "visual": {
                        "capture_detections": "logs/visual/capture/detections",
                        "capture_screenshots": "logs/visual/capture/screenshots",
                        "gm_detection": "logs/visual/gm_detection",
                        "tests": "logs/visual/tests"
                    },
                    "data": {
                        "metrics": "logs/data/metrics",
                        "cache": "logs/data/cache"
                    }
                }
            }
    
    def get_main_log_file(self) -> str:
        """Retorna caminho para o arquivo de log principal."""
        return os.path.join(
            self.config["paths"]["application"]["main"],
            "poketibia_bot.log"
        )
    
    def get_battle_log_file(self) -> str:
        """Retorna caminho para o arquivo de log de batalhas."""
        return os.path.join(
            self.config["paths"]["application"]["battle"],
            "battle_detector.log"
        )
    
    def get_capture_log_file(self) -> str:
        """Retorna caminho para o arquivo de log de captura."""
        return os.path.join(
            self.config["paths"]["application"]["capture"],
            "capture_system.log"
        )
    
    def get_capture_visual_dir(self) -> str:
        """Retorna diretório para logs visuais de captura."""
        return self.config["paths"]["visual"]["capture_detections"]
    
    def get_capture_screenshots_dir(self) -> str:
        """Retorna diretório para screenshots de captura."""
        return self.config["paths"]["visual"]["capture_screenshots"]
    
    def get_gm_screenshots_dir(self) -> str:
        """Retorna diretório para screenshots de GM detection."""
        return self.config["paths"]["visual"]["gm_detection"]
    
    def get_test_screenshots_dir(self) -> str:
        """Retorna diretório para screenshots de teste."""
        return self.config["paths"]["visual"]["tests"]
    
    def get_metrics_dir(self) -> str:
        """Retorna diretório para métricas."""
        return self.config["paths"]["data"]["metrics"]
    
    def get_cache_dir(self) -> str:
        """Retorna diretório para cache."""
        return self.config["paths"]["data"]["cache"]
    
    def ensure_directories_exist(self) -> None:
        """Garante que todos os diretórios da estrutura existam."""
        directories = [
            self.config["paths"]["application"]["main"],
            self.config["paths"]["application"]["battle"],
            self.config["paths"]["application"]["capture"],
            self.config["paths"]["application"]["gm_detection"],
            self.config["paths"]["application"]["analytics"],
            self.config["paths"]["visual"]["capture_detections"],
            self.config["paths"]["visual"]["capture_screenshots"],
            self.config["paths"]["visual"]["gm_detection"],
            self.config["paths"]["visual"]["tests"],
            self.config["paths"]["data"]["metrics"],
            self.config["paths"]["data"]["cache"]
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)


# Instância global para facilitar uso
log_paths = LogPathHelper()

# Funções de conveniência para compatibilidade
def get_main_log_path() -> str:
    """Retorna caminho para log principal."""
    return log_paths.get_main_log_file()

def get_capture_log_dir() -> str:
    """Retorna diretório de logs de captura."""
    return log_paths.get_capture_visual_dir()

def get_gm_screenshot_dir() -> str:
    """Retorna diretório de screenshots GM."""
    return log_paths.get_gm_screenshots_dir()

def get_metrics_dir() -> str:
    """Retorna diretório de métricas."""
    return log_paths.get_metrics_dir()

def ensure_log_structure() -> None:
    """Garante que estrutura de logs existe."""
    log_paths.ensure_directories_exist()


if __name__ == "__main__":
    # Teste da estrutura
    print("🔧 Verificando estrutura de logs...")
    
    helper = LogPathHelper()
    helper.ensure_directories_exist()
    
    print("✅ Estrutura de logs verificada:")
    print(f"  Log principal: {helper.get_main_log_file()}")
    print(f"  Capturas visuais: {helper.get_capture_visual_dir()}")
    print(f"  Screenshots GM: {helper.get_gm_screenshots_dir()}")
    print(f"  Métricas: {helper.get_metrics_dir()}")
    print(f"  Cache: {helper.get_cache_dir()}")