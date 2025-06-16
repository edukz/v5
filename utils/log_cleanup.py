#!/usr/bin/env python3
"""
Sistema de limpeza automática de logs.
Gerencia retenção, arquivamento e limpeza de logs antigos.
"""
import os
import sys
import json
import shutil
import tarfile
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
import logging

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.unified_logging import get_logger


class LogCleanupManager:
    """Gerenciador de limpeza automática de logs."""
    
    def __init__(self, config_path: str = "logs/config/log_config.json"):
        """
        Inicializa o gerenciador de limpeza.
        
        Args:
            config_path: Caminho para arquivo de configuração de logs
        """
        self.logger = get_logger(__name__)
        self.config_path = config_path
        self.config = self._load_config()
        self.base_path = Path(self.config["paths"]["base"])
        
    def _load_config(self) -> Dict:
        """Carrega configuração de logs."""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Erro ao carregar config de logs: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """Retorna configuração padrão."""
        return {
            "rotation": {
                "visual_logs": {"retention_days": 7},
                "main_log": {"retention_days": 30},
                "metrics": {"retention_days": 90}
            },
            "cleanup": {
                "max_total_size": "500MB",
                "emergency_cleanup_threshold": "1GB"
            }
        }
    
    def _parse_size(self, size_str: str) -> int:
        """Converte string de tamanho para bytes."""
        units = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3}
        size_str = size_str.upper().strip()
        
        for unit, multiplier in units.items():
            if size_str.endswith(unit):
                return int(float(size_str[:-len(unit)]) * multiplier)
        
        return int(size_str)  # Assume bytes se não especificado
    
    def get_directory_size(self, directory: Path) -> int:
        """Calcula tamanho total de um diretório."""
        total_size = 0
        try:
            for file_path in directory.rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
        except Exception as e:
            self.logger.warning(f"Erro ao calcular tamanho de {directory}: {e}")
        return total_size
    
    def cleanup_old_visual_logs(self) -> int:
        """
        Remove logs visuais antigos.
        
        Returns:
            Número de arquivos removidos
        """
        retention_days = self.config["rotation"]["visual_logs"]["retention_days"]
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        removed_count = 0
        
        visual_dirs = [
            self.base_path / "visual" / "capture" / "detections",
            self.base_path / "visual" / "capture" / "screenshots", 
            self.base_path / "visual" / "gm_detection",
            self.base_path / "visual" / "tests"
        ]
        
        for visual_dir in visual_dirs:
            if not visual_dir.exists():
                continue
                
            for file_path in visual_dir.glob("*.png"):
                try:
                    file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                    if file_time < cutoff_date:
                        file_path.unlink()
                        removed_count += 1
                        self.logger.debug(f"Removido log visual antigo: {file_path}")
                except Exception as e:
                    self.logger.warning(f"Erro ao remover {file_path}: {e}")
        
        if removed_count > 0:
            self.logger.info(f"Removidos {removed_count} logs visuais antigos")
        
        return removed_count
    
    def cleanup_old_reports(self) -> int:
        """
        Remove relatórios antigos.
        
        Returns:
            Número de arquivos removidos
        """
        retention_days = self.config["rotation"]["metrics"]["retention_days"]
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        removed_count = 0
        
        reports_dirs = [
            self.base_path / "data" / "reports" / "daily",
            self.base_path / "data" / "reports" / "sessions",
            self.base_path / "data" / "metrics"
        ]
        
        for reports_dir in reports_dirs:
            if not reports_dir.exists():
                continue
                
            for file_path in reports_dir.glob("*"):
                if file_path.is_file():
                    try:
                        file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                        if file_time < cutoff_date:
                            file_path.unlink()
                            removed_count += 1
                            self.logger.debug(f"Removido relatório antigo: {file_path}")
                    except Exception as e:
                        self.logger.warning(f"Erro ao remover {file_path}: {e}")
        
        if removed_count > 0:
            self.logger.info(f"Removidos {removed_count} relatórios antigos")
        
        return removed_count
    
    def archive_old_logs(self) -> bool:
        """
        Arquiva logs antigos em formato comprimido.
        
        Returns:
            True se arquivamento foi bem-sucedido
        """
        try:
            current_month = datetime.now().strftime("%Y-%m")
            archive_dir = self.base_path / "archives" / current_month
            archive_dir.mkdir(parents=True, exist_ok=True)
            
            # Arquivar logs de aplicação rotacionados
            app_logs_dir = self.base_path / "application"
            if app_logs_dir.exists():
                archive_file = archive_dir / f"application_logs_{current_month}.tar.gz"
                
                with tarfile.open(archive_file, "w:gz") as tar:
                    for log_file in app_logs_dir.rglob("*.log.*"):  # Arquivos rotacionados
                        tar.add(log_file, arcname=log_file.relative_to(self.base_path))
                        log_file.unlink()  # Remove após arquivar
                
                self.logger.info(f"Logs arquivados em: {archive_file}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao arquivar logs: {e}")
            return False
    
    def emergency_cleanup(self) -> int:
        """
        Limpeza de emergência quando uso de espaço é crítico.
        
        Returns:
            Bytes liberados
        """
        self.logger.warning("Iniciando limpeza de emergência de logs")
        
        initial_size = self.get_directory_size(self.base_path)
        
        # 1. Remover todos os logs visuais (mais pesados)
        visual_dir = self.base_path / "visual"
        if visual_dir.exists():
            shutil.rmtree(visual_dir)
            visual_dir.mkdir(parents=True, exist_ok=True)
            # Recriar subdiretórios
            for subdir in ["capture/detections", "capture/screenshots", "gm_detection", "tests"]:
                (visual_dir / subdir).mkdir(parents=True, exist_ok=True)
        
        # 2. Remover relatórios antigos
        self.cleanup_old_reports()
        
        # 3. Limpar cache
        cache_dir = self.base_path / "data" / "cache"
        if cache_dir.exists():
            for cache_file in cache_dir.glob("*"):
                if cache_file.is_file():
                    cache_file.unlink()
        
        final_size = self.get_directory_size(self.base_path)
        freed_bytes = initial_size - final_size
        
        self.logger.warning(f"Limpeza de emergência liberou {freed_bytes / 1024 / 1024:.1f}MB")
        
        return freed_bytes
    
    def check_and_cleanup(self) -> Dict[str, int]:
        """
        Verifica uso de espaço e executa limpeza conforme necessário.
        
        Returns:
            Estatísticas da limpeza executada
        """
        stats = {
            "visual_logs_removed": 0,
            "reports_removed": 0,
            "bytes_freed": 0,
            "emergency_cleanup": False
        }
        
        # Verificar tamanho total
        total_size = self.get_directory_size(self.base_path)
        max_size = self._parse_size(self.config["cleanup"]["max_total_size"])
        emergency_threshold = self._parse_size(self.config["cleanup"]["emergency_cleanup_threshold"])
        
        self.logger.info(f"Tamanho atual dos logs: {total_size / 1024 / 1024:.1f}MB")
        
        # Limpeza de emergência se necessário
        if total_size > emergency_threshold:
            stats["bytes_freed"] = self.emergency_cleanup()
            stats["emergency_cleanup"] = True
            return stats
        
        # Limpeza normal
        initial_size = total_size
        
        # Limpar logs visuais antigos
        stats["visual_logs_removed"] = self.cleanup_old_visual_logs()
        
        # Limpar relatórios antigos
        stats["reports_removed"] = self.cleanup_old_reports()
        
        # Arquivar logs se configurado
        if self.config.get("rotation", {}).get("metrics", {}).get("auto_archive", False):
            self.archive_old_logs()
        
        # Calcular espaço liberado
        final_size = self.get_directory_size(self.base_path)
        stats["bytes_freed"] = initial_size - final_size
        
        if stats["bytes_freed"] > 0:
            self.logger.info(f"Limpeza liberou {stats['bytes_freed'] / 1024 / 1024:.1f}MB")
        
        return stats
    
    def get_log_statistics(self) -> Dict:
        """Retorna estatísticas dos logs."""
        stats = {
            "total_size_mb": 0,
            "file_counts": {},
            "oldest_file": None,
            "newest_file": None
        }
        
        if not self.base_path.exists():
            return stats
        
        oldest_time = float('inf')
        newest_time = 0
        
        for category in ["application", "visual", "data"]:
            category_path = self.base_path / category
            if category_path.exists():
                file_count = len(list(category_path.rglob("*")))
                stats["file_counts"][category] = file_count
                
                for file_path in category_path.rglob("*"):
                    if file_path.is_file():
                        file_time = file_path.stat().st_mtime
                        if file_time < oldest_time:
                            oldest_time = file_time
                            stats["oldest_file"] = str(file_path)
                        if file_time > newest_time:
                            newest_time = file_time
                            stats["newest_file"] = str(file_path)
        
        stats["total_size_mb"] = round(self.get_directory_size(self.base_path) / 1024 / 1024, 2)
        
        if oldest_time != float('inf'):
            stats["oldest_file_date"] = datetime.fromtimestamp(oldest_time).isoformat()
        if newest_time > 0:
            stats["newest_file_date"] = datetime.fromtimestamp(newest_time).isoformat()
        
        return stats


