"""
Sistema de armazenamento para métricas de analytics.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import logging
import threading
from .metrics import PathMetric, SessionMetric, GlobalMetrics

logger = logging.getLogger(__name__)


class AnalyticsStorage:
    """Gerencia persistência de dados de analytics."""
    
    def __init__(self, data_dir: str = "analytics/data"):
        self.data_dir = data_dir
        self.sessions_file = os.path.join(data_dir, "sessions.json")
        self.statistics_file = os.path.join(data_dir, "statistics.json")
        # Locks separados para cada arquivo para permitir acesso concorrente a arquivos diferentes
        self._sessions_lock = threading.RLock()
        self._statistics_lock = threading.RLock()
        self.ensure_data_dir()
    
    def ensure_data_dir(self):
        """Garante que o diretório de dados existe."""
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Criar arquivos vazios se não existirem
        if not os.path.exists(self.sessions_file):
            self._write_json(self.sessions_file, {"sessions": []})
        
        if not os.path.exists(self.statistics_file):
            self._write_json(self.statistics_file, {
                "global_metrics": {},
                "path_statistics": {},
                "last_updated": datetime.now().isoformat()
            })
    
    def _read_json(self, filepath: str) -> Dict:
        """Lê arquivo JSON com tratamento de erro e proteção thread-safe."""
        # Determina qual lock usar baseado no arquivo
        lock = self._sessions_lock if filepath == self.sessions_file else self._statistics_lock
        
        with lock:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Erro ao ler {filepath}: {e}")
                return {}
    
    def _write_json(self, filepath: str, data: Dict):
        """Escreve arquivo JSON com tratamento de erro e proteção thread-safe."""
        # Determina qual lock usar baseado no arquivo
        lock = self._sessions_lock if filepath == self.sessions_file else self._statistics_lock
        
        with lock:
            try:
                # Escrita atômica: escreve em arquivo temporário e renomeia
                temp_file = f"{filepath}.tmp"
                with open(temp_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4, ensure_ascii=False, default=str)
                
                # Renomear atomicamente (no Windows pode precisar remover o arquivo destino primeiro)
                if os.path.exists(filepath):
                    os.replace(temp_file, filepath)
                else:
                    os.rename(temp_file, filepath)
                    
            except Exception as e:
                logger.error(f"Erro ao escrever {filepath}: {e}")
                # Limpar arquivo temporário se houver erro
                if 'temp_file' in locals() and os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except:
                        pass
    
    def save_session(self, session: SessionMetric):
        """Salva dados de uma sessão."""
        sessions_data = self._read_json(self.sessions_file)
        
        session_dict = {
            "session_id": session.session_id,
            "start_time": session.start_time.isoformat(),
            "end_time": session.end_time.isoformat() if session.end_time else None,
            "duration": session.duration,
            "paths_executed": session.paths_executed,
            "paths_count": session.paths_count,
            "total_distance": session.total_distance,
            "total_actions": session.total_actions,
            "errors_count": session.errors_count,
            "cache_efficiency": session.cache_efficiency
        }
        
        sessions_data.setdefault("sessions", []).append(session_dict)
        
        # Limitar histórico a últimas 100 sessões
        if len(sessions_data["sessions"]) > 100:
            sessions_data["sessions"] = sessions_data["sessions"][-100:]
        
        self._write_json(self.sessions_file, sessions_data)
    
    def save_path_execution(self, metric: PathMetric):
        """Salva dados de execução de um caminho."""
        stats_data = self._read_json(self.statistics_file)
        path_stats = stats_data.setdefault("path_statistics", {})
        
        # Atualizar estatísticas do caminho
        path_key = metric.path_name
        if path_key not in path_stats:
            path_stats[path_key] = {
                "total_executions": 0,
                "successful_executions": 0,
                "total_duration": 0.0,
                "total_distance": 0.0,
                "total_obstacles": 0,
                "errors": [],
                "average_duration": 0.0,
                "success_rate": 0.0,
                "last_executed": None
            }
        
        stats = path_stats[path_key]
        stats["total_executions"] += 1
        
        if metric.success:
            stats["successful_executions"] += 1
        else:
            # Armazenar últimos 10 erros
            error_info = {
                "timestamp": metric.start_time.isoformat(),
                "message": metric.error_message or "Unknown error"
            }
            stats["errors"].append(error_info)
            if len(stats["errors"]) > 10:
                stats["errors"] = stats["errors"][-10:]
        
        stats["total_duration"] += metric.duration
        stats["total_distance"] += metric.distance_traveled
        stats["total_obstacles"] += metric.obstacles_encountered
        stats["last_executed"] = metric.start_time.isoformat()
        
        # Calcular médias
        if stats["total_executions"] > 0:
            stats["average_duration"] = stats["total_duration"] / stats["total_executions"]
            stats["success_rate"] = stats["successful_executions"] / stats["total_executions"]
        
        stats_data["last_updated"] = datetime.now().isoformat()
        self._write_json(self.statistics_file, stats_data)
    
    def update_global_metrics(self, metrics: GlobalMetrics):
        """Atualiza métricas globais."""
        stats_data = self._read_json(self.statistics_file)
        
        global_dict = {
            "total_sessions": metrics.total_sessions,
            "total_paths_executed": metrics.total_paths_executed,
            "total_time_seconds": metrics.total_time_seconds,
            "total_distance": metrics.total_distance,
            "total_errors": metrics.total_errors,
            "average_session_duration": metrics.average_session_duration,
            "average_path_duration": metrics.average_path_duration,
            "error_rate": metrics.error_rate,
            "success_rate": metrics.success_rate,
            "most_used_paths": metrics.most_used_paths,
            "peak_hours": metrics.peak_hours
        }
        
        stats_data["global_metrics"] = global_dict
        stats_data["last_updated"] = datetime.now().isoformat()
        self._write_json(self.statistics_file, stats_data)
    
    def get_path_statistics(self, path_name: Optional[str] = None) -> Dict:
        """Obtém estatísticas de caminhos."""
        stats_data = self._read_json(self.statistics_file)
        path_stats = stats_data.get("path_statistics", {})
        
        if path_name:
            return path_stats.get(path_name, {})
        return path_stats
    
    def get_global_metrics(self) -> Dict:
        """Obtém métricas globais."""
        stats_data = self._read_json(self.statistics_file)
        return stats_data.get("global_metrics", {})
    
    def get_recent_sessions(self, limit: int = 10) -> List[Dict]:
        """Obtém sessões recentes."""
        sessions_data = self._read_json(self.sessions_file)
        sessions = sessions_data.get("sessions", [])
        return sessions[-limit:] if sessions else []
    
    def export_to_csv(self, output_file: str):
        """Exporta estatísticas para CSV."""
        import csv
        
        stats = self.get_path_statistics()
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Cabeçalho
            writer.writerow([
                "Path", "Executions", "Success Rate", "Avg Duration (s)",
                "Total Distance", "Avg Obstacles", "Last Executed"
            ])
            
            # Dados
            for path_name, data in stats.items():
                avg_obstacles = (data["total_obstacles"] / data["total_executions"] 
                               if data["total_executions"] > 0 else 0)
                
                writer.writerow([
                    path_name,
                    data["total_executions"],
                    f"{data['success_rate']:.2%}",
                    f"{data['average_duration']:.2f}",
                    f"{data['total_distance']:.0f}",
                    f"{avg_obstacles:.1f}",
                    data["last_executed"] or "Never"
                ])
        
        logger.info(f"Estatísticas exportadas para {output_file}")