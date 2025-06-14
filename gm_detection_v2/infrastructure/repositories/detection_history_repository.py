"""
Detection History Repository
============================

Repositório para persistência do histórico de detecções.
"""

import json
import logging
import time
from typing import Dict, List, Optional, Any
from pathlib import Path
from datetime import datetime, timedelta

from gm_detection_v2.core.entities.detection_result import DetectionResult
from gm_detection_v2.core.interfaces.repositories import IDetectionHistoryRepository
from gm_detection_v2.utils.secure_paths import secure_paths


class JsonDetectionHistoryRepository(IDetectionHistoryRepository):
    """Repositório de histórico de detecções usando arquivos JSON."""
    
    def __init__(self, storage_filename: str = "detection_history.json", max_records: int = 10000):
        self.logger = logging.getLogger(f"{__name__}.JsonDetectionHistoryRepository")
        
        # Usar sistema de caminhos seguros
        self.storage_path = secure_paths.get_data_path(storage_filename)
        if self.storage_path is None:
            raise ValueError(f"Não foi possível obter caminho seguro para {storage_filename}")
        
        self.max_records = max_records
        self.logger.info(f"JsonDetectionHistoryRepository inicializado com: {self.storage_path}")
        
        # Cache em memória para registros recentes
        self._history_cache: List[Dict[str, Any]] = []
        self._load_history()
    
    def _load_history(self) -> None:
        """Carrega histórico do arquivo JSON."""
        try:
            if self.storage_path.exists():
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self._history_cache = data.get("detections", [])
                
                # Manter apenas registros recentes se houver muitos
                if len(self._history_cache) > self.max_records:
                    self._history_cache = self._history_cache[-self.max_records:]
                    self._save_history()  # Salvar versão truncada
                
                self.logger.info(f"Loaded {len(self._history_cache)} detection records from {self.storage_path}")
            else:
                self.logger.info("No existing history file found, starting with empty cache")
                self._save_history()
        
        except Exception as e:
            self.logger.error(f"Error loading detection history: {e}")
            self._history_cache = []
    
    def _save_history(self) -> None:
        """Salva histórico no arquivo JSON."""
        try:
            data = {
                "detections": self._history_cache,
                "metadata": {
                    "total_records": len(self._history_cache),
                    "last_updated": time.time(),
                    "oldest_record": self._history_cache[0]["timestamp"] if self._history_cache else None,
                    "newest_record": self._history_cache[-1]["timestamp"] if self._history_cache else None
                }
            }
            
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.debug(f"Saved {len(self._history_cache)} detection records to {self.storage_path}")
        
        except Exception as e:
            self.logger.error(f"Error saving detection history: {e}")
    
    def _detection_result_to_dict(self, result: DetectionResult) -> Dict[str, Any]:
        """Converte DetectionResult para dicionário."""
        return {
            "id": f"{result.detection_type.value}_{int(time.time() * 1000)}",
            "timestamp": time.time(),
            "detection_type": result.detection_type.value,
            "detected": result.detected,
            "confidence": result.confidence,
            "evidence": [
                {
                    "type": evidence.type,
                    "description": evidence.description,
                    "confidence": evidence.confidence,
                    "data": evidence.data,
                    "timestamp": evidence.timestamp
                }
                for evidence in result.evidence
            ],
            "metadata": result.metadata,
            "region": result.region
        }
    
    async def save_detection(self, result: DetectionResult) -> bool:
        """Salva uma detecção no histórico."""
        try:
            detection_dict = self._detection_result_to_dict(result)
            self._history_cache.append(detection_dict)
            
            # Manter limite de registros
            if len(self._history_cache) > self.max_records:
                self._history_cache.pop(0)  # Remove o mais antigo
            
            # Salvar periodicamente (a cada 10 registros) para performance
            if len(self._history_cache) % 10 == 0:
                self._save_history()
            
            self.logger.debug(f"Saved detection: {result.detection_type.value} (confidence: {result.confidence:.2f})")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving detection: {e}")
            return False
    
    async def get_recent_detections(self, count: int = 50) -> List[Dict[str, Any]]:
        """Recupera detecções recentes."""
        try:
            # Retornar últimos registros
            return self._history_cache[-count:] if count <= len(self._history_cache) else self._history_cache
        except Exception as e:
            self.logger.error(f"Error getting recent detections: {e}")
            return []
    
    async def get_detections_by_type(self, detection_type: str, count: int = 100) -> List[Dict[str, Any]]:
        """Recupera detecções por tipo."""
        try:
            filtered = [d for d in self._history_cache if d["detection_type"] == detection_type]
            return filtered[-count:] if count <= len(filtered) else filtered
        except Exception as e:
            self.logger.error(f"Error getting detections by type: {e}")
            return []
    
    async def get_detections_by_timeframe(self, start_time: float, end_time: float) -> List[Dict[str, Any]]:
        """Recupera detecções em um período específico."""
        try:
            filtered = [
                d for d in self._history_cache 
                if start_time <= d["timestamp"] <= end_time
            ]
            return filtered
        except Exception as e:
            self.logger.error(f"Error getting detections by timeframe: {e}")
            return []
    
    async def get_positive_detections(self, count: int = 100) -> List[Dict[str, Any]]:
        """Recupera apenas detecções positivas (detected=True)."""
        try:
            positive = [d for d in self._history_cache if d["detected"]]
            return positive[-count:] if count <= len(positive) else positive
        except Exception as e:
            self.logger.error(f"Error getting positive detections: {e}")
            return []
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Recupera estatísticas do histórico."""
        try:
            if not self._history_cache:
                return {"total": 0, "positive": 0, "negative": 0}
            
            total = len(self._history_cache)
            positive = sum(1 for d in self._history_cache if d["detected"])
            negative = total - positive
            
            # Estatísticas por tipo
            by_type = {}
            for detection in self._history_cache:
                det_type = detection["detection_type"]
                if det_type not in by_type:
                    by_type[det_type] = {"total": 0, "positive": 0}
                
                by_type[det_type]["total"] += 1
                if detection["detected"]:
                    by_type[det_type]["positive"] += 1
            
            # Confiança média
            avg_confidence = sum(d["confidence"] for d in self._history_cache) / total
            avg_positive_confidence = (
                sum(d["confidence"] for d in self._history_cache if d["detected"]) / positive
                if positive > 0 else 0
            )
            
            # Período coberto
            oldest = min(d["timestamp"] for d in self._history_cache)
            newest = max(d["timestamp"] for d in self._history_cache)
            
            return {
                "total_detections": total,
                "positive_detections": positive,
                "negative_detections": negative,
                "detection_rate": positive / total,
                "avg_confidence": avg_confidence,
                "avg_positive_confidence": avg_positive_confidence,
                "by_type": by_type,
                "timeframe": {
                    "oldest": oldest,
                    "newest": newest,
                    "duration_hours": (newest - oldest) / 3600
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error getting statistics: {e}")
            return {"error": str(e)}
    
    async def cleanup_old_records(self, days_to_keep: int = 30) -> int:
        """Remove registros antigos."""
        try:
            cutoff_time = time.time() - (days_to_keep * 24 * 3600)
            
            original_count = len(self._history_cache)
            self._history_cache = [d for d in self._history_cache if d["timestamp"] >= cutoff_time]
            removed_count = original_count - len(self._history_cache)
            
            if removed_count > 0:
                self._save_history()
                self.logger.info(f"Cleaned up {removed_count} old detection records")
            
            return removed_count
            
        except Exception as e:
            self.logger.error(f"Error cleaning up old records: {e}")
            return 0
    
    async def export_data(self, output_path: str, start_time: Optional[float] = None, end_time: Optional[float] = None) -> bool:
        """Exporta dados para arquivo."""
        try:
            data_to_export = self._history_cache
            
            # Filtrar por período se especificado
            if start_time or end_time:
                data_to_export = []
                for detection in self._history_cache:
                    timestamp = detection["timestamp"]
                    if (start_time is None or timestamp >= start_time) and \
                       (end_time is None or timestamp <= end_time):
                        data_to_export.append(detection)
            
            export_data = {
                "export_info": {
                    "timestamp": time.time(),
                    "total_records": len(data_to_export),
                    "start_time": start_time,
                    "end_time": end_time
                },
                "detections": data_to_export
            }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Exported {len(data_to_export)} detection records to {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error exporting data: {e}")
            return False
    
    async def clear_history(self) -> bool:
        """Limpa todo o histórico."""
        try:
            self._history_cache.clear()
            self._save_history()
            self.logger.info("Detection history cleared")
            return True
        except Exception as e:
            self.logger.error(f"Error clearing history: {e}")
            return False