def main():
    """Função principal para execução via linha de comando."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Sistema de limpeza de logs")
    parser.add_argument("--stats", action="store_true", help="Mostrar estatísticas dos logs")
    parser.add_argument("--cleanup", action="store_true", help="Executar limpeza automática")
    parser.add_argument("--emergency", action="store_true", help="Executar limpeza de emergência")
    
    args = parser.parse_args()
    
    manager = LogCleanupManager()
    
    if args.stats:
        stats = manager.get_log_statistics()
        print(f"\n📊 ESTATÍSTICAS DOS LOGS")
        print(f"=" * 40)
        print(f"Tamanho total: {stats['total_size_mb']}MB")
        print(f"Contadores por categoria:")
        for category, count in stats['file_counts'].items():
            print(f"  {category}: {count} arquivos")
        if stats['oldest_file']:
            print(f"Arquivo mais antigo: {stats['oldest_file']}")
        if stats['newest_file']:
            print(f"Arquivo mais recente: {stats['newest_file']}")
    
    elif args.emergency:
        freed_bytes = manager.emergency_cleanup()
        print(f"🚨 Limpeza de emergência liberou {freed_bytes / 1024 / 1024:.1f}MB")
    
    elif args.cleanup:
        stats = manager.check_and_cleanup()
        print(f"\n🧹 LIMPEZA EXECUTADA")
        print(f"=" * 30)
        print(f"Logs visuais removidos: {stats['visual_logs_removed']}")
        print(f"Relatórios removidos: {stats['reports_removed']}")
        print(f"Espaço liberado: {stats['bytes_freed'] / 1024 / 1024:.1f}MB")
        if stats['emergency_cleanup']:
            print("⚠️ Limpeza de emergência foi executada")
    
    else:
        print("Use --help para ver opções disponíveis")


if __name__ == "__main__":
    main()